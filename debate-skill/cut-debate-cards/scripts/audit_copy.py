"""Audit copied cards: every paragraph a `copy` item pulled from a source must appear in the output with identical text and highlight runs.
Usage: python3 audit_copy.py spec.json OUTPUT.docx  -> counts of identical / signoff-stripped / MISMATCH, plus highlight-color totals."""
import json, re, sys
from collections import Counter
from docx import Document
from docx.oxml.ns import qn
items=json.load(open(sys.argv[1]))['items']
out=Document(sys.argv[2])
def sig(p, sizes=False):
    rs=[]
    for r in p._p.iter(qn('w:r')):
        t=''.join(x.text or '' for x in r.iter(qn('w:t')))
        if not t: continue
        h=r.find('.//'+qn('w:highlight')); h=h.get(qn('w:val')) if h is not None else None
        rs.append((t,h))
    # merge adjacent same-highlight runs
    m=[]
    for t,h in rs:
        if m and m[-1][1]==h: m[-1]=(m[-1][0]+t,h)
        else: m.append((t,h))
    return tuple(m)
outsig=Counter(sig(p) for p in out.paragraphs if p.text.strip())
outtext=[p.text for p in out.paragraphs]
outset=set(outtext)
docs={}
tot=ok=sign=bad=0; badl=[]
hl_src=Counter(); hl_out=Counter()
for it in items:
    if it['type']!='copy': continue
    d=docs.setdefault(it['src'],Document(it['src']))
    for p in d.paragraphs[it['from']:it['to']+1]:
        if not p.text.strip(): continue
        tot+=1; s=sig(p)
        for t,h in s:
            if h: hl_src[h]+=len(t)
        if outsig[s]>0: ok+=1
        elif any(o and p.text.startswith(o.rstrip()) and '//' in p.text[len(o.rstrip()):] for o in outset): sign+=1
        else: bad+=1; badl.append(p.text[:90])
for p in out.paragraphs:
    for t,h in sig(p):
        if h: hl_out[h]+=len(t)
print(f'copied card paragraphs: {tot} | identical text+highlights: {ok} | identical except //signoff removed: {sign} | MISMATCH: {bad}')
for b in badl[:10]: print('   MISMATCH:',b)
print('highlight colors (chars) in sources used:',dict(hl_src)); print('highlight colors (chars) in output    :',dict(hl_out))
