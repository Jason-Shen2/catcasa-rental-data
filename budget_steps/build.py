"""Produce independent, script-optional pages with a small local comparison widget."""
from .model import *
from html import escape as h
from functools import lru_cache
from research_index.data import names
from collections import defaultdict
from shutil import copyfile
from xml.etree import ElementTree as ET

def js(d):
    return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
@lru_cache(None)
def titles(t):
    result=names()
    for k,v in places.items():
        assert result[k]['country']==v['cc']
    return {k:result[k][t]for k in places}
def cols(cc):return (*kinds(cc),'all')
def count(t,n):
    if t in ('it','id','nl','de'):return f'{n:,}'.replace(',','.')
    if t=='es'and n<10000:return str(n)
    if t=='es':return f'{n:,}'.replace(',','.')
    if t in ('fr','pt'):return f'{n:,}'.replace(',','\u202f')
    return f'{n:,}'
def money(t,cc,n):
    s=count(t,n)
    if cc=='JP':
        if t=='ja':return s+'円'
        if t=='ko':return s+'엔'
        if t in ('zh','zh-hant'):return s+' 日元' if t=='zh'else s+' 日圓'
        return '¥'+s
    if t in ('fr','pt','it','de','es'):return s+'\u00a0€'
    if t in ('nl','id'):return '€\u00a0'+s
    return '€'+s
def answer(t,rec,w):
    if rec['next']:
        return w['next'].format(cap=money(t,rec['cc'],rec['next']),n=count(t,rec['gain']))
    return w['noData'] if rec['categoryTotal']==0 else w['overflow'] if rec['tail'] else w['noHigher']
def groups(t,w):
    sections=defaultdict(list)
    for k,n in titles(t).items():
        sections[places[k]['cc']].append(k)
    return [(cc,sorted(ks,key=lambda k:titles(t)[k].casefold()))for cc,ks in sorted(sections.items(),key=lambda x:w[x[0]])]
def options(t,w,kind,r):
    val=r[kind]
    def option(v,txt):
        return '<option value="'+h(str(v))+'"'+(' selected'if v==val else'')+'>'+h(txt)+'</option>'
    c=r['cc']
    if kind=='k':
        return ''.join('<optgroup label="'+h(w[cc])+'">'+''.join(option(k,titles(t)[k])for k in keys)+'</optgroup>'for cc,keys in groups(t,w))
    if kind=='kind':return ''.join(option(g,w[g])for g in ('all',*kinds(c)))
    q=caps(c)
    return ''.join(option(n,money(t,c,n))for n in(q[:-1]if kind=='lo'else q[1:]))
def controls(t,w,r):
    items=[('k','area'),('kind','kind'),('lo','low'),('hi','high')]
    labels=''.join(f'<label for="{k}"><span>{h(w[v])}</span><select id="{k}">{options(t,w,k,r)}</select></label>'for k,v in items)
    return f'<div id="controls" hidden>{labels}<button id="reset" type="button">{h(w["restore"])}</button></div>'
def details(t,w,r):
    c=r['cc']
    d=places[r['k']]['values']
    headers='<th scope="col">'+h(w['range'])+'</th>'+''.join('<th scope="col">'+h(w['total' if g=='all'else g])+'</th>'for g in cols(c))
    rows=''
    for j,p in enumerate(caps(c)+[None]):
        attr=' data-match="low"' if p==r['lo']else ' data-match="high"'if p==r['hi']else ''
        label=w['anyPrice']if p is None else money(t,c,p)
        rows+=f'<tr{attr}><th scope="row">{h(label)}</th>'+''.join(f'<td>{count(t,d[g][j])}</td>'for g in cols(c))+'</tr>'
    return f'<thead><tr>{headers}</tr></thead><tbody>{rows}</tbody>'
def headline(t,w,r):
    c=r['cc']
    def metric(k,val,cap):
        title=h(w[k])
        return f'<div><span id="{k}-label">{title}</span><strong id="{k}">{count(t,val)}</strong><small id="{k}-cap">{cap}</small></div>'
    def m(n):return money(t,c,n)
    qty=r['delta']['room']
    return (metric('before',r['first'],m(r['lo']))+metric('after',r['second'],m(r['hi']))+
            metric('difference',qty,'+'+m(r['hi']-r['lo'])))
def mix(t,w,r):
    return ''.join(f'<li><i aria-hidden="true"></i><span>{h(w[g])}</span><b>+{count(t,r["delta"][g])}</b></li>'for g in kinds(r['cc']))
def style(r):
    denominator=max(1,r['delta']['all'])
    return ';'.join('--p'+str(i)+':'+format(100*r['delta'][k]/denominator,'.7f')+'%'for i,k in enumerate(kinds(r['cc'])))
def compare(t,w,r):
    k,c=r['k'],r['cc']
    g='room'
    dest=h(search(k,r['hi'],g,t))
    all_link=h(search(k,r['hi'],'all',t))
    language_code=EDITIONS[t][-1]
    at=money(t,c,r['hi'])
    nxt='' if r['next'] else ' hidden'
    return f'''
<section id="compare" class="well" aria-labelledby="budget" tabindex="-1">
 <div class="capline"><h2 id="budget">{h(w["study"])}</h2><a class="quiet" href="#limits">{h(w["notes"])}</a></div>
 {controls(t,w,r)}
 <div class="result">
  <div id="score" role="status" aria-atomic="true">
   <p class="over"><span id="where">{h(titles(t)[k])}</span> <span aria-hidden="true">/</span> <span id="type">{h(w[g])}</span></p>
   <h3>{h(w["compare"])}</h3>
   <div class="fields">{headline(t,w,r)}</div>
  </div>
  <div class="plus">
   <h3>{h(w["difference"])}<b id="added">+{count(t,r["delta"]["all"])}</b></h3>
   <div id="stack" style="{style(r)}" aria-hidden="true"><i></i><i></i><i></i></div>
   <ul id="mix">{mix(t,w,r)}</ul>
  </div>
 </div>
 <div class="jump"><div><h3>{h(w["extra"])}</h3><p id="answer">{h(answer(t,r,w))}</p></div>
 <div data-js hidden><button type="button" id="step"{nxt}>{h(w["jump"])} <span aria-hidden="true">↗</span></button></div></div>
 <p id="scope" class="quiet">{h(w['japan' if c=='JP' else 'europe'])}</p>
 <div class="actions">
   <a id="find" class="primary" href="{dest}" hreflang="{language_code}"><span>{h(w["open"])}</span> <strong id="find-value">{at}</strong> <span aria-hidden="true">↗</span></a>
   <a id="any" href="{all_link}" hreflang="{language_code}"><span>{h(w["all"])}</span> · <span id="all-n">{count(t,r['new'])}</span></a>
   <small>{h(w["searchLanguage"])} · <span lang="{language_code}">{name[language_code]}</span></small>
 </div>
 <div class="toolbar" data-js hidden><button type="button" id="share">{h(w["share"])}</button>
 <button type="button" id="print">{h(w["print"])}</button><span id="feedback" role="status"></span>
 <input id="manual" hidden readonly aria-label="{h(w['share'])}"></div>
</section>
<section id="ladder" class="section" aria-labelledby="table-title">
 <h2 id="table-title"><span id="place">{h(titles(t)[k])}</span> · {h(w["table"])}</h2>
 <p>{h(w["limit"])}</p>
 <div class="scroll" role="region" tabindex="0" aria-labelledby="table-title"><table id="counts" aria-labelledby="table-title">{details(t,w,r)}</table></div>
 <p class="foot">{h(w["detail"])}</p>
</section>'''
def directory(t,w):
    s=''
    head=''
    for cc,keys in groups(t,w):
        lo,hi=default(keys[0])
        def m(n):return money(t,cc,n)
        s+=f'<section id="{cc}" aria-labelledby="x-{cc}"><h3 id="x-{cc}">{h(w[cc])} <small>{len(keys)}</small></h3>'
        head+=f'<a href="#{cc}">{h(w[cc])}</a>'
        s+=f'<div class="scroll" role="region" tabindex="0" aria-labelledby="x-{cc}"><table aria-labelledby="x-{cc}"><thead><tr>'
        for label in [w['area'],m(lo),m(hi),'Δ '+w['total'],'Δ '+w['room']]:
            s+='<th scope="col">'+h(label)+'</th>'
        s+='</tr></thead><tbody>'
        for k in keys:
            name_=h(titles(t)[k])
            d=measure(k,lo,hi)
            s+=f'<tr id="area-{k}"><th scope="row"><span data-key="{k}">{name_}</span> <small>{h(k)}</small></th>'
            s+=''.join('<td>'+count(t,i)+'</td>'for i in (d['old'],d['new'],d['delta']['all'],d['delta']['room']))+'</tr>'
        s+='</tbody></table></div></section>'
    return f'''<section id="areas" class="section" aria-labelledby="places"><h2 id="places">{h(w["otherCities"])}</h2>
    <p data-js hidden>{h(w["directory"])}</p><nav class="areas" aria-label="{h(w['otherCities'])}">{head}</nav>{s}</section>'''
def cardtext(t):
    w=text(t)
    a=measure(*features[t])
    c=a['cc']
    m=lambda n:money(t,c,n)
    return [w['menu'],titles(t)[a['k']],m(a['lo']),m(a['hi']),w['all'],w['room'],str(a['old']),str(a['new']),str(a['first']),str(a['second']),w['difference'],w['range']]
def alt(t):
    _,area,x,y,z,room,a,b,c,d,_,label=cardtext(t)
    return f'{area} · {label} {x} → {y} · {z} {a} → {b} · {room} {c} → {d} · CatCasa · 2027-01-01'
def head(t,w):
    ident=origin(t)
    image=base+asset(t)
    title=w['title']+' | CatCasa'
    desc=w['intro']
    l=language(t)
    org=PUBLISHER
    dataset=base+'#dataset'
    commons={'publisher':org,'datePublished':day,'inLanguage':l}
    data={
       '@context':'https://schema.org','@graph':[
        {'@type':'WebPage','@id':ident+'#page','url':ident,'name':title,'description':desc,
          'image':image,'mainEntity':{'@id':ident+'#text'},**commons},
        {'@type':'Article','@id':ident+'#text','headline':w['title'],'description':desc,'articleSection':w['menu'],'image':image,
         'mainEntityOfPage':{'@id':ident+'#page'},'author':org,'about':{'@id':dataset},**commons},
        {'@type':'Dataset','@id':dataset,'url':base,'name':'Monthly asking rent ceilings by listing category in 110 search areas',
         'inLanguage':'en','identifier':'catcasa-budget-steps-20270101','description':text('en')['source']+' '+text('en')['limit']+' '+text('en')['detail'],
         'datePublished':day,'creator':org,'publisher':org,'temporalCoverage':day,
         'spatialCoverage':[{'@type':'Country','name':text('en')[k]}for k in sorted({z['cc']for z in places.values()})],
         'measurementTechnique':'Cumulative listing count at each inclusive monthly asking rent cap, in EUR or JPY.',
         'variableMeasured':['Monthly asking rent ceiling in local currency','Long-term listing count by category'],
         'distribution':[{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':base+'counts.csv','contentSize':str(len(steps()))+' bytes'}]},
        {'@type':'WebApplication','@id':ident+'#app','url':ident+'#compare','name':w['study'],'inLanguage':l,
            'applicationCategory':'FinanceApplication','operatingSystem':'Any','isAccessibleForFree':True,'publisher':org,'isPartOf':{'@id':ident+'#page'}}]}
    props=[('og:title',title),('og:description',desc),('og:url',ident),('og:type','article'),('og:site_name','CatCasa'),('og:image',image),('og:image:width','1200'),('og:image:height','630'),('og:image:alt',alt(t))]
    meta='\n'.join('<meta property="'+k+'" content="'+h(x)+'">'for k,x in props)
    links='\n'.join(f'<link rel="alternate" hreflang="{language(lang)}" href="{origin(lang)}">'for lang in tags)
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{h(title)}</title>
<meta name="description" content="{h(desc)}">
<link rel="canonical" href="{ident}">
{links}
<link rel="alternate" hreflang="x-default" href="{base}">
<link rel="alternate" type="text/csv" href="{base}counts.csv">
<link rel="alternate" type="application/atom+xml" href="{SITE}feeds/{t}.xml">
{meta}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image:alt" content="{h(alt(t))}">
<link rel="stylesheet" href="{prefix(t)}compare.css">
<script type="application/ld+json">{js(data)}</script>
</head>'''
def page(t):
    w=text(t)
    r=measure(*features[t])
    intro=h(w['intro'])
    buttons=''.join(f'<a lang="{language(l)}" hreflang="{language(l)}" href="{prefix(t)+path(l)}"'+(' aria-current="page"'if t==l else '')+f'>{h(name[l])}</a>' for l in tags)
    at=prefix(t)
    data=dict(tag=t,lang=EDITIONS[t][-1],sample=features[t],labels=w,names=titles(t),series=places,base=origin(t))
    return head(t,w)+f'''
<body>
<a class="skip" href="#compare">{h(w["study"])}</a>
<header><div class="bar"><a class="brand" href="{SITE}">CatCasa <span>{h(w["menu"])}</span></a>
<details><summary>{h(w["language"])} · {name[t]}</summary><nav aria-label="{h(w['language'])}" id="languages">{buttons}</nav></details></div></header>
<main>
<article>
 <div class="hero"><div class="over"><span>{h(w["example"])} / {h(titles(t)[r["k"]])}</span> <time datetime="{day}">01 / 01 / 2027</time></div>
 <h1>{h(w["title"])}</h1>
 <p class="intro">{intro}</p>
 <nav class="sections" aria-label="{h(w["menu"])}"><a href="#compare">{h(w["study"])}</a>
 <a href="#areas">{h(w["otherCities"])}</a><a href="#dataset">{h(w["download"])}</a></nav></div>
{compare(t,w,r)}
 <section id="report" class="section" aria-labelledby="insight">
 <h2 id="insight">{h(w["report"])}</h2>
 <div class="facts"><div><b aria-hidden="true">423 / 937</b><p>{h(w["euro"])}</p></div>
 <div><b aria-hidden="true">27 / 36</b><p>{h(w["jp"])}</p></div></div>
 <p>{h(w["group"])}</p></section>
 {directory(t,w)}
 <section class="section" id="dataset"><h2 id="limits">{h(w["notes"])}</h2>
 <p>{h(w["source"])}</p><p>{h(w["limit"])}</p><p>{h(w["detail"])}</p>
 <p>{h(w["europe"])}</p><p>{h(w["japan"])}</p>
 <div class="export"><a class="primary" download="catcasa-budget-steps-20270101.csv" href="{at}counts.csv">{h(w["download"])} ↓ CSV</a>
 <span>{h(w["csv"])}</span></div>
 <p class="links"><a href="{PROJECT}/tree/main/budget_steps" hreflang="en">GitHub · {day}</a><a href="{SITE}">{h(w["research"])}</a></p>
 </section>
</article></main>
<footer><a href="{HOST}/">CatCasa</a> <a href="#compare">{h(w["back"])} ↑</a></footer>
<script type="application/json" id="values">{js(data)}</script>
<script src="{at}compare.js" defer></script>
</body></html>
'''
def build():
    out.mkdir(parents=True,exist_ok=True)
    for f in ('compare.css','compare.js'):copyfile(HERE/f,out/f)
    (out/'counts.csv').write_bytes(steps())
    for t in tags:
        f=sound(t)
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text(page(t))
    return [origin(t)for t in tags]
if __name__=='__main__':print(len(build()))
