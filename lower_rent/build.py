"""Render the nine public editions from a single aggregate snapshot."""
import shutil
from .model import *
from .counts import hashes
from .reader import area_row,local_card,reader

def arithmetic(l,t):
    tags=t['labels']
    def box(label,unit,kind,value):
        ident=kind+'-'+unit.lower()
        return f'<label for="{ident}">{h(label)} {unit} · EUR<input id="{ident}" type="text" inputmode="decimal" maxlength="12" value="{value}" required></label>'
    def eur(x):
        v=count(l,x)
        if l in ('it','es','pt') and x<10000:return str(x)+' €'
        if l in ('fr','de','pt','es','it'):return v+' €'
        if l=='nl':return '€ '+v
        return '€'+v
    def result(k,a,b):
        remark=t['bank'].format(d=eur(b-a))
        cap=t['first'] if k=='first'else t['until']
        return (f'<div class="sum"><h3>{h(cap)}</h3><dl>'
                f'<div><dt>A</dt><dd id="{k}-a">{eur(a)}</dd></div>'
                f'<div><dt>B</dt><dd id="{k}-b">{eur(b)}</dd></div></dl>'
                f'<p id="{k}-difference">{h(remark)}</p></div>')
    return f'''<section id="compare" class="calculator" aria-labelledby="compare-head">
    <span class="eyebrow">{h(t['offer'])}</span><h2 id="compare-head">{h(t['navigation'][1])}</h2>
    <p>{h(t['hint'])}</p>
    <form id="quotes" autocomplete="off" novalidate>
      <fieldset disabled><legend>{h(t['rates'])}</legend>
        <div class="pair">
           <div>{box(tags[1],'A','rent',820)}{box(tags[2],'A','deposit',650)}</div>
           <div>{box(tags[1],'B','rent',770)}{box(tags[2],'B','deposit',1100)}</div>
        </div>
        <div class="duration">
          <label for="months">{h(t['months'])} (1–120)<input id="months" inputmode="numeric" type="text" maxlength="3" value="5" required></label>
          <div class="tools" hidden><button>{h(tags[8])}</button><button type="reset">{h(tags[7])}</button></div>
        </div>
      </fieldset>
      <p id="invalid" role="alert" hidden>{h(t['invalid'])}</p>
      <div id="answers" role="status" aria-live="polite" aria-atomic="true" data-bank="{h(t['bank'])}" data-lower="{h(t['lower'])}" data-even="{h(t['even'])}" data-parity="{h(t['parity'])}">
        <div class="pair">{result('first',1470,1870)}{result('whole',4750,4950)}</div>
        <p id="turn">{h(t['parity'].format(n=9))}</p>
      </div>
    </form>
    <p class="fine">{h(t['manual'])}</p>
    <a href="{comparison(l)}" hreflang="{language(code(l))}">{h(t['downloads'][7])} <span aria-hidden="true">↗</span></a>
    </section>'''

def table(title,labels,rows,css):
    fields=''.join('<th scope="col">'+h(z)+'</th>' for z in labels)
    return (f'<div class="table-pad {css}" role="region" aria-label="{h(title)}" tabindex="0">'
            f'<table><caption>{h(title)}</caption><thead><tr>{fields}</tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>')

def bucket(l,t,row,cols):
    return ''.join('<td>'+h(count(l,row[k]))+'</td>'if k!='share'else
                  '<td><b>'+ratio(l,row["higher"],row["paired"])+'</b></td>'for k in cols)

def nation(l,t):
    col=t['columns']
    nrows=[]
    for r,n in zip(countries,t['countries']):
        co=r['country']
        vals=bucket(l,t,r,('paired','higher','share','starts','some'))
        nrows.append(f'<tr><th scope="row"><a href="#zones-{co}">{h(n)}</a></th>{vals}</tr>')
    return table(t['countriesHead'],[col[i] for i in (7,2,3,4,5,6)],nrows,'nations')

def gaps(l,t):
    col=t['columns']
    rows=[]
    for r,n in zip(bands,t['ranges']):
        vals=bucket(l,t,r,('paired','higher','share','extra500'))
        rows.append(f'<tr><th scope="row">{h(n)}</th>{vals}</tr>')
    return table(t['bandHead'],[col[i]for i in(8,2,3,4,9)],rows,'savings')

def geography(l,t):
    col=t['columns']; versions=t['types']
    markup=[];selection=[]
    types=dict(zip(['room','studio','apartment'],versions))
    for co,label in zip(order,t['countries']):
        opts=[];lines=[]
        subset=sorted((v for v in areas if v['country']==co),key=lambda r:(r['area_label'],r['type']))
        for r in subset:
            key=anchor(r)
            kind=types[r['type']]
            value=h(kind)
            place=h(r['area_label'])
            vals=bucket(l,t,r,('paired','higher','share'))
            opts.append(f'<option value="{key}">{place} · {value}</option>')
            lines.append(area_row(l,t,r,price(l,r['area_id']),kind,label,vals))
            if key==anchor(feature(l)):lines.append(local_card(l,t,kind,label))
        selection.append(f'<optgroup label="{h(label)}">'+''.join(opts)+'</optgroup>')
        markup.append(f'<section id="zones-{co}">'+table(label,col[:5],lines,'areas')+
                      f'<a class="return" href="#areas">↑ {h(t["choose"])}</a></section>')
    return f'''<section aria-labelledby="areas"><h2 id="areas">{h(t['localHead'])}</h2>
      <p>{h(t['areaNote'])}</p><p>{h(reader[l]['guide'])}</p>
      <p id="area-help" data-enhanced="{h(reader[l]['how'])}">{h(reader[l]['literal'])}</p>
      <div class="selector" hidden><label for="select-area">{h(t['choose'])}</label><select id="select-area">{''.join(selection)}</select>
      <button id="go" type="button">{h(t['choose'])}</button></div>
      {''.join(markup)}</section>'''

def dataset(l,t):
    return {'@context':'https://schema.org','@type':'Dataset','@id':uid+'#data','name':t['title'],
      'url':origin(l),'description':t['intro']+' '+t['filters'],'inLanguage':language(l),'identifier':key,
      'creator':{'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'},
      'datePublished':day,'temporalCoverage':day,'measurementTechnique':t['scope'],
      'spatialCoverage':[{'@type':'Country','name':s,'identifier':c}for s,c in zip(t['countries'],order)],
      'isAccessibleForFree':True,'distribution':[
         {'@type':'DataDownload','encodingFormat':'text/csv','name':label,'contentUrl':uid+n+'.csv'}
        for n,label in zip(hashes,t['downloads'][:3])]}

def page(l):
    t=text(l);url=origin(l); pre='../' if l!='en' else './'
    head=h(t['title']); lead=h(t['intro'])
    nav=list(map(h,t['navigation']))
    subs=''.join(f'<link rel="alternate" hreflang="{language(k)}" href="{origin(k)}">\n'for k in words)
    choices=''.join(f'<a href="{origin(k)}" lang="{language(k)}" hreflang="{language(k)}"'+
        (' aria-current="page"'if l==k else '')+f'>{h(s)}</a>'for k,s in name.items())
    pct=ratio(l,totals['higher'],totals['paired'])
    one=ratio(l,totals['some'],totals['starts'])
    every=ratio(l,totals['multipleAll'],totals['multiple'])
    area=anchor(feature(l))
    source=repo.replace('/tree/','/blob/')
    ds=t['downloads']
    rows=''.join(f'<li><a download href="{pre}{k}.csv">{h(w)}</a><span>CSV · {hashes[k][0]}</span></li>'for k,w in zip(hashes,ds[:3]))
    graph=json.dumps(dataset(l,t),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    return f'''<!doctype html>
<html lang="{language(l)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{head} | CatCasa</title>
<meta name="description" content="{lead}">
<link rel="canonical" href="{url}">
{subs}<link rel="alternate" hreflang="x-default" href="{uid}">
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml">
<meta property="og:site_name" content="CatCasa">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{head}">
<meta property="og:description" content="{lead}">
<meta name="author" content="CatCasa">
<meta name="theme-color" content="#f9f6ee">
<link rel="stylesheet" href="{pre}rent.css">
<script type="application/ld+json">{graph}</script>
<script defer src="{pre}counter.js"></script>
</head>
<body>
<header><div class="head"><a class="mark" href="{SITE}">CatCasa</a><span>{nav[0]}</span>
<time datetime="{day}">{h(t['stamp'])}</time></div>
<nav class="languages" aria-label="{nav[5]}">{choices}</nav></header>
<main>
<article>
<section class="lead">
<div class="story"><div class="eyebrow">{h(t['units'])}</div>
<h1>{head}</h1>
<p>{lead}</p>
</div>
<div class="graph"><strong>{pct}</strong>
<div class="split" aria-hidden="true"><div></div></div>
<b>{h(t['bar'])}</b>
<p>{h(t['abbr'])}</p></div>
</section>
<nav class="contents" aria-label="{nav[0]}">
<a href="#compare">{nav[1]}</a><a href="#areas">{nav[2]}</a><a href="#method">{nav[3]}</a><a href="#data">{nav[4]}</a></nav>
<div class="column">
<p class="deck">{h(t['standfirst'])}</p>
<p>{h(t['legend'])}</p>
<h2>{h(t['story'])}</h2><p>{h(t['local'])} <a href="#{area}">{h(feature(l)['area_label'])} ↓</a></p>
<blockquote>{h(t['quote'])}</blockquote>
</div>
{arithmetic(l,t)}
<div class="column"><h2>{h(t['where'])}</h2><p>{h(t['scope'])}</p></div>
{nation(l,t)}
{gaps(l,t)}
<div class="column"><h2>{h(t['readings'])}</h2>
<div class="finding"><b>{one}</b><p>{h(t['once'])}</p></div>
<div class="finding"><b>{every}</b><p>{h(t['all'])}</p></div>
<h2>{h(t['select'])}</h2><p>{h(t['control'])}</p>
<section id="method"><h2>{h(t['data'])}</h2><p>{h(t['origin'])}</p>
<p>{h(t['filters'])}</p><p>{h(t['limit'])}</p>
<a href="{repo}" hreflang="en">{h(ds[3])} · EN</a></section></div>
<section id="data" class="downloads">
<h2>{h(t['filename'])}</h2><p>{h(t['published'])}</p>
<ul>{rows}</ul>
<p><a href="{source}counts.py">{h(ds[4])} · Python</a></p>
<p>{h(ds[5])} · <a href="{pre}citation.bib" download>BibTeX</a> · <a href="{pre}citation.json" download>CSL JSON</a></p></section>
{geography(l,t)}
</article>
</main>
<footer><div><h2>{h(t['by'])}</h2>
<p><a href="https://catcasa.io/">{h(t['attribution'])}</a> · {h(t['stamp'])}</p></div>
<a href="{canonical(l)}">{h(ds[6])} →</a></footer>
</body></html>
'''

def build():
    assert values()
    out.mkdir(exist_ok=True,parents=True)
    for f in ['counter.js','rent.css']+[s+'.csv'for s in hashes]:
        shutil.copyfile(root/f,out/f)
    for l in words:
        file=sound(l)
        file.parent.mkdir(exist_ok=True,parents=True)
        file.write_text(page(l),encoding='utf8')
    cite={'id':key,'type':'dataset','title':words['en']['title'],'URL':uid,'publisher':'CatCasa',
      'issued':{'date-parts':[[2026,12,31]]},'author':[{'literal':'CatCasa'}]}
    (out/'citation.json').write_text(json.dumps([cite],indent=2)+'\n')
    bib='@misc{'+key+',\n  author = {{CatCasa}},\n  title = {'+cite['title']+'},\n  year = {2026},\n  howpublished = {CatCasa rental research},\n  url = {'+uid+'}\n}\n'
    (out/'citation.bib').write_text(bib)
    return len(name)
if __name__=='__main__':print(build())
