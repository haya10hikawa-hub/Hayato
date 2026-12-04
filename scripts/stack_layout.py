"""Markdown-driven project index; preserve project-specific Lenia specimens."""
from bs4 import BeautifulSoup
from html import escape
import re

CSS = '#works .journey{padding-bottom:12px}'

def read_tables(src):
    text=(src/'stack.md').read_text(encoding='utf-8')
    main=text.split('## Technical references',1)[0]
    def rows(s,n):
        return [c for line in s.splitlines() if line.startswith('|') for c in [[v.strip() for v in line.strip('|').split('|')]] if len(c)==n and c[0] not in ('Layer','Project') and not c[0].startswith('---')]
    return rows(main,4)

def read_stack(src):
    return [r[:3] for r in read_tables(src)]

def read_references(src):
    section=(src/'stack.md').read_text(encoding='utf-8').split('## Technical references',1)[1]
    references={}
    for line in section.splitlines():
        if not line.startswith('|'):continue
        cells=[v.strip() for v in line.strip('|').split('|')]
        if len(cells)!=4 or cells[0]=='Project' or cells[0].startswith('---'):continue
        key, relationship, name, url=cells
        assert url.startswith('https://')
        references.setdefault(key,[]).append((relationship,name,url))
    return references

def reference_html(items,linked=False):
    if not items:return ''
    assert len({x[0] for x in items})==1
    label=escape(items[0][0])
    parts=[]
    for _,name,url in items:
        if linked:
            parts.append(f'<a class="reference-mark" href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{escape(name)}</a>')
        else:
            parts.append(f'<span class="reference-mark">{escape(name)}</span>')
    return '<span class="technical-references"><span class="reference-label">'+label+'</span><span class="reference-items">'+' '.join(parts)+'</span></span>'

def apply_stack(home,src):
    soup=BeautifulSoup(home,'html.parser')
    old=soup.select_one('#project-journey')
    rows=read_tables(src)
    cards={a.select_one('[data-project]')['data-project']:a for a in old.select(':scope > article')}
    guides={g.canvas['data-species']:g for g in old.select(':scope > .specimen-guide')}
    names={k:n for _,k,n,_ in rows}
    assert set(names) <= set(cards) == set(guides)
    for k in set(cards)-set(names):
        cards[k].decompose()
        guides[k].decompose()
    for i,(_,key,name,caption) in enumerate(rows,1):
        g=guides[key].extract(); c=cards[key].extract()
        g['style']=c['style']=f'--project-row:{i}'
        c.select_one('.project-card-question').string=caption
        old.append(g);old.append(c)
    section=str(soup.select_one('#works'))
    home=re.sub(r'<section id="works">.*?</section>',lambda _:section,home,count=1,flags=re.S)
    return home.replace('</style>',CSS+'</style>',1)
