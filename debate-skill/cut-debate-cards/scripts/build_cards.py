#!/usr/bin/env python3
"""Build debate files from a JSON spec -> TWO .docx files:

  <out>_verbatim.docx  Verbatim-styled: Pocket/Hat/Block/Tag = Heading 1-4, Cite + Underline
                       character styles, Debate.dotm attached. Nav pane, F-keys, send-to-speech work.
  <out>.docx           Same look, plain direct formatting, no headings/styles/template. Opens anywhere.

Usage:  python3 build_cards.py spec.json OUT_BASENAME   (e.g. OUT_BASENAME = "A2 Prolif Blocks")

SPEC (see references/formatting.md for the full contract)
{
  "highlight": "cyan",            # read-text color for OUR cards (default cyan)
  "indict_highlight": "magenta",  # rehighlight color on opponent cards (default magenta/pink)
  "opp_highlight": "cyan",        # color the opponent originally used (for indict cards)
  "items": [
    {"type": "pocket", "text": "A2 NEG"},
    {"type": "hat",    "text": "AT---Prolif"},
    {"type": "block",  "text": "A2 Prolif in Europe"},
    {"type": "tag",    "text": "1. [NU]---Europe's __already rearming__---spending up __11%__"},
    {"type": "cite",   "short": "AFP 26", "full": "[Agence France-Presse, 7-7-2026, ...]"},
    {"type": "card",   "paras": ["ANKARA: __NATO on Tuesday said core ==defense spending== rose ==11 percent==__ in 2026, as ..."]},
    {"type": "condensed", "text": "paragraphs being condensed ..."},   # 11pt markers + 3pt text
    {"type": "analytic", "text": "2. [T]---... __key words__ ...", "color": "1F3864"},  # bold 13pt, no card
    {"type": "sub", "text": "a. It analyzes actual __Russian action__"},   # bold 13pt sub-point
    {"type": "prose", "text": "**LaPoint just 2 months ago, an Assistant Professor at Yale,** finds ..."},  # lay 11pt
    {"type": "blank"}
  ]
}

INLINE MARKUP (no nesting; split runs instead)
  ==text==   read text: bold + underline + highlight, 11pt
  !!text!!   indict rehighlight: bold + underline + indict color, 11pt
  ~~text~~   opponent's ORIGINAL read text inside an indict card (keeps their color)
  __text__   underlined: in cards = important unread context (bold+underline 11pt, no highlight);
             in tags/analytics/prose = underline
  **text**   bold (prose / lay paragraphs)
  plain      in cards -> 8pt unread; elsewhere -> the item's normal size
"""
import json, re, sys, os, copy
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', 'assets', 'template.docx')

COLORS = {
    'cyan': WD_COLOR_INDEX.TURQUOISE, 'turquoise': WD_COLOR_INDEX.TURQUOISE,
    'green': WD_COLOR_INDEX.BRIGHT_GREEN, 'bright_green': WD_COLOR_INDEX.BRIGHT_GREEN,
    'yellow': WD_COLOR_INDEX.YELLOW, 'magenta': WD_COLOR_INDEX.PINK, 'pink': WD_COLOR_INDEX.PINK,
    'red': WD_COLOR_INDEX.RED, 'blue': WD_COLOR_INDEX.BLUE, 'gray': WD_COLOR_INDEX.GRAY_25,
    'grey': WD_COLOR_INDEX.GRAY_25, 'teal': WD_COLOR_INDEX.TEAL, 'violet': WD_COLOR_INDEX.VIOLET,
    'dark_yellow': WD_COLOR_INDEX.DARK_YELLOW,
}

TOKEN = re.compile(r'(==.+?==|!!.+?!!|~~.+?~~|__.+?__|\*\*.+?\*\*)', re.S)


def tokens(text):
    for part in TOKEN.split(text):
        if not part:
            continue
        for mark, kind in (('==', 'read'), ('!!', 'indict'), ('~~', 'opp'), ('__', 'u'), ('**', 'b')):
            if part.startswith(mark) and part.endswith(mark) and len(part) >= 2 * len(mark):
                yield kind, part[len(mark):-len(mark)]
                break
        else:
            yield 'plain', part


class Builder:
    def __init__(self, spec, verbatim):
        self.v = verbatim
        self.hl = COLORS[spec.get('highlight', 'cyan').lower()]
        self.ihl = COLORS[spec.get('indict_highlight', 'magenta').lower()]
        self.ohl = COLORS[spec.get('opp_highlight', spec.get('highlight', 'cyan')).lower()]
        self.doc = Document(TEMPLATE)
        if not verbatim:
            self._strip_template()
        self.first = True

    def _strip_template(self):
        part = self.doc.part._settings_part
        st = part.element
        for el in st.findall(qn('w:attachedTemplate')):
            rid = el.get(qn('r:id'))
            st.remove(el)
            if rid and rid in part.rels:
                part.drop_rel(rid)

    # ---------- paragraph helpers ----------
    def para(self, style=None, align=None, gap=False):
        if gap and not self.first:
            self.doc.add_paragraph()
        self.first = False
        p = self.doc.add_paragraph()
        if style and self.v:
            p.style = self.doc.styles[style]
        if align:
            p.alignment = align
        return p

    def run(self, p, text, size=None, bold=None, underline=None, hl=None, color=None, cstyle=None):
        r = p.add_run(text)
        if cstyle and self.v:
            r.style = self.doc.styles[cstyle]
        if size is not None:
            r.font.size = Pt(size)
        if bold is not None:
            r.bold = bold
        if underline is not None:
            r.underline = underline
        if hl is not None:
            r.font.highlight_color = hl
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        return r

    # ---------- headings ----------
    def heading(self, text, level):
        style = {1: 'Heading 1', 2: 'Heading 2', 3: 'Heading 3', 4: 'Heading 4'}[level]
        size = {1: 26, 2: 22, 3: 16, 4: 13}[level]
        under = level in (2, 3)
        align = WD_ALIGN_PARAGRAPH.CENTER if level <= 3 else None
        p = self.para(style, align, gap=True)
        for kind, t in tokens(text):
            hl = self.ihl if kind == 'indict' else (self.hl if kind == 'read' else None)
            if self.v:
                # style carries size/bold; only add underline where marked (tags) or style (hat/block)
                self.run(p, t, underline=True if kind == 'u' else None, hl=hl)
            else:
                self.run(p, t, size=size, bold=True, underline=True if (under or kind == 'u') else None, hl=hl)
        return p

    # ---------- items ----------
    def tag(self, item):
        p = self.heading(item['text'], 4)
        if not self.v and item.get('color'):
            for r in p.runs:
                r.font.color.rgb = RGBColor.from_string(item['color'])

    def cite(self, item):
        p = self.para()
        r = self.run(p, item['short'], size=13, bold=True, cstyle='Style 13 pt Bold')
        if self.v:
            r.underline = False  # Verbatim Cite style underlines; your files don't
        full = item.get('full', '').strip()
        if full:
            self.run(p, ' ' + full, size=11, bold=False)

    def card_para(self, text):
        p = self.para()
        for kind, t in tokens(text):
            if kind == 'plain':
                self.run(p, t, size=8)
            elif kind == 'read':
                self.run(p, t, size=11, bold=True, underline=True, hl=self.hl, cstyle='Style Underline')
            elif kind == 'indict':
                self.run(p, t, size=11, bold=True, underline=True, hl=self.ihl, cstyle='Style Underline')
            elif kind == 'opp':
                self.run(p, t, size=11, bold=True, underline=True, hl=self.ohl, cstyle='Style Underline')
            elif kind == 'u':
                self.run(p, t, size=11, bold=True, underline=True, cstyle='Style Underline')
            elif kind == 'b':
                self.run(p, t, size=8, bold=True)

    def card(self, item):
        for t in item['paras']:
            self.card_para(t)

    def condensed(self, item):
        p = self.para(); self.run(p, '<<<TEXT CONDENSED NONE OMITTED>>>', size=11)
        p = self.para(); self.run(p, item['text'], size=3)
        p = self.para(); self.run(p, '<<<PARAGRAPH INTEGRITY RESUMES>>>', size=11)

    def analytic(self, item, gap=True):
        p = self.para(gap=item.get('gap', gap))
        for kind, t in tokens(item['text']):
            self.run(p, t, size=13, bold=True, underline=True if kind == 'u' else None,
                     hl=self.ihl if kind == 'indict' else (self.hl if kind == 'read' else None),
                     color=item.get('color'))

    def prose(self, item):
        p = self.para(gap=item.get('gap', True))
        size = item.get('size', 11)
        for kind, t in tokens(item['text']):
            self.run(p, t, size=size, bold=True if kind in ('b', 'read') else None,
                     underline=True if kind in ('u', 'read') else None,
                     hl=self.hl if kind == 'read' else None)

    # ---------- lay responses ----------
    def response(self, item):
        """Numbered lay response: bold 13pt tagline, then spoken prose. No tag = analytic."""
        n = item.get('n')
        tag = item.get('tag')
        if tag:
            p = self.para(gap=True)
            self.run(p, (f'{n}) ' if n else '') + tag, size=13, bold=True)
            self.prose({'text': item['text'], 'gap': False})
        else:
            self.prose({'text': (f'{n}) ' if n else '') + item['text'], 'gap': True})

    def label(self, item):
        p = self.para(gap=True)
        self.run(p, item['text'], size=11, bold=True, underline=True)

    # ---------- copy paragraphs verbatim from another .docx ----------
    _src_cache = {}

    def _src(self, path):
        if path not in self._src_cache:
            self._src_cache[path] = Document(path)
        return self._src_cache[path]

    @staticmethod
    def _style_rpr(sdoc, style_id):
        """Collect run properties a character/paragraph style chain applies (b, u, sz, highlight, color)."""
        props = {}
        styles = sdoc.styles.element
        seen = set()
        while style_id and style_id not in seen:
            seen.add(style_id)
            st = [s for s in styles.findall(qn('w:style')) if s.get(qn('w:styleId')) == style_id]
            if not st:
                break
            st = st[0]
            rpr = st.find(qn('w:rPr'))
            if rpr is not None:
                for child in rpr:
                    tag = child.tag
                    if tag not in props and tag in (qn('w:b'), qn('w:u'), qn('w:sz'), qn('w:highlight'),
                                                     qn('w:color'), qn('w:i'), qn('w:shd')):
                        props[tag] = child
            based = st.find(qn('w:basedOn'))
            style_id = based.get(qn('w:val')) if based is not None else None
        return props

    SIGNOFF = re.compile(r'\s*\|?\s*(?<![:/])//(?!/)\s*\S.*$')

    def copy(self, item):
        """{"type":"copy","src":"file.docx","from":i,"to":j}: paragraphs i..j (python-docx paragraph
        indexes) copied with their exact look. Char styles are flattened into direct formatting so the
        card looks identical in both outputs; numbering is dropped; // sign-offs are stripped from cites."""
        sdoc = self._src(item['src'])
        allps = sdoc.paragraphs
        ps = allps[item['from']: item['to'] + 1]
        for k, p in enumerate(ps):
            p._i = item['from'] + k
        body = self.doc.element.body
        sect = body.find(qn('w:sectPr'))
        seen_text = 0
        for p in ps:
            if not p.text.strip():
                continue
            e = copy.deepcopy(p._p)
            ppr = e.find(qn('w:pPr'))
            para_props = {}
            if ppr is not None:
                ps_el = ppr.find(qn('w:pStyle'))
                if ps_el is not None:
                    sid = ps_el.get(qn('w:val'))
                    sname = ''
                    for st in sdoc.styles.element.findall(qn('w:style')):
                        if st.get(qn('w:styleId')) == sid:
                            nm = st.find(qn('w:name')); sname = (nm.get(qn('w:val')) if nm is not None else '').lower()
                    # card text mis-styled as a Pocket/Hat/Block heading must not inherit giant heading fonts
                    if not (sname in ('heading 1', 'heading 2', 'heading 3', 'title') or sname.startswith('heading 1')):
                        para_props = self._style_rpr(sdoc, sid)
                    ppr.remove(ps_el)
                for np_ in ppr.findall(qn('w:numPr')):
                    ppr.remove(np_)
                for pb in ppr.findall(qn('w:pageBreakBefore')):
                    ppr.remove(pb)
            for r in e.iter(qn('w:r')):
                rpr = r.find(qn('w:rPr'))
                if rpr is None:
                    rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
                inherited = dict(para_props)
                rs = rpr.find(qn('w:rStyle'))
                if rs is not None:
                    inherited.update(self._style_rpr(sdoc, rs.get(qn('w:val'))))
                    rpr.remove(rs)
                for tag, el in inherited.items():
                    if rpr.find(tag) is None:
                        rpr.append(copy.deepcopy(el))
            # hyperlinks / images: re-point relationships into this document
            for node in e.iter():
                for attr in (qn('r:id'), qn('r:embed')):
                    rid = node.get(attr)
                    if rid and rid in sdoc.part.rels:
                        rel = sdoc.part.rels[rid]
                        new = (self.doc.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
                               if rel.is_external else self.doc.part.relate_to(rel.target_part, rel.reltype))
                        node.set(attr, new)
            has_hl = e.find('.//' + qn('w:highlight')) is not None
            if 'signoff_paras' in item:
                if p._i in item['signoff_paras']:
                    self._strip_signoff(e)
            elif seen_text < 3 and not has_hl and item.get('strip_signoff', True):
                self._strip_signoff(e)   # cite line and the URL line under it
            rn = item.get('renumber', {})
            if str(p._i) in rn or p._i in rn:
                self._renumber(e, rn.get(str(p._i), rn.get(p._i)))
            if self.v and p._i in item.get('tag_paras', ()):
                ppr = e.find(qn('w:pPr'))
                if ppr is None:
                    ppr = OxmlElement('w:pPr'); e.insert(0, ppr)
                pst = OxmlElement('w:pStyle'); pst.set(qn('w:val'), 'Heading4'); ppr.insert(0, pst)
            seen_text += 1
            sect.addprevious(e)
        self.first = False

    LEADNUM = re.compile(r'^\s*(\[\d+\]|\(\d+\)|\d+\s*[\.\)\]:])\s*')

    def _renumber(self, p_el, n):
        """Replace any leading response number ('1.', '[2]', '3)') with 'n] ' in the paragraph's text runs."""
        ts = [t for t in p_el.iter(qn('w:t'))]
        full = ''.join(t.text or '' for t in ts)
        m = self.LEADNUM.match(full)
        cut = m.end() if m else len(full) - len(full.lstrip())
        pos = 0
        for t in ts:
            txt = t.text or ''
            if pos + len(txt) <= cut:
                pos += len(txt); t.text = ''; continue
            keep_from = max(0, cut - pos)
            t.text = txt[keep_from:]
            break
        first = next((t for t in ts if t.text), ts[0] if ts else None)
        if first is not None:
            first.text = f'{n}] ' + (first.text or '')
            first.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')

    def _strip_signoff(self, p_el):
        ts = list(p_el.iter(qn('w:t')))
        full = ''.join(t.text or '' for t in ts)
        m = self.SIGNOFF.search(full)
        if not m:
            return
        cut = m.start()
        pos = 0
        for t in ts:
            txt = t.text or ''
            if pos + len(txt) <= cut:
                pos += len(txt); continue
            keep = max(0, cut - pos)
            t.text = txt[:keep]
            pos += len(txt)

    def build(self, items):
        for it in items:
            t = it['type']
            if t == 'response': self.response(it); continue
            if t == 'label': self.label(it); continue
            if t == 'copy':
                if it.get('tag'):
                    self.tag({'text': it['tag']})
                self.copy(it); continue
            if t == 'pocket': self.heading(it['text'], 1)
            elif t == 'hat': self.heading(it['text'], 2)
            elif t == 'block': self.heading(it['text'], 3)
            elif t == 'tag': self.tag(it)
            elif t == 'cite': self.cite(it)
            elif t == 'card': self.card(it)
            elif t == 'condensed': self.condensed(it)
            elif t == 'analytic': self.analytic(it)
            elif t == 'sub': self.analytic(it, gap=False)
            elif t == 'prose': self.prose(it)
            elif t == 'blank': self.doc.add_paragraph()
            else: raise ValueError(f'unknown item type: {t}')
        return self.doc


def lint(items):
    """Catch the formatting mistakes that matter before Word does."""
    probs = []
    for i, it in enumerate(items):
        texts = it.get('paras') or ([it['text']] if it.get('text') else [])
        for t in texts:
            for m in ('==', '!!', '~~', '__', '**'):
                if t.count(m) % 2:
                    probs.append(f'item {i} ({it["type"]}): unbalanced {m!r}')
        if it['type'] == 'tag' and i + 1 < len(items) and items[i + 1]['type'] not in ('cite', 'copy'):
            probs.append(f'item {i}: tag not followed by a cite (fine only for analytic-only tags)')
        if it['type'] == 'cite' and re.search(r'(^|\s)//', it.get('full', '')):
            probs.append(f'item {i}: cite contains a // sign-off; drop it')
        if it['type'] == 'card' and not any('==' in p or '!!' in p for p in it['paras']):
            probs.append(f'item {i}: card has no read (==) or indict (!!) text')
    return probs


def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]
    out = out[:-5] if out.endswith('.docx') else out
    for p in lint(spec['items']):
        print('WARN', p)
    Builder(spec, verbatim=True).build(spec['items']).save(out + '_verbatim.docx')
    Builder(spec, verbatim=False).build(spec['items']).save(out + '.docx')
    print('wrote', out + '_verbatim.docx', 'and', out + '.docx')


if __name__ == '__main__':
    main()
