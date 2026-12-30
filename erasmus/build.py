"""Render publication pages, support table and an offline rent calculator."""
from html import escape
import json
from lease_bridge import anchor as rent_example
from .data import (PROFILES, PROGS, LANGS, TYPES, OBS, COPY, SITE, SOURCE, BASE,
                   CODE, EU, DATE, STAMP, OUT, ROOT, canonical, localized, outputs, summary,
                   sheets, show, link, validate)


def esc(value):
    return escape(str(value),quote=True)


def js(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')


def native(k):
    lang=LANGS[k].split('-')[0]
    return lang if lang!='nl' else 'en'


def option(key,label,pick):
    selected = ' selected' if key==pick else ''
    return f'<option value="{esc(key)}"{selected}>{esc(label)}</option>'


def percent(tenths,lang):
    s=('%g'%(tenths/10))
    if lang not in ('en','zh-Hans'):s=s.replace('.',',')
    return s+'%'


def page(k,rows):
    p=PROFILES[k]
    lang=LANGS[k]
    u=COPY[lang]
    url=canonical(k)
    prefix='../' if p['slug'] else ''
    listings=localized(rows,p)
    r=listings[p['unit'],p['area']]
    v=outputs(p,r)
    fmt=lambda q:show(q,lang)
    target=native(k)
    dep=ROOT+'rent-deposit/'+(p['slug']+'/' if p['slug'] else '')
    next_title={'en':'First month and security deposit','it':'Primo canone e deposito cauzionale',
        'fr':'Premier loyer et dépôt de garantie','de':'Erste Miete und Kaution','nl':'Eerste huur en borg',
        'es':'Primer mes y fianza','pt-PT':'Primeira renda e caução','zh-Hans':'首月租金与全额押金'}[lang]
    reader=lang.split('-')[0]
    def lang_tag(code):
        return ' · '+code.upper() if code!=reader else ''
    gui=r['guide'].split('/')[3]
    atlas=SITE+'/'+target+'/rent-atlas'
    fx=ROOT+'term-budget/'+(p['slug']+'/' if p['slug'] else '')
    calc=SITE+('' if target=='zh' else '/'+target)+'/guides/rent-comparison'
    card=BASE+'case-'+p['id']+'.png'
    alternate='\n'.join(f'<link rel="alternate" hreflang="{c}" href="{canonical(i)}">' for i,c in enumerate(LANGS))
    nav=''.join('<a href="'+canonical(i)+'" hreflang="'+a['lang']+'" lang="'+a['lang']+'"'+(' aria-current="page"' if i==k else '')+'>'+a['label']+'</a>' for i,a in enumerate(PROFILES))
    select_home=''.join(option(a['id'],a['name']+' · '+a['from'],p['id']) for a in PROFILES)
    zones={t['id']:t for t in listings.values() if t['country']!=p['from']}
    choices=sorted(zones.items(),key=lambda a:(a[1]['country'],a[1]['display'].casefold(),a[0]))
    select_area=''.join(option(key,x['choice'],r['id']) for key,x in choices)
    select_type=''.join(option(key,u[key],r['type']) for key in TYPES if (key,r['id']) in listings)
    cases=[]
    counts=[]
    sources=[]
    for i,(s,(_,num,month,term)) in enumerate(zip(PROFILES,summary(rows))):
        record=listings[s['unit'],s['area']]
        result=outputs(s,record)
        assert result['gap']>0
        name=esc(s['name'])
        display=esc(record['display'])
        href=link(s,record)
        cases.append(f"""<tr id="ex-{s['id']}"><th scope="row"><a data-example href="{esc(href)}" aria-label="{u['caseLabel']} · {name} → {display}">{name} <span>→ {display} ↗</span></a>
<small>{record['n']} {u['sample']} · {record['country']} / {record['id']}</small></th>
<td>{fmt(record['mid'])} × 5<small>{fmt(result['cost'])}</small></td>
<td>{fmt(result['rate'])} × {s['days']} / 30<small>{fmt(result['grant'])}</small></td>
<td><strong>{fmt(result['gap'])}</strong><small><a href="#rule-{s['id']}">{u['official']} ↓</a></small></td></tr>""")
        counts.append(f"""<tr><th scope="row">{name}</th><td>{num}</td>
<td><b>{month}</b><i aria-hidden="true" style="--pct:{100*month/num:.2f}%"></i></td>
<td><b>{term}</b><i aria-hidden="true" style="--pct:{100*term/num:.2f}%"></i></td></tr>""")
        second=' · <a href="'+esc(s['extra'])+'">'+u['additional']+' ↗</a>' if s['extra'] else ''
        sources.append(f"""<article id="rule-{s['id']}"><h3>{name}</h3><p>{esc(u['rules'][s['id']])}</p>
<a href="{esc(s['source'])}">{u['official']} ↗</a>{second}</article>""")
    digits="1,855" if lang in ("en","zh-Hans") else "1 855" if lang in ("fr","pt-PT") else "1.855"
    downloads={'examples.csv':u['heading'],'profiles.csv':u['inputs'],'comparisons.csv':digits+' × '+u['preset']}
    downloadable=''.join(f'<a href="{prefix}{f}" download>{esc(name)} · CSV ↓</a>' for f,name in downloads.items())
    distributions=[{'@type':'DataDownload','contentUrl':BASE+f,'encodingFormat':'text/csv','name':name} for f,name in downloads.items()]
    org={'@type':'Organization','name':'CatCasa','url':SITE+'/'}
    schema={'@context':'https://schema.org','@graph':[
      {'@type':'WebPage','@id':url+'#page','url':url,'name':u['title'],'inLanguage':lang,
       'datePublished':DATE,'description':u['intro'],'author':org,'image':card,
       'mainEntity':{'@id':url+'#calculator'},'about':{'@id':BASE+'#samples-2026-12-26'}},
      {'@type':'WebApplication','@id':url+'#calculator','url':url+'#compare','applicationCategory':'EducationalApplication',
       'operatingSystem':'Web','name':u['title'],'description':u['intro'],'inLanguage':lang,'author':org,'isAccessibleForFree':True},
      {'@type':'Dataset','@id':BASE+'#samples-2026-12-26','identifier':BASE+'profiles.csv',
       'name':'CatCasa · Erasmus+ 2026/27 · '+u['heading'],'description':u['method']+' '+u['math']+' '+u['caveat'],
       'url':url+'#data','inLanguage':'en','creator':org,'datePublished':DATE,'temporalCoverage':OBS[:10],
       'isBasedOn':[SOURCE+'.csv',EU]+[x['source'] for x in PROFILES],
       'measurementTechnique':u['math'],'isAccessibleForFree':True,'distribution':distributions}]}
    values=[{key:a[key] for key in ('id','type','n','mid','low','high','display','country','choice','listings','guide')} for a in listings.values()]
    values.sort(key=lambda a:(a['country'],a['display'].casefold(),a['id']))
    payload={'first':p['id'],'href':url,'items':values,'origins':PROFILES,'labels':u,'types':TYPES}
    second=' hidden' if not p['extra'] else ''
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(u['title'])} · CatCasa</title>
<meta name="description" content="{esc(u['intro'])}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#113d39">
<link rel="canonical" href="{url}">
{alternate}
<link rel="alternate" hreflang="x-default" href="{BASE}">
<link rel="alternate" type="text/csv" title="{esc(u['heading'])}" href="{BASE}examples.csv">
<link rel="icon" type="image/svg+xml" href="{ROOT}studio-or-room/mark.svg">
<link rel="stylesheet" href="{prefix}study.css">
<meta property="og:site_name" content="CatCasa">
<meta property="og:type" content="article">
<meta property="og:locale" content="{p['locale']}">
<meta property="og:title" content="{esc(u['h1'])}">
<meta property="og:description" content="{esc(u['intro'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{card}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(u['intro'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{card}">
<meta name="twitter:image:alt" content="{esc(u['intro'])}">
<script type="application/ld+json">{js(schema)}</script>
<script type="application/json" id="dataset">{js(payload)}</script>
<script src="{prefix}study.js?v=rent1" defer></script>
</head>
<body>
<a href="#compare" class="skip">{u['top']}</a>
<header><div class="box row"><a href="{ROOT}" class="logo"><img width="36" height="36" src="{ROOT}studio-or-room/mark.svg" alt="">CatCasa</a>
<nav aria-label="{u['langLabel']}">{nav}</nav></div></header>
<main class="box">
<article class="lead">
<div><div class="over"><span>Erasmus+ 2026/27</span> &nbsp; / &nbsp; {u['studyLabels']}</div>
<h1>{esc(u['h1'])}</h1>
<p class="intro">{esc(u['intro'])}</p>
<div class="actions"><a href="#compare" class="jump">{u['tool']} ↓</a><a href="#data">{u['readMethod']}</a></div></div>
<aside class="editor"><div class="place"><span>{esc(p['name'])}</span><b>→ {esc(r['display'])}</b></div>
<p>{esc(u['detail'])}</p>
<a href="#rule-{p['id']}">{u['official']} ↓</a> · <a href="{atlas}">{r['n']} {u['sample']} ↗</a>
<div class="renter"><b>{u['check']}</b>
<blockquote lang="{u['askLang']}">{esc(u['ask'])}</blockquote></div></aside>
</article>
<section id="compare" aria-labelledby="tool-title">
<div class="row"><div><div class="over">01 &nbsp; / &nbsp; {u['preset']}</div><h2 id="tool-title" tabindex="-1">{u['tool']}</h2></div>
<button type="button" id="reset" hidden>{u['liveReset']} ↺</button></div>
<noscript><p>{u['nojs']}</p></noscript>
<div id="warning" role="status"></div>
<div class="sheet">
<fieldset disabled id="fields" aria-label="{u['tool']}">
<label class="wide">{u['home']}<select id="from">{select_home}</select></label>
<label class="wide">{u['area']}<select id="area">{select_area}</select></label>
<label>{u['housing']}<select id="unit">{select_type}</select></label>
<label>{u['invoices']}<input type="text" id="rent" inputmode="numeric" value="5" autocapitalize="off" autocomplete="off"></label>
<label>{u['rentOverride']}<input type="text" inputmode="decimal" id="price" placeholder="{u['placeholder']}" autocomplete="off"></label>
<label>{u['grantOverride']}<input type="text" inputmode="decimal" id="award" placeholder="{u['placeholder']}" autocomplete="off"></label>
<p class="small wide">{u['note']}</p>
<p class="wide" id="error" role="alert"></p>
</fieldset>
<div class="result">
<div class="marker" id="result-name">{esc(p['name'])} → {esc(r['display'])}</div>
<div aria-live="polite" aria-atomic="true" id="answer"><span id="gap-label">{u['gap']}</span><strong id="balance">{fmt(v['gap'])}</strong></div>
<div id="actual">
<div class="stroke" aria-hidden="true"><i id="meter" style="width:{v['share']/10}%"></i></div>
<div class="split"><span>{u['portion']}</span><b id="ratio">{percent(v['share'],lang)}</b></div>
<dl>
<div><dt id="price-label">{u['monthly']}</dt><dd id="effective">{fmt(r['mid'])}</dd></div>
<div><dt>{u['total']}</dt><dd id="cost">{fmt(v['cost'])}</dd></div>
<div id="grant-line"><dt>{u['rate']}</dt><dd id="rate">{fmt(v['rate'])}</dd></div>
<div id="time-line"><dt>{u['paid']}</dt><dd id="days">{p['days']}</dd></div>
<div><dt id="grant-label">{u['eligible']}</dt><dd id="grant">{fmt(v['grant'])}</dd></div>
<div><dt>{u['averagePlus']}</dt><dd id="per">{fmt(v['per'])}</dd></div>
</dl></div>
<p id="private" hidden>{u['changed']}</p>
<section aria-labelledby="explain"><h3 id="explain">{u['ruleHdr']}</h3>
<p id="rule">{esc(u['rules'][p['id']])}</p>
<a href="{esc(p['source'])}" id="evidence">{u['official']} ↗</a>
<a id="extra" href="{esc(p['extra'] or p['source'])}"{second}>{u['additional']} ↗</a></section>
</div>
</div>
<div class="quote">
<div><b id="group">{esc(r['display'])} · {u[r['type']]} · {r['n']} {u['sample']}</b>
<p>{u['monthly']} <strong id="median">{fmt(r['mid'])}</strong> · P25–P75 <span id="spread">{fmt(r['low'])} – {fmt(r['high'])}</span></p>
<small id="sample-ref">{r['country']} / {r['id']} · 2026-12-26 UTC</small></div>
<div class="links">{rent_example(lang,r["guide"],r["type"],5,place=r["display"])}<a id="homes" href="{esc(r['listings'])}" hreflang="{p['site']}">{u['market']}{lang_tag(p['site'])} ↗</a><a id="guide" href="{esc(r['guide'])}" hreflang="{gui}">{u['guide']}{lang_tag(gui)} ↗</a><a href="{calc}">{u['fee']}{lang_tag(target)} ↗</a></div>
</div>
<div class="control" id="actions" hidden><button id="share" type="button">{u['share']} ↗</button>
<button id="print" type="button">{u['print']}</button><span role="status" id="copied"></span>
<label hidden id="fallback">{u['manual']}<input id="copy-link" type="text" readonly></label></div>
<p class="caution">{esc(u['caveat'])}</p>
</section>
<section id="examples" aria-labelledby="case-title">
<div class="over">02 &nbsp; / &nbsp; {u['rooms']}</div>
<h2 id="case-title">{u['heading']}</h2>
<p>{esc(u['tableNote'])}</p>
<div class="scroll" role="region" tabindex="0" aria-labelledby="case-title">
<table><thead><tr><th scope="col">{u['fromLabel']} → {u['routeLabel']}</th><th scope="col">{u['labelRate']}</th><th scope="col">{u['eligible']}</th><th scope="col">{u['short']}</th></tr></thead>
<tbody>{''.join(cases)}</tbody></table></div>
<p class="text-links"><a href="{prefix}examples.csv" download>8 × {u['preset']} · CSV ↓</a><a href="#universities">{u['ruleList']} ↓</a></p>
</section>
<section id="findings" aria-labelledby="count-title">
<div class="over">03 &nbsp; / &nbsp; {u['rooms']} · 2026-12-26 UTC</div>
<h2 id="count-title">{esc(u['counts'])}</h2>
<p>{esc(u['countNote'])}</p>
<div class="scroll" tabindex="0" role="region" aria-labelledby="count-title"><table class="numbers">
<thead><tr><th scope="col">{u['fromLabel']}</th><th scope="col">{u['places']}</th><th scope="col">{u['one']}</th><th scope="col">{u['five']}</th></tr></thead>
<tbody>{''.join(counts)}</tbody>
</table></div></section>
<section id="data" aria-labelledby="method-title">
<div class="over">04 &nbsp; / &nbsp; CatCasa · 2026-12-28</div>
<h2 id="method-title">{esc(u['readMethod'])}</h2>
<div class="method">
<div><p>{esc(u['math'])}</p><p>{esc(u['method'])}</p>
<div class="text-links"><a href="{atlas}">CatCasa Rent Atlas ↗</a><a href="{SOURCE}.csv">{u['rentData']} · CSV</a><a href="{SOURCE}.meta.json">JSON</a></div></div>
<div class="download">{downloadable}
<a href="{CODE}">{u['code']} · GitHub ↗</a><a href="{EU}">Erasmus+ · European Commission ↗</a></div>
</div>
<h2 id="universities">{u['ruleList']}</h2>
<div class="university">{''.join(sources)}</div>
<div class="text-links"><strong>{u['seeAlso']}</strong><a href="{fx}">{u['fx']} ↗</a><a href="{calc}">{u['fee']} ↗</a></div>
</section>
</main>
<footer><div class="box">
<p>{u['cite']} · CatCasa, <a href="{url}"><cite>{esc(u['title'])}</cite></a>, <time datetime="{DATE}">{DATE}</time>.</p>
<p>{esc(u['foot'])}</p>
<p><a href="{dep}" hreflang="{lang}">{esc(next_title)} →</a></p>
<a href="#compare">{u['top']} ↑</a></div>
</footer></body></html>
"""


def publish():
    rows=validate()
    OUT.mkdir(parents=True,exist_ok=True)
    for k,p in enumerate(PROFILES):
        d=OUT/p['slug']
        d.mkdir(parents=True,exist_ok=True)
        (d/'index.html').write_text(page(k,rows),encoding='utf8')
    for name,content in sheets(rows).items():
        (OUT/name).write_text(content,encoding='utf8')
    return [canonical(i) for i in range(len(PROFILES))]


if __name__=='__main__':
    print(*publish(),sep='\n')
