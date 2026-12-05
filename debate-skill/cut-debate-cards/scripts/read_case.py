#!/usr/bin/env python3
"""Parse an opponent's case / blockfile .docx into something you can actually reason about.

Usage:
  python3 read_case.py CASE.docx                 # annotated text dump of every tag/cite/card
  python3 read_case.py CASE.docx --json out.json # build_cards.py-ready items (their highlights as ~~x~~)
  python3 read_case.py CASE.docx --card 3        # only card #3 (1-based) - for indict work

Annotated dump legend:
  [[text]]   what they READ (highlighted)          {text}  underlined, not highlighted
  <s>text</s> tiny text (< 6pt) - often condensed or buried context; READ IT, indicts hide here
  FLAGS: ellipses, [brackets], condensed markers, missing URL, missing quals/date
"""
import sys, re, json
from docx import Document
from docx.oxml.ns import qn

HEAD_ALIASES = {'heading 1': 'pocket', 'heading 2': 'hat', 'heading 3': 'block', 'heading 4': 'tag',
                'pocket': 'pocket', 'hat': 'hat', 'block': 'block', 'tag': 'tag', 'title': 'pocket'}
URL = re.compile(r'https?://\S+')
YEAR = re.compile(r"\b(19|20)\d{2}\b|['’]\d{2}\b|\b\d{1,2}[-/]\d{1,2}\b")


def run_info(r, para_size=None):
    hl = r._r.find('.//' + qn('w:highlight'))
    shd = r._r.find('.//' + qn('w:shd'))
    color = hl.get(qn('w:val')) if hl is not None else None
    if color in (None, 'none') and shd is not None and shd.get(qn('w:fill')) not in (None, 'auto', 'FFFFFF'):
        color = 'shd:' + shd.get(qn('w:fill'))
    if color == 'none':
        color = None
    size = r.font.size.pt if r.font.size else para_size
    u = bool(r.underline) or (r.style is not None and 'underline' in (r.style.name or '').lower())
    b = bool(r.bold)
    return dict(text=r.text, hl=color, size=size, u=u, b=b)


def para_kind(p):
    name = (p.style.name or '').lower()
    if name in HEAD_ALIASES:
        return HEAD_ALIASES[name]
    return 'normal'


def para_style_size(p):
    s = p.style
    while s is not None:
        if s.font.size:
            return s.font.size.pt
        s = s.base_style
    return 11.0


def looks_like_cite(p, runs):
    t = p.text.strip()
    if not t or not runs:
        return False
    first = runs[0]
    big_bold = first['b'] and (first['size'] or 11) >= 12 and len(first['text'].strip()) <= 60
    short_has_date = re.search(r"\d{2}\b|\d{1,2}/\d{1,2}", first['text']) is not None
    return big_bold and (short_has_date or YEAR.search(t[:300]) is not None) and (('[' in t) or ('--' in t) or URL.search(t) or len(t) > 60)


def looks_like_tag(p, runs):
    t = p.text.strip()
    if not t or len(t) > 400:
        return False
    sizes = [r['size'] or 11 for r in runs if r['text'].strip()]
    return bool(sizes) and all(r['b'] for r in runs if r['text'].strip()) and min(sizes) >= 12 and not any(r['hl'] for r in runs)


def annotate(runs):
    out = []
    for r in runs:
        t = r['text']
        if not t:
            continue
        if r['hl']:
            out.append(f'[[{t}]]')
        elif r['u']:
            out.append('{' + t + '}')
        elif (r['size'] or 11) < 6:
            out.append(f'<s>{t}</s>')
        else:
            out.append(t)
    s = ''.join(out)
    return s.replace(']][[', '').replace('}{', '')


def markup(runs):
    out = []
    for r in runs:
        t = r['text']
        if not t:
            continue
        if r['hl']:
            out.append(f'~~{t}~~')
        elif r['u']:
            out.append(f'__{t}__')
        else:
            out.append(t)
    s = ''.join(out)
    return s.replace('~~~~', '').replace('____', '')


def flags(card_text, cite_text):
    f = []
    if re.search(r'\.\.\.|…', card_text): f.append('ELLIPSIS in card (text removed mid-card - check source)')
    if re.search(r'\[[^\]]{1,40}\]', card_text): f.append('BRACKETED insertion in card (words added/changed)')
    if 'CONDENSED' in card_text.upper(): f.append('CONDENSED section present (read the tiny text)')
    if not URL.search(cite_text): f.append('NO URL in cite')
    if not YEAR.search(cite_text): f.append('NO DATE in cite')
    if len(cite_text) < 60: f.append('THIN CITE (likely missing quals)')
    return f


def parse(path):
    d = Document(path)
    items, cards = [], []
    cur = None
    pending_tag = None
    for p in d.paragraphs:
        if not p.text.strip():
            continue
        psize = para_style_size(p)
        runs = [run_info(r, psize) for r in p.runs]
        kind = para_kind(p)
        if kind in ('pocket', 'hat', 'block'):
            items.append({'type': kind, 'text': p.text.strip()}); cur = None; continue
        if kind == 'tag' or (kind == 'normal' and looks_like_tag(p, runs) and not looks_like_cite(p, runs)):
            pending_tag = p.text.strip(); cur = None
            items.append({'type': 'tag', 'text': pending_tag}); continue
        if looks_like_cite(p, runs):
            short = runs[0]['text'].strip()
            full = p.text.strip()[len(short):].strip()
            items.append({'type': 'cite', 'short': short, 'full': full})
            cur = {'n': len(cards) + 1, 'tag': pending_tag or '(no tag)', 'cite': p.text.strip(), 'paras': [],
                   'ann': [], 'read': []}
            cards.append(cur)
            items.append({'type': 'card', 'paras': cur['paras']})
            continue
        if cur is None and any(r['hl'] for r in runs):
            cur = {'n': len(cards) + 1, 'tag': pending_tag or '(no tag)', 'cite': '(no cite found)', 'paras': [], 'ann': [], 'read': []}
            cards.append(cur); items.append({'type': 'card', 'paras': cur['paras']})
        if cur is None:
            items.append({'type': 'analytic', 'text': p.text.strip()}); continue
        cur['paras'].append(markup(runs))
        cur['ann'].append(annotate(runs))
        cur['read'].append(' '.join(r['text'] for r in runs if r['hl']))
    return items, cards


def main():
    path = sys.argv[1]
    items, cards = parse(path)
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        from collections import Counter
        from docx import Document as _D
        c = Counter()
        for p in _D(path).paragraphs:
            for r in p.runs:
                h = r._r.find('.//' + qn('w:highlight'))
                if h is not None and h.get(qn('w:val')) not in (None, 'none'):
                    c[h.get(qn('w:val'))] += len(r.text)
        their = c.most_common(1)[0][0] if c else 'cyan'
        their = {'cyan': 'cyan', 'green': 'green', 'magenta': 'magenta', 'yellow': 'yellow'}.get(their, 'cyan')
        json.dump({'highlight': 'cyan', 'indict_highlight': 'magenta', 'opp_highlight': their, 'items': items},
                  open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('wrote', out)
        return
    only = int(sys.argv[sys.argv.index('--card') + 1]) if '--card' in sys.argv else None
    if only is None:
        print('STRUCTURE:')
        for it in items:
            if it['type'] in ('pocket', 'hat', 'block'):
                print(f"  [{it['type']}] {it['text']}")
        print()
    for c in cards:
        if only and c['n'] != only:
            continue
        body = '\n'.join(c['ann'])
        print(f"===== CARD {c['n']} =====")
        print('TAG :', c['tag'])
        print('CITE:', c['cite'])
        fl = flags(body, c['cite'])
        if fl: print('FLAGS:', '; '.join(fl))
        print('WHAT THEY READ:', re.sub(r'\s+', ' ', ' '.join(c['read'])).strip())
        print('FULL CARD (annotated):')
        print(body)
        print()


if __name__ == '__main__':
    main()
