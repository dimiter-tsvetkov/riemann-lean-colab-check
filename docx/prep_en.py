import re, subprocess, copy
from bs4 import BeautifulSoup
src='../page/index.html'
b=BeautifulSoup(open(src,encoding='utf8').read(),'html.parser')

for sv in b.select('svg.l-bg'):
    for inner in sv.select('svg.l-en'):
        inner.extract(); sv.insert_after(inner)
# 1. Keep only Bulgarian, drop UI chrome
for sel in ['div.dl-card[lang="bg"]','p.eyebrow','p.sig-line','footer p.credit','footer p.author','p.congrats','p.lede','nav.topbar','script','style','button','.copy','.kind','.l-bg','.skip','.hero-term']:
    for t in b.select(sel): t.decompose()

# 2. SVG -> PNG
CSS=""".bx{fill:#fff;stroke:#14202a;stroke-width:1.4}.bx.acc{fill:#e2edf8;stroke:#1c4f8c}.bx.okc{fill:#e1f2eb;stroke:#17795a}.bx.badc{fill:#fae5e2;stroke:#a3271f}.bx.dash{stroke-dasharray:5 4;fill:none}
.t1{font:600 13px 'DejaVu Sans',sans-serif;fill:#14202a}.t2{font:400 12px 'DejaVu Sans',sans-serif;fill:#52626d}.t3{font:500 12px 'DejaVu Sans',sans-serif;fill:#1c4f8c}.tp{font-size:11.5px}"""
for i,sv in enumerate(b.select('svg')):
    s=str(sv).replace('viewbox=','viewBox=')
    s=re.sub(r'<svg ','<svg xmlns="http://www.w3.org/2000/svg" ',s,1)
    s=re.sub(r'(<svg[^>]*>)',r'\1<style>'+CSS.replace('\\','')+'</style><rect width="100%" height="100%" fill="#fff"/>',s,1)
    open(f'en/fig{i}.svg','w',encoding='utf8').write(s)
    subprocess.run(['rsvg-convert','-z','2.2','-o',f'en/fig{i}.png',f'en/fig{i}.svg'],check=True)
    img=b.new_tag('img',src=f'en/fig{i}.png',alt=sv.get('aria-label',''))
    img['width']='%.1fcm'%(10.0 if i==0 else 11)
    sv.replace_with(img)

# figures -> plain image paragraph + caption
for fg in b.select('figure'):
    img=fg.find('img')
    p=b.new_tag('p'); p.append(img.extract())
    fg.insert_before(p)
    fg.unwrap()
for bd in b.select('.badge'): bd.decompose()
for th in b.select('th'):
    if not th.get_text(strip=True): th.string='\u00a0'

# 3. language wrapper spans -> plain
for sp in b.select('span.l-en'): sp.unwrap()

# 4. headings: strip numbering spans? keep text
for h in b.select('h1,h2,h3,h4'):
    h.attrs={k:v for k,v in h.attrs.items() if k=='id'}

# 5. cell cards / callouts: add leading label for badge


for h in b.select('h3,h4'):
    if h.get_text(strip=True)=='English': h.decompose()
for p in b.find_all('p'):
    if p.get_text(strip=True)=='GRH_Lean_full_check_EN.ipynb':
        p.string=''
        l=b.new_tag('a',href='https://drive.google.com/uc?export=download&id=1S74Bsezh3ezHx6b1ORmHOweBoK8uDYR-'); l.string='GRH_Lean_full_check_EN.ipynb'; p.append(l)
for p in b.find_all('p'):
    if p.get_text(strip=True)=='GRH_Lean_check_EN.ipynb':
        p.string=''
        l=b.new_tag('a',href='https://drive.google.com/uc?export=download&id=1VphHpvT7s6stc6p4NDqBDrnvvm60_0L2'); l.string='GRH_Lean_check_EN.ipynb'; p.append(l)
# cell headers: "8. <h3>Title</h3>" -> <h3>8. Title</h3>
for hd in b.select('header.cell-head'):
    h=hd.find('h3'); num=hd.find(string=True, recursive=False)
    if h is not None:
        n=(num or '').strip()
        h.string=(n+' ' if n else '')+h.get_text()
        hd.replace_with(h)
_in3=False; _n=0
for h in b.find_all(['h2','h3']):
    t=h.get_text(strip=True)
    if h.name=='h2': _in3=t.startswith('3.'); continue
    if _in3 and not t.startswith('Before'):
        _n+=1; h.string='Cell %d. %s'%(_n,t)
for hd in b.select('header.layer-head'):
    hd.unwrap()

# stat tiles -> 3x2 table
tiles=b.select('div.tile')
if tiles:
    tb=b.new_tag('table'); 
    for r in range(0,len(tiles),3):
        tr=b.new_tag('tr')
        for t in tiles[r:r+3]:
            td=b.new_tag('td'); st=b.new_tag('strong'); st.string=t.select_one('.num').get_text()
            td.append(st); td.append(b.new_tag('br')); td.append(t.select_one('.cap').get_text()); tr.append(td)
        tb.append(tr)
    wrap=b.new_tag('div'); wrap['custom-style']='Stats'; wrap.append(tb)
    tiles[0].parent.replace_with(wrap)

# references list: "[n] text"
for li in b.select('ol.refs li'):
    li.find(class_='refnum').string=li.find(class_='refnum').get_text()+' '
for ol in b.select('ol.refs'):
    ol.name='div'
    for li in ol.find_all('li',recursive=False):
        li.name='p'; li['custom-style']=None; del li['custom-style']
        wrapper=b.new_tag('div'); wrapper['custom-style']='Reference'; li.wrap(wrapper)

for p in b.select('p[id^="ref-"]'):
    sp=p.find(class_='refnum')
    if sp is not None: sp['id']=p['id']; del p['id']
# callouts
for a in b.select('aside.callout'):
    kind='CalloutOk' if ('ok' in a['class'] or 'finish' in a['class']) else 'Callout'
    d=b.new_tag('div'); d['custom-style']=kind
    t=a.select_one('.callout-title')
    if t:
        st=b.new_tag('strong'); st.string=t.get_text(); p=b.new_tag('p'); p.append(st); d.append(p)
    body=a.select_one('.callout-body')
    for ch in list(body.children): d.append(ch.extract())
    a.replace_with(d)

# special lines
for sel,style in [('p.sig-line','Zelen'),('p.congrats','Congrats'),('p.eyebrow','Eyebrow'),('p.lede','Lede'),('p.author','Author'),('p.credit','Credit'),('figcaption','FigCaption')]:
    for p in b.select(sel):
        d=b.new_tag('div'); d['custom-style']=style; p.wrap(d)
h1=b.select_one('h1')
if h1:
    d=b.new_tag('div'); d['custom-style']='Title'; p=b.new_tag('p'); p.string=h1.get_text(); d.append(p); h1.replace_with(d)
    extra=BeautifulSoup('<div custom-style="Author"><p><strong>Dimiter Petkov Tsvetkov</strong>, Vasil Levski National Military University</p></div><div custom-style="Abstract"><p><strong>Abstract.</strong> On 20 November 2026, Levent Alpöge announced that, together with Claude, he had found a proof of the Riemann Hypothesis, written in the Lean language <a href="#ref-7">[7]</a>. This article describes how the machine check of this proof can be repeated in Google Colab. It presents two notebooks, the steps of the main check cell by cell, the expected results, the resources used and the correct way to state the outcome. The main check confirms that the library compiles with no assumptions beyond the three standard axioms of Lean. The article was compiled with the assistance of Claude (Anthropic), in the spirit of AIoT.</p></div><div custom-style="Abstract"><p><strong>Keywords:</strong> Riemann Hypothesis; Mathlib; machine checking; Lean; Google Colab; Claude.</p></div>','html.parser')
    for el in list(extra.children): d.insert_after(el) if False else None
    anchor=d
    for el in list(extra.children):
        anchor.insert_after(el); anchor=el

for fc in b.find_all('figcaption'):
    for t in fc.find_all(string=True):
        if 'Only the build (cell 6) is long.' in t:
            t.replace_with(t.replace(' Only the build (cell 6) is long. The check ends in cell 8, shown in green.','').rstrip()+' ')
for t in b.find_all(string=True):
    if 'This page shows how anyone can repeat' in t:
        t.replace_with(t.replace('This page shows how anyone can repeat','This paper shows how anyone can repeat'))
for t in b.find_all(string=True):
    x=str(t); y=x
    y=y.replace('on this page checks','in this paper checks')
    if y!=x: t.replace_with(y)
# 6. code blocks: pre>code, terminal outputs -> pre
for pre in b.select('pre'):
    txt=pre.get_text()
    pre.clear(); c=b.new_tag('code'); c.string=txt.rstrip('\n'); pre.append(c)

open('en/clean.html','w',encoding='utf8').write('<!doctype html><html lang="en"><head><meta charset="utf-8"></head><body>'+str(b.body)+'</body></html>')
