#!/usr/bin/env python3
"""Compare an opponent's card against the full source text to find what they cut.

Usage:
  python3 diff_card.py CARD.txt SOURCE.txt [--context 600]

CARD.txt   = the card body as plain text (read_case.py --card N, strip [[ ]] { } <s> marks, or paste)
SOURCE.txt = the full article text, fetched verbatim

Reports:
  WORDS DELETED INSIDE SENTENCES  - e.g. "willingness of the [U.S.] to provide" -> clipped card
  OMITTED PASSAGES MID-CARD       - paragraphs skipped between the first and last carded line
  WORDS IN CARD NOT IN SOURCE     - insertions / alterations / wrong article
  BEFORE / AFTER CONTEXT          - the text right around the card; "however..." lines live here
"""
import sys, re
from difflib import SequenceMatcher


def words(text):
    return re.findall(r"\S+", text)


def norm(w):
    return re.sub(r"[^\w%$]", "", w.lower())


def clean_card(t):
    t = re.sub(r"<<<.*?>>>", " ", t)
    t = re.sub(r"</?s>|\[\[|\]\]|[{}]|~~|==|__|!!", "", t)
    return t


def main():
    card = clean_card(open(sys.argv[1], encoding='utf-8').read())
    src = open(sys.argv[2], encoding='utf-8').read()
    ctx = int(sys.argv[sys.argv.index('--context') + 1]) if '--context' in sys.argv else 600
    cw, sw = words(card), words(src)
    cn, sn = [norm(w) for w in cw], [norm(w) for w in sw]
    sm = SequenceMatcher(None, cn, sn, autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size >= 3]
    if not blocks:
        print('NO MATCH - card text not found in this source. Wrong article, paywalled version, or heavily altered card.')
        return
    s_start = blocks[0].b
    s_end = blocks[-1].b + blocks[-1].size
    matched = sum(b.size for b in blocks)
    print(f'MATCH: {matched}/{len(cn)} card words found in source ({100*matched/max(1,len(cn)):.0f}%). '
          f'Card spans source words {s_start}-{s_end} of {len(sn)} ({100*s_start/len(sn):.0f}%-{100*s_end/len(sn):.0f}% through the article).')

    deleted_small, deleted_big, inserted = [], [], []
    for a, b in zip(blocks, blocks[1:]):
        c_gap = cw[a.a + a.size: b.a]
        s_gap = sw[a.b + a.size: b.b]
        before = ' '.join(sw[max(0, a.b + a.size - 6): a.b + a.size])
        after = ' '.join(sw[b.b: b.b + 6])
        if s_gap and len(s_gap) <= 12 and not c_gap:
            deleted_small.append(f'...{before} [[MISSING: {" ".join(s_gap)}]] {after}...')
        elif s_gap and len(s_gap) > 12:
            deleted_big.append((len(s_gap), ' '.join(s_gap)))
        if c_gap:
            inserted.append(f'card has "{" ".join(c_gap)}" where source has "{" ".join(s_gap) or "(nothing)"}"')

    print('\n=== WORDS DELETED INSIDE SENTENCES (clipping; check if meaning changes) ===')
    print('\n'.join(deleted_small) or '(none)')
    print('\n=== OMITTED PASSAGES MID-CARD (were these condensed honestly? do they qualify the claim?) ===')
    for n, t in deleted_big:
        print(f'--- {n} words skipped ---\n{t}\n')
    if not deleted_big: print('(none)')
    print('\n=== WORDS IN CARD NOT IN SOURCE ===')
    print('\n'.join(inserted) or '(none)')
    print('\n=== BEFORE CARD (source) ===')
    print(' '.join(sw[max(0, s_start - ctx // 5): s_start]) or '(card starts at top of article)')
    print('\n=== AFTER CARD (source) ===')
    print(' '.join(sw[s_end: s_end + ctx // 5]) or '(card runs to end of article)')


if __name__ == '__main__':
    main()
