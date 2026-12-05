"""Index a .docx for conversion work: one line per paragraph `<PREFIX><i>|KIND|text` (KIND = H1/H2/H3/TITLE/TAG/CITE/CARD/CARDCTX/TEXT; CARD shows only the highlighted READ text).
Usage: python3 index_doc.py FILE.docx PREFIX out.idx   (also writes out.idx.meta.json)
Paragraph numbers match python-docx doc.paragraphs indexes, which build_cards.py copy items use."""
import sys, re, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_case import run_info, para_style_size, looks_like_cite
from docx import Document
src, tag, out = sys.argv[1], sys.argv[2], sys.argv[3]
d = Document(src)
lines=[]; meta=[]
for i,p in enumerate(d.paragraphs):
    t=p.text.strip().replace('\n',' ').replace('\r',' ')
    if not t: continue
    runs=[run_info(r, para_style_size(p)) for r in p.runs]
    st=(p.style.name or '').lower()
    hl=[r['text'] for r in runs if r['hl']]
    if st.startswith('title') or st in('heading 1','heading 2','heading 3'):
        kind={'title':'TITLE','heading 1':'H1','heading 2':'H2','heading 3':'H3'}.get(st, 'TITLE')
        if len(t)>160: kind='TEXT'  # mis-styled card text
    elif st=='heading 4': kind='TAG'
    elif looks_like_cite(p,runs) or (len(t)>60 and re.match(r"^[A-Z][\w.\-&’' ]{1,45}?\s?(\d{2}|\d{1,2}/\d{1,2}|ND)\b[,.]?\s*[\[(]",t)): kind='CITE'
    elif hl: kind='CARD'
    else:
        small = all((r['size'] or 11)<9 for r in runs if r['text'].strip())
        kind='CARDCTX' if small else 'TEXT'
    bold13 = bool([r for r in runs if r['text'].strip()]) and all(r['b'] and (r['size'] or 11)>=12 for r in runs if r['text'].strip())
    meta.append({'i':i,'kind':kind,'bold13':bold13,'num':bool(re.match(r'^\(?\d+\)',t))})
    if kind=='CARD':
        rd=re.sub(r'\s+',' ',' '.join(hl)).strip()
        lines.append(f"{tag}{i}|CARD|READ: {rd[:700]}")
    elif kind=='CARDCTX':
        lines.append(f"{tag}{i}|CARDCTX|{t[:120]}")
    else:
        lines.append(f"{tag}{i}|{kind}|{t}")
open(out,'w').write('\n'.join(lines))
json.dump(meta,open(out+'.meta.json','w'))
from collections import Counter
print(out, Counter(m['kind'] for m in meta))
