"""A self-contained report. All rents, budget counts and source links also work with scripts off."""
from html import escape as h
import json
from .model import (LANG,UI,HERE,HOST,OUT,SITE,ROOT,NATIVES,EXTRACT,BY_ID,LIST,LIMITS,ASK,NAMES,DEFAULT,
                    origin,locale,integer,route,label,money,money_gap,dest,downloads,validate,host_lang)

def schema(k):
    url,t=origin(k),LANG[k]
    data={'@type':'Dataset','@id':url+'#data','name':t['title'],'url':url+'#data','inLanguage':locale(k),
          'identifier':ROOT+'campus-rooms.json','description':t['lead']+' '+t['pricing'],
          'datePublished':EXTRACT,'dateModified':EXTRACT,'temporalCoverage':EXTRACT,
          'creator':{'@type':'Organization','name':'CatCasa','url':HOST+'/'},
          'measurementTechnique':t['distance']+' '+t['weights'],
          'variableMeasured':[t['median'],t['ads'],t['pins'],t['max'],t['alt']],
          'spatialCoverage':[{'@type':'Place','name':label(p),
             'geo':{'@type':'GeoCoordinates','latitude':p['lat'],'longitude':p['lng']},
             'url':p['source']} for p in LIST],
          'distribution':[{'@type':'DataDownload','encodingFormat':mime,'contentUrl':ROOT+'campus-rooms.'+ext}
             for ext,mime in [('csv','text/csv'),('json','application/json')]]}
    entity={'@context':'https://schema.org','@graph':[
        {'@type':'WebPage','url':url,'name':t['title'],'description':t['lead'],'inLanguage':locale(k),
         'datePublished':EXTRACT,'dateModified':EXTRACT,'mainEntity':{'@id':url+'#data'},
         'isPartOf':{'@type':'WebSite','name':'CatCasa','url':SITE}},data]}
    return json.dumps(entity,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def illustration(k):
    t=LANG[k]
    # Two rows and a zero-based scale. Amounts remain text.
    def chart(idx,title):
        rings=BY_ID[idx]['rings']
        a,b=[rings[r]['median'] for r in ('inner','outer')]
        layers=''.join(f'<div class="track {r}"><span>{h(t[r])}</span><i aria-hidden="true" style="--w:{n/8:g}%"></i><b>{money(k,n)}</b></div>'
                      for r,n in [('inner',a),('outer',b)])
        return f'<div class="example"><div class="example-name"><a href="#{idx}">{title}</a> <strong><span class="sr">{h(t["gap"])}</span> {money_gap(k,b-a)}</strong></div>{layers}</div>'
    return f'''<figure class="two"><figcaption>{h(t['figure'])}</figcaption>
    <p>{h(t['key'])}</p>{chart('lyon','Lyon 2')}{chart('poggi','Bologna · Palazzo Poggi')}
    <small>Δ = {h(t['gap'])}</small></figure>'''

def controls(k):
    t=LANG[k]
    choices=''.join(f'<option value="{p["id"]}"'+(' selected'if p["id"]==DEFAULT[k]else '')+'>'+h(label(p))+'</option>' for p in sorted(LIST,key=lambda x:(x['place'],x['site'])))
    options=''.join('<label class="limit"><input type="radio" name="budget" value="'+str(n)+'"'+(' checked'if n==700 else '')+'><span>'+money(k,n)+'</span></label>'for n in LIMITS)
    return f'''<div class="form" id="controls" hidden><fieldset><legend>{h(t['cap'])}</legend>
      <div class="caps">{options}</div></fieldset>
      <div class="jump"><label for="place">{h(t['choose'])}</label>
      <div class="pick"><select id="place">{choices}</select><button id="open" type="button">{h(t['open'])}<span aria-hidden="true"> ↘</span></button></div></div>
      </div>'''

def ring_line(k,band,row):
    t=LANG[k]
    a,b=row['available'][LIMITS.index(700)]
    frac=a/row['ads']*100
    return f'''<span class="line {band}" data-band="{band}" data-ads="{row['ads']}" data-pairs="{h(json.dumps(row['available'],separators=(',',':')))}">
       <span class="band">{h(t[band])}</span>
       <span class="cost"><span class="sr">{h(t['median'])} </span>{money(k,row['median'])}</span>
       <span class="spark" aria-hidden="true"><i style="width:{frac:.2f}%"></i></span>
       <span class="quantity"><span class="sr">{h(t['count'])} </span><strong data-qty>{integer(k,a)}</strong> / {integer(k,row['ads'])}</span>
       <span class="points"><span class="sr">{h(t['hits'])} </span><strong data-pins>{integer(k,b)}</strong> / {integer(k,row['points'])}</span></span>'''

def detail_table(k,p):
    t=LANG[k]
    def header(title):return '<th scope="col">'+h(title)+'</th>'
    def amounts(field):
        return ''.join('<td>'+money(k,r[field])+'</td>' for r in p['rings'].values())
    def count(field):
        return ''.join('<td>'+integer(k,r[field])+'</td>' for r in p['rings'].values())
    def tr(s,code,attr=''):
        return '<tr'+attr+'><th scope="row">'+h(s)+'</th>'+code+'</tr>'
    heads=header(t['range'])+''.join(header(t[x])for x in p['rings'])
    rows=(tr(t['ads'],count('ads'))+tr(t['pins'],count('points'))+tr(t['max'],count('maxAtPoint'))+
          tr(t['median'],amounts('median'))+tr(t['alt'],amounts('pointMedian')))
    nums=''
    for i,n in enumerate(LIMITS):
        v=''.join('<td>'+integer(k,r['available'][i][0])+' / '+integer(k,r['available'][i][1])+'</td>'for r in p['rings'].values())
        nums+=tr('≤ '+money(k,n),v,' data-cap="'+str(n)+'"'+(' class="set"'if n==700 else ''))
    unit=f'<span class="unit">{h(t["ads"])} / {h(t["pins"])}</span>'
    data=f'<tr><th colspan="{1+len(p["rings"])}" class="unitrow">{unit}</th></tr>'
    return f'''<table><caption>{h(t['check'])} · {h(p['place'])}</caption>
        <thead><tr>{heads}</tr></thead><tbody>{rows}</tbody><tbody>{data}{nums}</tbody></table>'''

def reference(k,p):
    t=LANG[k]
    src=f'<a class="out" href="{h(p["source"])}" hreflang="{NATIVES[p["cc"]]}">{h(t["source"])}</a>'
    geo=f'{p["lat"]:.6f}, {p["lng"]:.6f}'
    support=f' · <a class="out" href="{p["coordinate"]}">Wikidata</a>' if p.get('coordinate') else ''
    coords=f'<div class="geo">{h(t["coords"])} <span dir="ltr">{geo}</span><br>{src}{support}</div>'
    return coords

def extra(k,p):
    t=LANG[k]
    if 'wide'in p['rings']:return f'<p class="test">{h(t["wider"])}</p>'
    vals=[]
    for i,m in enumerate(p['sensitivity']):
        r=(('1.8','2.2') if k in ('en','zh')else ('1,8','2,2'))[i]
        value=money(k,m) if m is not None else h(t['small'])
        vals.append(f'<span>{r} km → <b>{value}</b></span>')
    return '<p class="test">'+h(t['change'])+'<br>'+' · '.join(vals)+'</p>'

def citylinks(k,p):
    t=LANG[k]
    out=[]
    for city,minimum in p['search']:
        unbound=route(city,k,0)
        limit=700 if 0<minimum<=700 else None
        target=route(city,k,limit)
        display=money(k,limit) if limit else t['uncapped']
        out.append(f'<a data-from="{minimum}" data-source="{h(unbound)}" href="{h(target)}" hreflang="{host_lang(k)}">{h(NAMES[city])} · <span>{h(display)}</span></a>')
    note='<p>'+h(t['altBarcelona'])+'</p>'if p['place']=='Barcelona'else ''
    return f'''<div class="live"><h4>{h(t["city"])} <small>({host_lang(k).upper()})</small></h4>
      <p>{h(t["cityNote"])}</p>{note}<div class="exits">{''.join(out)}</div></div>'''

def item(k,p):
    t=LANG[k]
    name=h(p['place'])
    school=h(p['site'])
    where=h(t[p['cc'].lower()+'Title'])
    idx=p['id']
    msg=h(ASK[idx])
    v=''.join(ring_line(k,b,r)for b,r in p['rings'].items())
    return f'''<details id="{idx}" class="location">
    <summary><span class="ident"><strong>{name}</strong> · {where}<span>{school}</span></span>
     <span class="pairs">{v}</span><span class="toggle" aria-hidden="true"></span><span class="sr">{h(t['entry'])}</span></summary>
    <div class="expanded"><div class="audit">{detail_table(k,p)}{extra(k,p)}</div>
    <section class="act"><h3>{school}</h3>{reference(k,p)}{citylinks(k,p)}
    <h4>{h(t['question'])}</h4><p class="phrase" lang="{NATIVES[p['cc']]}">{msg}</p>
    <div class="actions"><button hidden class="copy" type="button">{h(t['copy'])}</button><a href="#compare">{h(t['back'])} ↑</a></div>
    <span class="notice" role="status"></span><input type="text" class="fallback" aria-label="{h(t['manual'])}" readonly hidden>
    </section></div></details>'''

def document(k):
    t=LANG[k]
    url=origin(k)
    path='' if k=='en' else '../'
    home=path+'../'
    src=home+'studio-or-room/mark.svg'
    fullTitle=h(t['title'])+' | CatCasa'
    alt=''.join(f'<link rel="alternate" hreflang="{locale(v)}" href="{origin(v)}">\n'for v in UI)
    choices=''.join(f'<a href="{origin(v)}" lang="{locale(v)}" hreflang="{locale(v)}"'+(' aria-current="page"'if k==v else '')+'>'+h(txt)+'</a>'for v,txt in UI.items())
    ul=''.join(item(k,p)for p in LIST)
    details=''.join(f'<section><h3>{h(t[head])}</h3><p>{h(t[para])}</p></section>'
        for head,para in [('sourceTitle','sample'),('distanceTitle','distance'),('weightTitle','weights'),('limitTitle','limits')])
    msg=h(json.dumps({x:t[x] for x in ['copied','manual','uncapped','under']},ensure_ascii=False))
    quote=HOST+('/'+k if k!='zh'else '')+'/guides/rent-comparison'
    fits=home+'rent-fit/'+('zh/'if k=='zh'else '')
    postcard=ROOT+f'rents-{k}.png'
    visible='''<span aria-hidden="true">↗</span>'''
    return f'''<!doctype html>
<html lang="{locale(k)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{fullTitle}</title>
<meta name="description" content="{h(t['lead'])}">
<link rel="canonical" href="{url}">
{alt}<link rel="alternate" hreflang="x-default" href="{ROOT}">
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa">
<link rel="icon" href="{src}" type="image/svg+xml">
<meta property="og:title" content="{h(t["h1"])}">
<meta property="og:type" content="article">
<meta property="og:description" content="{h(t['lead'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{postcard}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{h(t['case'])}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#faf9f5">
<link rel="stylesheet" href="{path}rooms.css">
<script type="application/ld+json">{schema(k)}</script>
<script src="{path}rooms.js" defer></script>
</head>
<body data-lang="{k}" data-ui="{msg}">
<a class="skip" href="#compare">{h(t["skip"])}</a>
<header class="container">
 <a class="brand" href="{home}" aria-label="CatCasa · {h(t['research'])}"><img alt="" src="{src}" width="32" height="32">CatCasa <span>{h(t['research'])}</span></a>
 <nav aria-label="{h(t['language'])}">{choices}</nav>
</header>
<main class="container">
 <section class="intro"><div><p class="eyebrow">{h(t['kicker'])} <time datetime="{EXTRACT}">{h(t['date'])}</time></p>
 <h1>{h(t['h1'])}</h1>
 <p class="lead">{h(t["lead"])}</p>
 <p class="byline">CatCasa · Spacest.com · <a href="#data">{h(t['method'])} ↓</a></p>
 </div>{illustration(k)}</section>
 <section id="compare" aria-labelledby="budget"><h2 id="budget">{h(t['budget'])}</h2>
 <p class="scope">{h(t['pricing'])} {h(t['how'])}</p>
 {controls(k)}<noscript><p>{h(t['nop'])}</p></noscript>
 <div class="all"><h3>{h(t['compare'])}</h3><p class="status" role="status" aria-live="polite" aria-atomic="true">{h(t["under"])} <b data-budget>{money(k,700)}</b></p></div>
 <div class="columns" aria-hidden="true"><span>{h(t['choose'])}</span><div><span>{h(t['range'])}</span><span>{h(t['median'])}</span><span></span><span>{h(t['ads'])} ≤ <b data-budget>{money(k,700)}</b></span><span>{h(t['pins'])} ≤ <b data-budget>{money(k,700)}</b></span></div><span></span></div>
 <div class="locations">{ul}</div>
 </section>
 <section id="data"><h2>{h(t['about'])}</h2>
 <div class="methods">{details}</div>
 <p class="weight-example"><a href="#science">FCUP · Porto</a> · {h(t['sensitivity'])}</p>
 <div class="get"><div><h3>{h(t["download"])}</h3><a href="{path}campus-rooms.csv" download>CSV ↓</a> <a href="{path}campus-rooms.json" download>JSON ↓</a><button id="print" type="button" hidden>{h(t['print'])}</button></div>
 <div><h3>{h(t['cite'])}</h3><p>CatCasa ({h(t['date'])}). <cite>{h(t['title'])}</cite>. <a href="{url}">{url}</a></p></div></div>
 </section>
</main>
<footer class="container"><a href="{fits}" hreflang="{'zh-Hans'if k=='zh'else'en'}">{h(t['fit'])}</a><a href="{quote}" hreflang="{locale(k)}">{h(t['budgetTool'])} {visible}</a><a href="{home}">CatCasa · {h(t['research'])}</a></footer>
</body></html>
'''

def build():
    validate()
    OUT.mkdir(parents=True,exist_ok=True)
    for file in ('rooms.js','rooms.css'):
        (OUT/file).write_bytes((HERE/file).read_bytes())
    for file,data in downloads().items():
        (OUT/file).write_text(data,encoding='utf8')
    for k in UI:
        dest(k).mkdir(exist_ok=True)
        body=document(k)
        assert body.count('<summary>')==19 and body.count('<h1>')==1 and body.count('<table>')==19
        assert 'undefined' not in body and 'NaN' not in body
        (dest(k)/'index.html').write_text(body,encoding='utf8')
if __name__=='__main__':build()
