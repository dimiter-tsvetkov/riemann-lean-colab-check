import sys
from docx import Document
d=Document(sys.argv[1])
from docx.oxml.ns import qn
def txt(p): return ''.join(t.text or '' for t in p.iter(qn('w:t')))
body=d.element.body
for el in body.iterchildren():
    if el.tag==qn('w:p'):
        st=el.find('.//'+qn('w:pStyle')); s=st.get(qn('w:val')) if st is not None else ''
        t=txt(el)
        if s=='SourceCode': print('[code %d chars]'%len(t)); continue
        if t.strip(): print('<%s> %s'%(s,t))
        elif el.find('.//'+qn('w:drawing')) is not None: print('[figure]')
    elif el.tag==qn('w:tbl'):
        for tr in el.iter(qn('w:tr')):
            print(' | '.join(txt(tc) for tc in tr.iter(qn('w:tc'))))
