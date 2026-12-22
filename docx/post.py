from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=Document('raw.docx')
def set_borders(tbl,color='D2DADD',sz='4',inside=True):
    tp=tbl._tbl.tblPr
    for e in tp.findall(qn('w:tblBorders')): tp.remove(e)
    b=OxmlElement('w:tblBorders')
    for side in ('top','left','bottom','right')+(('insideH','insideV') if inside else ()):
        e=OxmlElement('w:'+side); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),sz); e.set(qn('w:space'),'0'); e.set(qn('w:color'),color); b.append(e)
    tp.append(b)
def shade_cell(cell,fill):
    tcp=cell._tc.get_or_add_tcPr()
    for e in tcp.findall(qn('w:shd')): tcp.remove(e)
    sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),fill); tcp.append(sh)
def cell_margins(tbl):
    tp=tbl._tbl.tblPr
    m=OxmlElement('w:tblCellMar')
    for side,w in (('top',50),('left',90),('bottom',50),('right',90)):
        e=OxmlElement('w:'+side); e.set(qn('w:w'),str(w)); e.set(qn('w:type'),'dxa'); m.append(e)
    tp.append(m)
for t in d.tables:
    stats = all(p.style.name=='Stats' for c in t.rows[0].cells for p in c.paragraphs)
    set_borders(t, 'D2DADD')
    cell_margins(t)
    tw=t._tbl.tblPr.find(qn('w:tblW'))
    if tw is None: tw=OxmlElement('w:tblW'); t._tbl.tblPr.append(tw)
    tw.set(qn('w:type'),'pct'); tw.set(qn('w:w'),'5000')
    for ri,row in enumerate(t.rows):
        for c in row.cells:
            if ri==0 and not stats: shade_cell(c,'E9EEF0')
            if stats: shade_cell(c,'F3F6F6')
            for p in c.paragraphs:
                if not stats: p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after=Pt(2); p.paragraph_format.space_before=Pt(1); p.paragraph_format.first_line_indent=Cm(0)
                from docx.text.run import Run
                for rr in p._p.iter(qn('w:r')):
                    Run(rr,p).font.size=Pt(8)
                for r in p.runs:
                    r.font.size=Pt(8)
                    if ri==0 and not stats: r.font.bold=True
                    if stats and r.bold: r.font.size=Pt(14); r.font.color.rgb=RGBColor(0x1C,0x4F,0x8C)
    if ri==0:
        pass
# header row repeat
for t in d.tables:
    trpr=t.rows[0]._tr.get_or_add_trPr(); h=OxmlElement('w:tblHeader'); trpr.append(h)
# rows must not split across pages; breathing room after tables
for t in d.tables:
    for row in t.rows:
        trpr=row._tr.get_or_add_trPr(); trpr.append(OxmlElement('w:cantSplit'))
    nxt=t._tbl.getnext()
    if nxt is not None and nxt.tag==qn('w:p'):
        from docx.text.paragraph import Paragraph
        Paragraph(nxt,d).paragraph_format.space_before=Pt(8)
# footer page numbers
sec=d.sections[0]; fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
def fld(par,instr):
    r=par.add_run(); 
    for typ,txt in (('begin',None),(None,instr),('end',None)):
        if typ:
            e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),typ); r._r.append(e)
        else:
            e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=txt; r._r.append(e)
    r.font.size=Pt(9); r.font.color.rgb=RGBColor(0x52,0x62,0x6D)
fld(fp,' PAGE ')
# images: keep within width and center
for p in d.paragraphs:
    if p._p.xpath('.//w:drawing'):
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
# code blocks: keep lines together somewhat, no justify
for p in d.paragraphs:
    if p.style.name=='Source Code': p.alignment=WD_ALIGN_PARAGRAPH.LEFT
# keep titles/links with what follows
ps=d.paragraphs
for i,par in enumerate(ps[:-1]):
    nxt=ps[i+1]
    if par.style.name in ('Callout','CalloutOk') and par.runs and all(r.bold for r in par.runs if r.text.strip()) and len(par.text)<90 and nxt.style.name==par.style.name:
        par.paragraph_format.keep_with_next=True
    if par._p.xpath('.//w:hyperlink') and par.text.strip()=='Отвори в Colab':
        par.paragraph_format.keep_with_next=True
for pm in d.element.body.iter(qn('w:pgMar')):
    for a,v in (('w:gutter','0'),('w:header','708'),('w:footer','708')):
        if pm.get(qn(a)) is None: pm.set(qn(a),v)
st_el=d.settings.element
for z in st_el.findall(qn('w:zoom')): st_el.remove(z)
d.core_properties.title='Проверка на доказателството на хипотезата на Риман с помощта на Claude, Lean и Colab'
d.core_properties.author='Димитър Петков Цветков'
d.core_properties.language='bg-BG'
for _p in d.element.body.iter(qn('w:p')):
    if _p.find('.//'+qn('w:drawing')) is not None:
        from docx.text.paragraph import Paragraph as _P
        _pp=_P(_p,d); _pp.alignment=WD_ALIGN_PARAGRAPH.CENTER; _pp.paragraph_format.first_line_indent=Cm(0)
        _pp.paragraph_format.space_before=Pt(4); _pp.paragraph_format.space_after=Pt(2)
d.save('out.docx')
