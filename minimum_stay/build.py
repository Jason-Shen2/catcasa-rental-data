"""Render two usable examples plus a complete HTML table in every language."""
from html import escape as e
import json, shutil
from decimal import Decimal,ROUND_HALF_UP
from library.build import icon
from subscriptions.atom import footer as feed_link,metadata as feed_metadata
from .model import (BASE, HERE, SITE, HOST, SAMPLE, OUT, FILE, HASH, URL, CSV, MARKETS, EDITIONS,
                    LIMITS, ASK, TAG, canonical, start, message, load, cap_label, areas, direct,
                    LOCAL, target_lang, examples, url_lang, path, language, library_text, figures, format_num)

def inline(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def metadata(tag,t,loc):
    company={'@type':'Organization','name':'CatCasa','url':HOST+'/'}
    site=canonical(tag)
    source={
        '@type':'Dataset','@id':BASE+'#data','url':BASE+'#data','name':t['title'],
        'identifier':'catcasa-minimum-stay-2026-12-30','version':'2026-12-30',
        'creator':company,'description':t['scope']+' '+t['caveat'],'datePublished':SAMPLE[:10],
        'inLanguage':[language(k)for k in EDITIONS],'temporalCoverage':SAMPLE[:10],
        'measurementTechnique':t['scope'],'variableMeasured':['monthly_cap_eur','ads']+
            ['minimum_le_'+str(n)+'m'for n in range(1,13)]+['minimum_missing'],
        'spatialCoverage':[{'@type':'Country','identifier':cc,'name':loc['countries'][cc]}for cc in MARKETS],
        'isBasedOn':[HOST+'/cities','https://spacest.com/'],
        'distribution':{'@type':'DataDownload','contentUrl':URL,'encodingFormat':'text/csv',
                         'contentSize':str(len(CSV))+' bytes','sha256':HASH}}
    app={'@type':'WebApplication','@id':site+'#calculator','name':t['compare'],'inLanguage':language(tag),
          'url':site,'operatingSystem':'Web','applicationCategory':'UtilitiesApplication',
          'isAccessibleForFree':True,'creator':company,'description':t['desc'],
          'featureList':[t['curve'],t['extra'],t['next']]}
    page={'@type':'WebPage','@id':site+'#page','name':t['title'],'url':site,'inLanguage':language(tag),
          'author':company,'mainEntity':{'@id':app['@id']},'description':t['desc'],
          'about':{'@id':source['@id']},'datePublished':SAMPLE[:10],
          'primaryImageOfPage':{'@type':'ImageObject','url':site+'minimum.png','width':1200,'height':630}}
    return {'@context':'https://schema.org','@graph':[page,app,source]}

def sorted_rows(data):
    return sorted(data,key=lambda k:(data[k]['c'],data[k]['n'].casefold(),data[k]['typ']))

def select(id,title,choices,selected):
    html=[]
    previous=''
    for group,value,label in choices:
        if group!=previous:
            if previous:html.append('</optgroup>')
            if group:html.append(f'<optgroup label="{e(group)}">')
            previous=group
        mark=' selected'if value==selected else ''
        html.append(f'<option value="{e(str(value))}"{mark}>{e(str(label))}</option>')
    if previous:html.append('</optgroup>')
    return f'<label for="{id}"><span>{e(title)}</span><select id="{id}">'+''.join(html)+'</select></label>'

def chart_bars(seq,reference,m):
    chunks=[]
    for k,val in enumerate(seq,1):
        pct=(Decimal(val*100)/max(reference,1)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)
        active=' class="current"' if k==m else ''
        chunks.append(f'<li{active}><span><i style="height:{pct}%"></i></span><b>{k}</b></li>')
    return '<ol class="bars" aria-hidden="true">'+''.join(chunks)+'</ol>'

def steps(t,cap,m,f):
    which=LIMITS.index(cap)
    values=[('extra',m+1 if m<12 else '','extra_month'),('next',LIMITS[which+1]if which+1<len(LIMITS)else '','next_limit')]
    pieces=[]
    for key,value,field in values:
        count=f[field]
        off=' hidden'if count is None else ''
        label=t['caps'].get(str(value),'')if key=='next'else str(value)
        add='+'+format_num(t['tag'],count) if count is not None else ''
        pieces.append(f'<div class="alt {key}"{off}><dt>{e(t[key])} <strong>{e(label)}</strong></dt><dd>{add}</dd></div>')
    visible='' if any(f[x[2]]is not None for x in values)else ' hidden'
    return f'<section class="options"{visible}><h4>{e(t["gained"])}</h4><dl>'+''.join(pieces)+'</dl></section>'

def panel(t,loc,groups,key,cap,m,id,scale):
    tag=t['tag']
    r=groups[key]
    language_name=EDITIONS[url_lang(tag)][1]
    f=figures(r['v'],cap,m)
    def val(n):return format_num(tag,n)
    count=[('total','sample'),('within','within'),('longer','longer')]
    items=''.join(f'<div><dt>{e(t[k])}</dt><dd data-field="{field}">{val(f[field])}</dd></div>' for k,field in count)
    steps_full=''.join(f'<div><dt>{i}</dt><dd>{val(v)}</dd></div>'for i,v in enumerate(f['full'],1))
    active=TAG[r['c']]
    focus=EDITIONS[active][1]
    jump=e(direct(tag,r['city'],r['typ'],cap))
    route=e(examples(tag,r['city'],r['typ'],cap,m))
    visible_lang=target_lang(tag,r['city'])
    hit=next((cap_label(tag,x) for i,x in enumerate(LIMITS)if r['v'][i][m]),t['noHit'])
    month=next((str(i)for i,v in enumerate(f['full'],1)if v),t['noHit'])
    visible=''if not f['passed']else ' hidden'
    return f'''<article class="result" id="{id}" aria-labelledby="{id}-heading">
<div class="badge"><span class="letter">{id[-1].upper()}</span><span class="place">{e(loc['countries'][r['c']])}</span><span class="type">{e(r['unit'])}</span></div>
<h3 id="{id}-heading">{e(r['n'])}</h3>
<dl class="numbers">{items}</dl>
<div class="main-count"><strong data-field="passed">{val(f['passed'])}</strong><span>{e(t['passed'])}</span></div>
{chart_bars(f['full'],scale,m)}
<details class="exact"><summary>{e(t['curve'])}</summary><p>{e(t['units'])} / {e(t['passed'])}</p><dl>{steps_full}</dl></details>
<aside class="empty"{visible}><strong>{e(t['zero'])}</strong>
<p>{e(t['firstCap'])} <b class="first-cap">{e(hit)}</b></p>
<p>{e(t['firstMonth'])} <b class="first-month">{e(month)}</b></p></aside>
{steps(t,cap,m,f)}
<div class="actions"><a class="examples-link" hreflang="{language(visible_lang)}" href="{route}"><bdi>{e(t['examplesLink'])} · <span>{e(EDITIONS[visible_lang][1])}</span></bdi> {icon('exit')}</a>
<a class="map" hreflang="{language(url_lang(tag))}" href="{jump}">{e(t['view'])} · {language_name} {icon('exit')}</a>
<details class="ask"><summary>{e(t['ask'])} · <span>{focus}</span></summary>
<blockquote lang="{language(active)}">{e(ASK[active])}</blockquote>
<button type="button" class="copy-ask" hidden>{icon('copy')} {e(t['copyask'])}</button></details></div>
</article>'''

def full_table(t,loc,groups):
    tag=t['tag']
    rows=[]
    cols=(0,3,5,6,9,12)
    for k in sorted_rows(groups):
        r=groups[k]
        label=e(loc['countries'][r['c']]+' · '+r['city'])
        cells=''.join(f'<td>{format_num(tag,r["v"][-1][i])}</td>'for i in cols)
        rows.append(f'<tr><th scope="row"><span>{e(r["n"])}</span><small>{label}</small></th><td>{e(r["unit"])}</td>'+cells+
                    f'<td class="use" hidden><button type="button" data-key="{k}" aria-label="{e(t["pick"]+" · "+r["n"]+" · "+r["unit"])}">{icon("jump")}{e(t["pick"])}</button></td></tr>')
    heads=[loc['area'],loc['unit'],t['total']]+[str(v)for v in cols[1:]]
    titles=''.join(f'<th scope="col">{e(s)}</th>'for s in heads)
    return f'''<div class="scroll" tabindex="0" role="region" aria-label="{e(t['table'])}"><table>
<caption>{e(t["curve"])} · {e(t['units'])}</caption><thead><tr>{titles}<th class="use" hidden scope="col">{e(t['compare'])}</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>'''

def page(tag):
    t=message(tag)
    loc=library_text(tag)
    assert t.keys()==message('en').keys()and all(v.strip() for v in t.values())
    t['tag']=tag
    lang=language(tag)
    site=canonical(tag)
    t['caps']={str(i):cap_label(tag,i) for i in LIMITS}
    groups=areas(tag)
    first,second,m,cap=start(tag)
    scale=max(1,*(groups[k]['v'][LIMITS.index(cap)][0] for k in (first,second)))
    options=[(loc['countries'][groups[k]['c']],k,groups[k]['n']+' · '+groups[k]['unit'])for k in sorted_rows(groups)]
    controls=(select('first',t['first'],options,first)+select('second',t['second'],options,second)+
              select('limit',t['cap'],[('',x,t['caps'][str(x)])for x in LIMITS],cap)+
              select('months',t['months'],[('',k,k)for k in range(1,13)],m))
    def tr(k):return e(t[k])
    def old(k):return e(loc[k])
    ops={k:loc[k]for k in ('copied','manual','countries')}
    data=dict(rows=groups,limits=list(map(str,LIMITS)),initial=list(map(str,start(tag))),caps=t['caps'],questions=ASK,
              ask=[(c,TAG[c],language(TAG[c]),EDITIONS[TAG[c]][1])for c in MARKETS],
              edition=tag,local=sorted(LOCAL.get(tag,())),outputs={k:[language(k),v[1]]for k,v in EDITIONS.items()},
              mapLang=url_lang(tag),locale=lang,noHit=t["noHit"],**ops)
    data['caption']={k:t[k]for k in ['within','passed','cap','months']}
    ssr_label=t['cap']+' · '+t['caps'][str(cap)]+'   /   '+t['months']+' · '+str(m)
    editions=[]
    alternates=[]
    for k in EDITIONS:
        target=canonical(k)
        l=language(k)
        current=' aria-current="page"'if k==tag else ''
        editions.append(f'<a href="{target}" lang="{l}" hreflang="{l}"{current}>{EDITIONS[k][1]}</a>')
        alternates.append(f'<link rel="alternate" hreflang="{l}" href="{target}">')
    assets='./' if tag=='en' else '../'
    label=e(t['desc']+' · 2026-12-30')
    library=SITE+'rent-library/'+path(tag)
    libtitle=e(loc['headline'])
    exam=SITE+'exam-rent/'+path(tag)
    extra=json.loads((HERE.parent/'exam_dates/locales'/(tag+'.json')).read_bytes())
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f8f7f1">
<title>{tr('title')}</title>
<meta name="description" content="{tr('desc')}">
<link rel="canonical" href="{site}">
{''.join(alternates)}
<link rel="alternate" hreflang="x-default" href="{BASE}">
{feed_metadata(tag)}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:site_name" content="CatCasa">
<meta property="og:type" content="article">
<meta property="og:title" content="{tr('title')}">
<meta property="og:description" content="{tr('desc')}">
<meta property="og:url" content="{site}">
<meta property="og:image" content="{site}minimum.png">
<meta property="og:image:alt" content="{label}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{tr('title')}"><meta name="twitter:description" content="{tr('desc')}">
<meta name="twitter:image" content="{site}minimum.png"><meta name="twitter:image:alt" content="{label}">
<link href="{assets}minimum.css?v=period-2" rel="stylesheet">
<script type="application/ld+json">{inline(metadata(tag,t,loc))}</script>
<script src="{assets}minimum.js?v=period-2" defer></script>
</head>
<body>
<header>
<a class="brand" href="{SITE}">{icon('mark')} CatCasa</a>
<nav><a href="#data">{tr('reference')}</a>
<details id="languages"><summary>{EDITIONS[tag][1]}</summary><div>{''.join(editions)}</div></details></nav>
</header>
<main>
<section class="lead">
<div><p class="eyebrow"><time datetime="{SAMPLE}">2026-12-30</time> · CatCasa · Spacest</p>
<h1>{tr("heading")}</h1></div>
<div><p>{tr('desc')}</p><a href="#table">{tr('table')} ↓</a></div>
</section>
<section class="tool" id="compare" aria-labelledby="compare-label" tabindex="-1">
<div class="topline"><h2 id="compare-label">{tr('compare')}</h2>
<button type="button" id="share" hidden>{icon('link')} {old('share')}</button></div>
<noscript><p>{tr("noscript")}</p></noscript>
<div id="controls" hidden>{controls}</div>
<p id="selection">{e(ssr_label)}</p>
<p class="notice">{tr('adnote')}</p>
<p class="sr" id="live" aria-live="polite" aria-atomic="true"></p>
<div class="panels">
{panel(t,loc,groups,first,cap,m,"set-a",scale)}
{panel(t,loc,groups,second,cap,m,"set-b",scale)}
</div>
<div class="notes"><p>{tr('readme')}</p><p>{tr("maphelp")}</p></div>
</section>
<section class="example">
<div><h2>{tr("example")}</h2>
<p>{tr('insight')}</p></div>
<div><a href="{exam}">{e(extra["heading"])} ↗</a><a href="{library}">{libtitle} ↗</a></div>
</section>
<section id="data">
<div class="story"><div><h2>{tr('evidence')}</h2>
<p>{tr('scope')}</p><p>{tr('caveat')}</p></div>
<aside>
<a class="download" download="{FILE}" href="{URL}">{icon("down")} CSV · {old("rows")} {format_num(tag,1666)}</a>
<p>{old('policy')}</p>
<p><a href="{HOST}/cities" hreflang="en">CatCasa</a> · <a href="https://spacest.com/">Spacest</a> · <a href="https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/minimum_stay">GitHub</a></p>
<details><summary>SHA-256</summary><code>{HASH}</code></details></aside></div>
</section>
<section id="table">
<h2>{tr("table")}</h2><p>{tr('aliases')}</p>{full_table(t,loc,groups)}
</section>
</main>
<footer><a href="{SITE}#studies/all/{tag}">CatCasa · {old('research')}</a>{feed_link(tag)}<a href="#compare">{tr('compare')} ↑</a></footer>
<div id="status" role="status" hidden></div>
<div id="manual" hidden><label for="paste">{old('manual')}</label><textarea id="paste" rows="4" readonly></textarea><button id="close" type="button" aria-label="{old('clear')}">×</button></div>
<script type="application/json" id="state">{inline(data)}</script>
</body>
</html>
'''

def publish():
    load()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/FILE).write_bytes(CSV)
    for name in ['minimum.js','minimum.css']:
        shutil.copyfile(HERE/name,OUT/name)
    pages=[]
    for tag in EDITIONS:
        f=OUT/path(tag)/'index.html'
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text(page(tag),encoding='utf8')
        pages.append(f)
    return pages
