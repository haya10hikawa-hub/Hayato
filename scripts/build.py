"""Build the home page and seven independently addressable project pages."""
from pathlib import Path
import re, base64, os, html, shutil
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
DIST=ROOT/'docs'
DIST.mkdir(exist_ok=True)
shutil.copytree(SRC/'assets', DIST/'assets', dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.npz','specimens.json'))
parser=MarkdownIt('commonmark',{'html':False}).enable('table')
media={'figma:atra-now':'atra-now.html','figure:gpu-benchmark':'gpu-benchmark.html'}
projects={
 'llm-gpu-tuning':('Hardware-aware LLM Inference','work/hardware-aware-llm-inference/index.html',None),
 'atra':('Atra','work/atra/index.html',None),
 'atra-llm-lab':('LLM Training & Evaluation','work/atra/llm-training/index.html',None),
 'cansat':('CanSat','work/cansat/index.html',None),
 'cansat-pcb':('PCB ART WORK DESIGN','work/cansat/pcb/index.html','cansat'),
 'rocket':('Rocket','work/rocket/index.html',None),
 'rocket-pcb':('PCB ART WORK DESIGN','work/rocket/pcb/index.html','rocket'),
}
from stack_layout import read_stack, read_references, reference_html
active_roots={key for _,key,_ in read_stack(SRC)}
for layer, key, title in read_stack(SRC):
    _, path, parent = projects[key]
    projects[key] = (title, path, parent)
def esc(v):return html.escape(str(v),quote=True)
def relative(from_path,to_path):return Path(os.path.relpath(DIST/to_path,(DIST/from_path).parent)).as_posix()
def question(key):
    return (SRC/'projects'/f'{key}.md').read_text(encoding='utf-8').splitlines()[0].removeprefix('# ')
def render(key):
    text=(SRC/'projects'/f'{key}.md').read_text(encoding='utf-8')
    text=re.sub(r'^# [^\n]+\n+','',text,count=1)
    chunks=re.split(r'(?m)^\{\{([\w:-]+)\}\}\s*$',text)
    out=[]
    for i,v in enumerate(chunks):
        if i%2==0:out.append(parser.render(v))
        else:out.append((SRC/'assets'/media[v]).read_text(encoding='utf-8'))
    return ''.join(out).strip().replace('{{atra-preview}}','data:image/svg+xml;base64,'+base64.b64encode((SRC/'assets'/'atra-now.svg').read_bytes()).decode('ascii'))
template=(SRC/'templates'/'home.html').read_text(encoding='utf-8')
match=re.search(r'<section id="works">.*?</section>',template,re.S);assert match
section=BeautifulSoup(match[0],'html.parser')
original={d['data-project']:d for d in section.select('details.journey-card')}
assert set(original)==set(projects)
# Make the LLM Training project point to the Atra Hugging Face organization.
_lab_dest=original['atra-llm-lab'].parent.select_one(':scope > .row-destinations')
_hf_src=original['atra'].parent.select_one(':scope > .row-destinations .destination-hf')
if _lab_dest is not None and _hf_src is not None:
    _lab_dest.clear()
    _hf_link=BeautifulSoup(str(_hf_src),'html.parser').select_one('a')
    _hf_link['href']='https://huggingface.co/Atra-LLMlab'
    _hf_link['title']='Hugging Face — Atra organization'
    _hf_link['aria-label']='Hugging Face — Atra organization'
    _lab_dest.append(_hf_link)
# Snapshot the original source links and visual titles before modifying the home tree.
links={k: ''.join(str(a) for a in d.parent.select(':scope > .row-destinations > a')) for k,d in original.items()}
original['llm-gpu-tuning'].select_one('.journey-title').string=projects['llm-gpu-tuning'][0]
original['atra-llm-lab'].select_one('.journey-title').string=projects['atra-llm-lab'][0]
titles={k: d.select_one('.journey-title').decode_contents() for k,d in original.items()}
seed=(SRC/'assets'/'specimens.json').read_text(encoding='utf-8')
# Promote the existing GPU card, preserving its title, source icon and common layout.
journey=section.select_one('.journey')
research=original['llm-gpu-tuning']
row=research.parent.extract()
row.name='article'
row['class']=['journey-group','project-row']
row['aria-label']=projects['llm-gpu-tuning'][0]
research['class']=['parent' if c=='child' else c for c in research['class']]
guide=section.new_tag('div',attrs={'aria-hidden':'true','class':'journey-guide specimen-guide'})
guide.append(section.new_tag('canvas',attrs={'class':'specimen-canvas','data-species':'llm-gpu-tuning','height':'144','width':'144'}))
journey.insert(0,row)
journey.insert(0,guide)
lab=original['atra-llm-lab']; labrow=lab.parent.extract(); labrow.name='article';labrow['class']=['journey-group','project-row'];labrow['aria-label']=projects['atra-llm-lab'][0];lab['class']=['parent' if c=='child' else c for c in lab['class']];journey.insert(2,labrow)
labguide=section.new_tag('div',attrs={'aria-hidden':'true','class':'journey-guide specimen-guide'});labguide.append(section.new_tag('canvas',attrs={'class':'specimen-canvas','data-species':'atra-llm-lab','width':'144','height':'144'}));journey.insert(2,labguide)
for i,child in enumerate(journey.find_all(recursive=False)):
    child['style']=f'--project-row:{i//2+1}'
for k,d in original.items():
    if projects[k][2] is not None:continue
    a=section.new_tag('a',href=projects[k][1],attrs={'class':' '.join(d['class']+['project-page-link']),'data-project':k,'style':d.get('style',''),'aria-label':projects[k][0]+' の詳細ページ'})
    title=d.select_one('.journey-title').extract()
    stack=section.new_tag('span',attrs={'class':'project-card-copy'});stack.append(title)
    lead=section.new_tag('span',attrs={'class':'project-card-question'});lead.string=question(k) if k in active_roots else '';stack.append(lead);a.append(stack)
    arrow=section.new_tag('span',attrs={'class':'page-arrow','aria-hidden':'true'});arrow.string='↗';a.append(arrow)
    d.replace_with(a)
home_css='''\n/* V26: page navigation instead of inline project bodies. */
#works .project-page-link{min-height:var(--row-height);display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 20px;text-decoration:none;font-size:var(--title);line-height:1.2;font-weight:550;color:#eee;letter-spacing:-.025em}#works .project-page-link.has-sources>.journey-title{max-width:calc(100% - 30px - var(--source-count)*38px)}#works .page-arrow{font-size:18px;color:#969696;flex:none}#works .project-page-link:focus-visible{outline-offset:3px}@media(max-width:700px){#works .project-page-link{padding:0 12px}#works .project-page-link.has-sources>.journey-title{max-width:calc(100% - 24px - var(--source-count)*31px)}}\n'''
home=template[:match.start()]+str(section)+template[match.end():]
home=re.sub(r'<section class="about" id="about">.*?</section>', '', home, flags=re.S)
home=home.replace('<h1 id="portfolio-name">Hayato Hikawa</h1>', '<h1 id="portfolio-name"><a class="profile-name-link" href="profile/index.html" aria-label="Hayato Hikawa のプロフィール">Hayato Hikawa</a></h1>')
home_css+="""
#works .journey{--row-height:112px}#works .project-card-copy{display:flex;flex-direction:column;align-items:flex-start;gap:9px;min-width:0;max-width:100%}#works .project-page-link.has-sources .project-card-copy{max-width:calc(100% - 30px - var(--source-count)*38px)}#works .project-card-question{font-size:13px;line-height:1.55;font-weight:400;letter-spacing:0;color:#b5b5b5;overflow-wrap:anywhere}#works .journey-group:has(>.project-page-link:hover)::before{filter:brightness(1.6)}.profile-entry{border-top:1px solid #333;padding:28px 0 70px;display:grid;grid-template-columns:1fr 2fr;gap:24px}.profile-entry h2{font-size:23px;font-weight:550;margin:0}.profile-entry a{display:flex;justify-content:space-between;gap:12px;align-items:center;text-decoration:none;color:#ccc;border-bottom:1px solid #333;padding:0 0 14px}.profile-entry a:hover{color:white}@media(max-width:700px){#works .journey{--row-height:120px}#works .project-page-link.has-sources .project-card-copy{max-width:calc(100% - 24px - var(--source-count)*31px)}#works .project-card-question{font-size:11px;line-height:1.5}#works .project-card-copy{gap:7px}.profile-entry{grid-template-columns:1fr;gap:16px}.profile-entry h2{font-size:19px}}@media(max-width:380px){#works .journey{--row-height:144px}}
"""

home_css+='\n.profile-name-link{color:inherit;text-decoration:none}.profile-name-link:hover{text-decoration:none}\n'
home=home.replace('</style>',home_css+'</style>',1).replace('/*__SPECIMEN_DATA__*/',seed)
from stack_layout import apply_stack
home=apply_stack(home,SRC)
(DIST/'index.html').write_text(home,encoding='utf-8')
# Separate project template, no live background to distract from the research record.
detail=(SRC/'templates'/'project.html').read_text(encoding='utf-8')
specimen_script=re.findall(r'<script>(.*?)</script>',template,re.S)[-1].replace('/*__SPECIMEN_DATA__*/',seed)
active_projects={k:v for k,v in projects.items() if k in active_roots or v[2] in active_roots}
# Remove previously generated pages for projects excluded by stack.md, retaining source records.
for k,(name,path,parent) in projects.items():
    if k not in active_projects:
        (DIST/path).unlink(missing_ok=True)
for k,(name,path,parent) in active_projects.items():
    rel=lambda p:relative(path,p)
    url=lambda key:rel(projects[key][1])
    parent_key=parent or k
    nav=''.join(f'<a class="{"sub" if p else "main-link"}" href="{esc(url(i))}"'+(' aria-current="page"' if i==k else '')+f'>{esc(n)}</a>' for i,(n,_,p) in active_projects.items())
    crumb=f'<a href="{esc(rel("index.html"))}#works">Projects</a><span>/</span>'
    if parent:crumb+=f'<a href="{esc(url(parent))}">{esc(projects[parent][0])}</a><span>/</span>'
    crumb+=f'<span>{esc(name)}</span>'
    body=BeautifulSoup(render(k),'html.parser')
    # Resolve internal Markdown asset references from the project page's folder.
    for a in body.select('[src], [href]'):
        for attr in ('src','href'):
            val=a.get(attr,'')
            if val.startswith('assets/'):a[attr]=rel(val)
    refs=read_references(SRC).get(k,[])
    if refs:
        credit=BeautifulSoup('<section class="technical-credit"><h2>Technical references</h2>'+reference_html(refs,linked=True)+'<p>技術名は研究の基盤・対象または連携対象を示し、所属・提携・上流での採用を意味しません。</p></section>','html.parser')
        body.append(credit)
    toc=[]
    for i,h in enumerate(body.select('h2,h3'),1):
        h['id']=f'section-{i}';toc.append(f'<a href="#section-{i}">{esc(h.get_text())}</a>')
    children=[i for i,(_,_,p) in active_projects.items() if p==k]
    related=''
    if children:
        related='<section class="related"><h2>関連プロジェクト</h2>'+''.join(f'<a href="{esc(url(i))}">{esc(projects[i][0])}<span aria-hidden="true">↗</span></a>' for i in children)+'</section>'
    elif parent:
        related=f'<section class="related"><h2>親プロジェクト</h2><a href="{esc(url(parent))}">{esc(projects[parent][0])}<span aria-hidden="true">↗</span></a></section>'
    icon=f'<canvas aria-hidden="true" class="specimen-canvas" data-species="{parent_key}" width="144" height="144"></canvas>' if not parent else ''
    data={'title':esc(name),'question':esc(question(k)),'profile':esc(rel('profile/index.html')),'home':esc(rel('index.html')),'nav':nav,'crumb':crumb,'title_markup':titles[k],'sources':f'<div class="sources" aria-label="原本へのリンク">{links[k]}</div>' if links[k] else '', 'specimen':icon,'body':str(body),'related':related,'toc':''.join(toc),'specimen_script':f'<script>{specimen_script}</script>' if icon else ''}
    if parent and not links[k]:data['sources']=''
    result=re.sub(r'\{\{([a-z_]+)\}\}',lambda m:data[m[1]],detail)
    target=DIST/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(result,encoding='utf-8')
legacy=DIST/'work/atra/gpu-llm-kernel-tuning/index.html'
legacy.parent.mkdir(parents=True,exist_ok=True)
legacy.write_text('<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url=../../hardware-aware-llm-inference/index.html"><title>Hardware-aware LLM Inference</title><a href="../../hardware-aware-llm-inference/index.html">Hardware-aware LLM Inference</a></html>',encoding='utf-8')
profile=BeautifulSoup(parser.render((SRC/'profile.md').read_text(encoding='utf-8')),'html.parser')
role=esc(profile.h1.get_text())
sections={}
for heading in profile.find_all('h2'):
    items=[]
    for item in heading.next_siblings:
        if getattr(item,'name',None)=='h2':break
        items.append(str(item))
    sections[heading.get_text().lower()]=''.join(items).strip()
work=BeautifulSoup(sections['projects'],'html.parser')
posts=[]
for heading in work.find_all('h3'):
    items=[]
    for item in heading.next_siblings:
        if getattr(item,'name',None)=='h3':break
        if getattr(item,'name',None)=='p':items.append(item)
    link=items[-1].find('a')
    assert link and link.get('href')
    posts.append('<li><a href="'+esc(link['href'])+'">'+esc(heading.get_text())+'</a>'+''.join(str(p) for p in items[:-1])+'</li>')
lenia_core=next(s for s in re.findall(r'<script>(.*?)</script>',template,re.S) if 'class LeniaWorld' in s)
profile_palette=specimen_script.split('const SPECIMENS =',1)[0]
profile_data={'role':role,'intro':sections['intro'],'focus':sections['focus'],'approach':sections['approach'],'projects':'<ul class="projects">'+''.join(posts)+'</ul>','specimen_script':f'<script>{lenia_core}{profile_palette}</script>'}
pout=DIST/'profile'/'index.html';pout.parent.mkdir(exist_ok=True);pout.write_text(re.sub(r'\{\{([a-z_]+)\}\}',lambda m:profile_data[m[1]],(SRC/'templates'/'profile.html').read_text(encoding='utf-8')),encoding='utf-8')
print(f'Built home + {len(active_projects)} project pages + profile.')
