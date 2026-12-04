"""Presentation helpers; charts are derived from the actual Markdown table values."""
import math
import re
from html import escape
from bs4 import BeautifulSoup

def focus_icons(focus, home):
    soup=BeautifulSoup(home,'html.parser')
    logos={name:str(soup.select_one('svg[aria-label="'+name+'"]')).replace('viewbox=','viewBox=') for name in ('C','Go','React','SQLite')}
    icons={"gpu":"<svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.4\"><rect x=\"5\" y=\"5\" width=\"14\" height=\"14\" rx=\"1\"/><rect x=\"9\" y=\"9\" width=\"6\" height=\"6\"/><path d=\"M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3\"/></svg>","model":"<svg aria-hidden=\"true\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.4\"><path d=\"M5 5l7 4m-7-4 7 10m-7 4 7-10m-7 10 7-4m0-6 7 3m-7 3 7-3\"/><circle cx=\"5\" cy=\"5\" r=\"2\" fill=\"#000\"/><circle cx=\"5\" cy=\"19\" r=\"2\" fill=\"#000\"/><circle cx=\"12\" cy=\"9\" r=\"2\" fill=\"#000\"/><circle cx=\"12\" cy=\"15\" r=\"2\" fill=\"#000\"/><circle cx=\"19\" cy=\"12\" r=\"2\" fill=\"#000\"/></svg>"}
    def item(label, svg):
        return '<span class="focus-item" title="'+escape(label,quote=True)+'">'+svg+'<span>'+escape(label)+'</span></span>'
    rows={
      'LLM inference / GPU kernels':item('LLM inference / GPU kernels',icons['gpu']),
      'Model training / Evaluation':item('Model training / Evaluation',icons['model']),
      'C / Go':item('C',logos['C'])+item('Go',logos['Go']),
      'React / SQLite':item('React',logos['React'])+item('SQLite',logos['SQLite']),
    }
    # Match the source SVG serialization exactly, preserving the original logo paths.
    for name in logos:
        logo=re.search(r'<svg aria-label="'+re.escape(name)+r'"[^>]*>.*?</svg>',home,re.S)
        if logo is None:raise ValueError('Missing logo '+name)
        logos[name]=logo[0].replace('viewbox=','viewBox=')
    rows['C / Go']=item('C',logos['C'])+item('Go',logos['Go'])
    rows['React / SQLite']=item('React',logos['React'])+item('SQLite',logos['SQLite'])
    return '<ul class="focus-list">'+''.join('<li>'+rows.get(li.get_text(strip=True),escape(li.get_text(strip=True)))+'</li>' for li in focus.find_all('li'))+'</ul>'

def parse_value(s):
    m=re.fullmatch(r'(約)?([\d,.]+)\s*(t/s|ms|%|秒)',s.strip())
    return (float(m[2].replace(',','')),m[3],s.strip()) if m else None

def axis_limit(values,unit):
    if unit=='%':return 100
    n=max(values)
    if n<=0:return 1
    p=10**math.floor(math.log10(n))
    return next(x*p for x in (1,2,5,10) if x*p>=n)

def metric(unit,labels,rows,paired):
    maxval=axis_limit([v[0] for _,values in rows for v in values],unit)
    key='<div class="metric-key">'+''.join('<span><i'+(' class="after"' if i else '')+'></i>'+escape(l)+'</span>' for i,l in enumerate(labels))+'</div>' if paired else ''
    title=({'t/s':'推論速度','ms':'処理時間'}.get(unit,unit) if paired else labels[0])
    output='<div class="metric"><div class="metric-title">'+escape(title)+' ('+escape(unit)+')</div><div class="metric-axis">0 — '+format(maxval,'g')+' '+escape(unit)+'</div>'+key
    for name,values in rows:
        output+='<div class="metric-row"><div class="metric-label">'+escape(name)+'</div>'
        for i,(n,_,label) in enumerate(values):
            output+='<div class="metric-bar"><div class="metric-track" aria-hidden="true"><span class="metric-fill'+(' after' if not paired or i else '')+'" style="width:'+format(n/maxval*100,'.4f')+'%"></span></div><span class="metric-value">'+escape(label)+'</span></div>'
        output+='</div>'
    return output+'</div>'

def chart_from_table(table):
    trs=[[td.get_text(strip=True) for td in tr.find_all(['th','td'])] for tr in table.find_all('tr')]
    if len(trs)<2 or any(len(r)!=3 for r in trs):return ''
    headers,*data=trs
    rows=[(r[0],[parse_value(v) for v in r[1:]]) for r in data]
    if any(v is None for _,values in rows for v in values):return ''
    blocks=[]
    if all(v[0][1]==v[1][1] for _,v in rows):
        for unit in dict.fromkeys(v[0][1] for _,v in rows):
            blocks.append(metric(unit,headers[1:],[r for r in rows if r[1][0][1]==unit],True))
    elif all(all(v[i][1]==rows[0][1][i][1] for _,v in rows) for i in (0,1)):
        for i in (0,1):
            blocks.append(metric(rows[0][1][i][1],[headers[i+1]],[(name,[v[i]]) for name,v in rows],False))
    else:return ''
    return '<figure class="benchmark" aria-label="実測値の比較グラフ"><div class="metric-grid">'+''.join(blocks)+'</div><figcaption>元の表に記載された測定値。尺度は指標ごとに独立し、ゼロから表示しています。</figcaption></figure>'

def decorate_tables(markup):
    def replace(m):
        table=m[0]
        return chart_from_table(BeautifulSoup(table,'html.parser').table)+'<div class="table-scroll" role="region" aria-label="測定値の表" tabindex="0">'+table+'</div>'
    return re.sub(r'<table(?:\s[^>]*)?>[\s\S]*?</table>',replace,markup)
