from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=Document('ref0.docx')
st=d.styles
BY={x.style_id:x for x in st}
BODY='Arial'; MONO='Courier New'
def font(s,name=BODY,size=None,bold=None,color=None,italic=None):
    s.font.name=name
    rpr=s.element.get_or_add_rPr(); rf=rpr.find(qn('w:rFonts'))
    if rf is None: rf=OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),name)
    for a in ('w:asciiTheme','w:hAnsiTheme','w:cstheme','w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    if size: s.font.size=Pt(size)
    if bold is not None: s.font.bold=bold
    if italic is not None: s.font.italic=italic
    if color: s.font.color.rgb=RGBColor.from_string(color)
def para(s,before=0,after=6,line=1.25,align=None,keep=False,left=None):
    pf=s.paragraph_format; pf.space_before=Pt(before); pf.space_after=Pt(after); pf.line_spacing=line
    if align is not None: pf.alignment=align
    if keep: pf.keep_with_next=True
    if left is not None: pf.left_indent=Cm(left)
def shade(s,fill,border=None,pad=None):
    ppr=s.element.get_or_add_pPr()
    for t in ('w:pBdr','w:shd'):
        e=ppr.find(qn(t)); 
        if e is not None: ppr.remove(e)
    if border:
        bd=OxmlElement('w:pBdr')
        for side in ('top','left','bottom','right'):
            e=OxmlElement('w:'+side); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'6'); e.set(qn('w:space'),'4'); e.set(qn('w:color'),border); bd.append(e)
        ppr.append(bd)
    sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),fill); ppr.append(sh)
J=WD_ALIGN_PARAGRAPH.JUSTIFY
for n in ('Normal','Body Text','First Paragraph','Compact','Block Text'):
    try: s=st[n]
    except KeyError: continue
    font(s,size=10); 
    para(s,after=6 if n!='Compact' else 2,align=J if n!='Normal' else None)
font(BY['Title'],size=22,bold=True,color='14202A'); para(BY['Title'],before=6,after=10,line=1.1,align=WD_ALIGN_PARAGRAPH.CENTER,keep=True)
for n,sz,b,a,c in [('Heading 1',16,18,6,'1C4F8C'),('Heading 2',13,14,4,'1C4F8C'),('Heading 3',11.5,12,3,'14202A'),('Heading 4',10.5,8,2,'52626D')]:
    s=BY[n.replace(' ','')]; font(s,size=sz,bold=True,color=c); para(s,before=b,after=a,line=1.15,keep=True,align=WD_ALIGN_PARAGRAPH.LEFT)

if 'SourceCode' not in BY:
    _s=st.add_style('Source Code',WD_STYLE_TYPE.PARAGRAPH); _s.base_style=st['Normal']; BY['SourceCode']=_s
    _s.element.set(qn('w:styleId'),'SourceCode')
font(BY['SourceCode'],MONO,8)
sc=BY['SourceCode']; para(sc,before=0,after=0,line=1.05,align=WD_ALIGN_PARAGRAPH.LEFT); shade(sc,'EEF2F4','D2DADD')
# char style for inline code
if 'VerbatimChar' not in BY:
    _c=st.add_style('Verbatim Char',WD_STYLE_TYPE.CHARACTER); _c.element.set(qn('w:styleId'),'VerbatimChar'); BY['VerbatimChar']=_c
font(BY['VerbatimChar'],MONO,9)
# hyperlink style
for x in st:
    if x.name=='Hyperlink': x.font.color.rgb=RGBColor.from_string('1C4F8C'); x.font.underline=False
def newp(name,base='Normal'):
    ex=[x for x in st if x.name==name]
    s=ex[0] if ex else st.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    s.base_style=[x for x in st if x.name==base][0]; s.quick_style=True; return s
s=newp('Callout','Body Text'); font(s,size=10); para(s,before=3,after=3,align=J,line=1.2); shade(s,'E2EDF8','1C4F8C')
s=newp('CalloutOk','Body Text'); font(s,size=10); para(s,before=3,after=3,align=J,line=1.2); shade(s,'E1F2EB','17795A')
s=newp('Zelen','Body Text'); font(s,size=13,bold=True,color='0A9D4F'); para(s,before=8,after=8,align=WD_ALIGN_PARAGRAPH.CENTER)
s=newp('Congrats','Body Text'); font(s,size=16,bold=True,color='0A9D4F'); para(s,before=14,after=14,align=WD_ALIGN_PARAGRAPH.CENTER); shade(s,'E1F2EB','0A9D4F')
s=newp('Eyebrow'); font(s,size=9,bold=True,color='52626D'); para(s,after=4,align=WD_ALIGN_PARAGRAPH.LEFT)
s=newp('Lede','Body Text'); font(s,size=12,color='52626D'); para(s,after=10,align=J)
s=newp('Author'); font(s,size=10.5,bold=False); para(s,before=18,after=8,align=WD_ALIGN_PARAGRAPH.CENTER)
s=newp('Abstract','Body Text'); font(s,size=10,color='333333'); para(s,after=6,align=J)
s=newp('Credit'); font(s,size=9,italic=True,color='52626D'); para(s,after=8,align=WD_ALIGN_PARAGRAPH.CENTER)
s=newp('FigCaption'); font(s,size=9,color='52626D'); para(s,after=8,align=WD_ALIGN_PARAGRAPH.CENTER)
s=newp('Stats'); font(s,size=9.5); para(s,after=0,align=WD_ALIGN_PARAGRAPH.CENTER)
s=newp('Reference','Compact'); font(s,size=9); para(s,after=3,align=WD_ALIGN_PARAGRAPH.LEFT,left=0.9); s.paragraph_format.first_line_indent=Cm(-0.9)

# --- single spacing, no paragraph spacing, first-line indents ---
for x in st:
    if x.type==WD_STYLE_TYPE.PARAGRAPH:
        x.paragraph_format.line_spacing=1.0
for n in ('Normal','Body Text','First Paragraph','Compact','Block Text'):
    try: s=st[n]
    except KeyError: continue
    s.paragraph_format.space_before=Pt(0); s.paragraph_format.space_after=Pt(0)
for n in ('Body Text','First Paragraph'):
    st[n].paragraph_format.first_line_indent=Cm(1.0)
for n in ('Abstract','Lede'):
    s=[x for x in st if x.name==n][0]; s.paragraph_format.space_after=Pt(0); s.paragraph_format.first_line_indent=Cm(1.0)
for n in ('Heading1','Heading2','Heading3','Heading4'):
    BY[n].paragraph_format.first_line_indent=Cm(1.0)
for n in ('Zelen','Congrats','Stats','FigCaption','Author','Credit','Eyebrow'):
    [x for x in st if x.name==n][0].paragraph_format.first_line_indent=Cm(0)
BY['Heading3'].paragraph_format.space_before=Pt(16); BY['Heading3'].paragraph_format.space_after=Pt(4)
_p=BY['Heading3'].element.get_or_add_pPr(); _bd=OxmlElement('w:pBdr'); _e=OxmlElement('w:bottom')
for k,v in (('val','single'),('sz','6'),('space','2'),('color','1C4F8C')): _e.set(qn('w:'+k),v)
_bd.append(_e); _p.append(_bd)
BY['Heading4'].paragraph_format.space_before=Pt(6); BY['Heading4'].paragraph_format.space_after=Pt(2)
# Bulgarian language default
rpr=d.styles.element.find(qn('w:docDefaults')).find(qn('w:rPrDefault')).find(qn('w:rPr'))
lang=rpr.find(qn('w:lang'))
if lang is None: lang=OxmlElement('w:lang'); rpr.append(lang)
lang.set(qn('w:val'),'en-US'); lang.set(qn('w:eastAsia'),'en-US'); lang.set(qn('w:bidi'),'ar-SA')
# page
sec=d.sections[0]; sec.page_width=Cm(21); sec.page_height=Cm(29.7)
for a in ('left_margin','right_margin'): setattr(sec,a,Cm(2.2))
sec.top_margin=Cm(2.2); sec.bottom_margin=Cm(2.2)
d.save('en/ref.docx')
