# Static guide builder. Uses Python 3.9+, CSV, and local route geometry.
import json,csv,math,sys,re
import campus_revision
from metro_search import data as recent
from metro_search.subscription import PUBLISHED
from subscriptions.atom import metadata, footer
from pathlib import Path
from html import escape as e
from urllib.parse import urljoin
base='https://jason-shen2.github.io/catcasa-rental-data/metro/'
repo='https://jason-shen2.github.io/catcasa-rental-data/'
project=Path(__file__).resolve().parent
dist=project/'docs'/'metro'
def read(name):
    with (dist/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
pages=json.loads((project/'metro_copy.json').read_text())
transit=json.loads((project/'docs'/'data'/'milan-transit.json').read_text())
names=['M1','M2','M3','M4','M5']
scopes=read('milan-filters.csv')
totals=read('common-ads.csv')
caps=read('line-pairs.csv')
tables=['line-groups.csv','line-pairs.csv','milan-filters.csv','common-ads.csv','line-sets.csv','campus-and-line.csv']
def unpack():
    data={}
    for item in caps:
        cap=item['ceiling_eur']
        a=item['line_a'];b=item['line_b']
        x,y,z,total=map(int,(item['hits_a'],item['hits_b'],item['both'],item['distinct_ids']))
        assert 0<=z<=min(x,y) and x+y-z==total
        data.setdefault(cap,{})[a+b]=[x,y,z]
    for k in data:assert len(data[k])==10
    assert len(data)==10
    data['all']={a+b:[int(totals[i][a]),int(totals[j][b]),int(totals[i][b])] for i,a in enumerate(names) for j,b in enumerate(names) if i<j}
    return data
data=unpack()
groups={key:[] for key in data}
for item in read('line-groups.csv'):
    groups[item['ceiling_eur']].append([item['lines'],int(item['distinct_ids']),int(item['city_room_ads'])])
def frontier(q,groups):
    rows=[]
    for k in range(1,6):
        entries=[v for v in groups[str(q['caseCap'])] if v[0].count('+')==k-1]
        peak=max(r[1] for r in entries)
        total=entries[0][2]
        leaders='\n/ '.join(v[0].replace('+',' + ') for v in entries if v[1]==peak)
        rows.append(f'<tr><th scope="row">{k}</th><td>{leaders}</td><td>{peak} / {total}</td><td>{total-peak}</td></tr>')
    return f'''<section class="frontier" id="groups">
<div><h2>{q['frontier']}</h2><p>{q['how']}</p><p class="scenario">{q['global']}</p></div>
<div><div class="frontierBar"><label for="other-budget">{q['spend']}</label><div class="select"><select id="other-budget" aria-label="{q['spend']}">{''.join(f'<option value="{c}"'+(' selected' if c==str(q['caseCap']) else '')+'>'+(q['none'] if c=='all' else '€'+c)+'</option>' for c in groups)}</select></div></div>
<table class="choices"><caption class="visually">{q['frontier']}</caption><thead><tr><th scope="col">{q['number']}</th><th scope="col">{q['choices']}</th><th scope="col">{q['found']}</th><th scope="col">{q['remain']}</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<label class="keep"><input type="checkbox" id="keep"> {q['force']} <strong id="fixed">{q['caseLine']}</strong></label>
</div></section>'''

def rank(line,cap,data):
    rows=[]
    for b in names:
        if line==b:continue
        x,y,z=data[str(cap)][''.join(sorted((line,b)))]
        if line>b:x,y=y,x
        rows.append(dict(f=line,s=b,x=x,y=y,i=z,t=x+y-z,a=y-z))
    return sorted(rows,key=lambda row:(-row['a'],row['s']))
def url(page):
    return base+('' if page['file']=='index.html' else page['file'])
def link(page):
    return './' if page['file']=='index.html' else page['file']
def text(tag,attrs,txt):
    return f'<{tag} {attrs}>{txt}</{tag}>'
def chart(q,data):
    ranked=rank(q['caseLine'],q['caseCap'],data)
    first=ranked[0]
    leaders=[r['s'] for r in ranked if r['a']==first['a']]
    mode='tie' if len(leaders)>1 else 'headline'
    badge=('、' if q['lang']=='zh-Hans' else ' + ').join(leaders)
    title=q[mode].format(b=badge,**first)
    description=q['math'].format(**first)
    scale=max(1,max(r['y'] for r in ranked))
    result=[]
    for r in ranked:
        total=r['t'];second=r['s'];add=r['a'];shared=r['i']
        best=' best' if second in leaders else ''
        result.append(f'''<tr class="line{best}" data-row="{second}"><th scope="row"><span class="tag {second}">{second}</span></th>
<td><div class="measure"><b>+{add}</b><div class="bar" aria-hidden="true"><i style="width:{100*add/scale:g}%"></i><em style="width:{100*shared/scale:g}%"></em></div></div></td>
<td class="shared">{shared}</td><td class="sum">{total}</td></tr>''')
    return title,description,''.join(result),leaders
def route_map(q,leaders):
    def xy(pt):
        return round(178+(pt[0]-9.19)*1710*math.cos(math.radians(45.48)),1),round(116+(45.48-pt[1])*1710,1)
    routes=[]
    for line,pieces in transit['lines'].items():
        d=' '.join('M'+'L'.join('%g %g'%xy(pt) for pt in piece) for piece in pieces)
        active=' on' if line in [q['caseLine']]+leaders else ''
        # Each bubble labels a line, not a station.
        px,py={'M1':(39,42),'M2':(128,255),'M3':(147,16),'M4':(304,147),'M5':(76,113)}[line]
        routes.append(f'<g data-route="{line}" class="{line}{active}"><path class="rail-edge" d="{d}"/><path class="rail" d="{d}"/><g transform="translate({px} {py})"><rect x="-17" y="-12.5" width="34" height="25" rx="5" fill="currentColor" stroke="white" stroke-width="2"/><text text-anchor="middle" y="5" font-size="14" font-weight="750" fill="white">{line}</text></g></g>')
    return f'<svg viewBox="0 0 360 276" role="img" aria-label="{q["heroMap"]}" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="1" fill="#bacadb"/></pattern></defs><rect width="360" height="276" fill="url(#grid)"/><g stroke-linecap="round" stroke-linejoin="round">'+''.join(routes)+'</g></svg>'
def table(q):
    groups=[]
    for kind,title in [('lines',q['lines']),('location',q['campus'])]:
        rows=[]
        for r in scopes:
            if r['filter']!=kind:continue
            lang = q['lang'].split('-')[0]
            identifier = r['area_url'].split('=', 1)[1].split('&')[0].lower()
            part = 'metro-' if kind == 'lines' else 'near-'
            href = e(f'https://catcasa.io/{lang}/milan/{part}{identifier}')
            name=e(r['name'])
            cells=''.join(f'<td>{r[k]}</td>' for k in ['term_all','long_eur','long_explicit_milan','rooms_explicit_milan'])
            med='€'+r['room_median_eur'] if r['room_median_eur'] else '—'
            rows.append(f'<tr><th scope="row"><a href="{href}">{name}</a></th>{cells}<td>{med}</td></tr>')
        groups.append(f'<tbody><tr class="group"><th scope="rowgroup" colspan="6">{title}</th></tr>'+''.join(rows)+'</tbody>')
    head=''.join(f'<th scope="col">{h}</th>' for h in q['table'])
    return f'<table id="scopes"><caption class="visually">{q["tableCap"]}</caption><thead><tr>{head}</tr></thead>'+''.join(groups)+'</table>'
def matrix(q):
    header=''.join(f'<th scope="col"><span class="tag {n}">{n}</span></th>' for n in names)
    body=[]
    for row in totals:
        a=row['line']
        cells=''.join('<td'+(' class="total"' if a==b else '')+'>'+row[b]+'</td>' for b in names)
        body.append(f'<tr><th scope="row"><span class="tag {a}">{a}</span></th>{cells}</tr>')
    return f'<table class="matrix"><caption class="visually">{q["matrixTitle"]}</caption><thead><tr><td></td>{header}</tr></thead><tbody>'+''.join(body)+'</tbody></table>'
def render(q):
    lang=q['lang']
    u=url(q)
    tag=lang.split('-')[0]
    copy=recent.COPY[tag]
    latest,joined=recent.series()
    history=dict(prices=data,groups=groups,scenario=q['global'])
    q={**q,**{k:copy[k] for k in ('tab','desc','date','lead','intro')},'method':copy['oldMethod'],'download':copy['oldDownloads'],'global':copy['tip']}
    title,maths,result,lead=chart(q,latest)
    site = 'https://catcasa.io/' + lang.split('-')[0] + '/milan'
    more=[repo+'methods.html',repo+'milan-campus-map.html','https://sites.google.com/view/catcasa-rental-phrasebook/italiano',site]
    seo=''.join(f'<link rel="alternate" hreflang="{p["lang"]}" href="{url(p)}">' for p in pages)
    loc=''.join(f'<a data-locale="{link(p)}" lang="{p["lang"]}" href="{link(p)}"'+(' aria-current="page"' if p['lang']==lang else '')+f'>{p["label"]}</a>' for p in pages)
    control=''.join(f'<button type="button" class="pick {n}" data-line="{n}" aria-pressed="{str(n==q["caseLine"]).lower()}">{n}</button>' for n in names)
    options=''.join(f'<option value="{k}"'+(' selected' if str(q['caseCap'])==k else '')+'>'+(q['none'] if k=='all' else '€'+k)+'</option>' for k in data)
    keys=['headline','headline1','tie','add1','same','math','emptyLine','piece','done','failure','less','lang']
    payload=json.dumps(dict(prices=latest,groups=joined,archive=history,active=copy,words={k:q[k] for k in keys},start=q['caseLine'],limit=q['caseCap']),ensure_ascii=False,separators=(',',':'))
    legend=''.join(f'<div><strong>{a}</strong><span>{b}</span><small>{c}</small></div>' for a,b,c in zip([207,205,195,29],q['columns'],q['legend']))
    downloads=''.join(f'<a href="{f}" download>{t} <span>CSV</span></a>' for f,t in zip(tables,q['files']))
    chart_label={'en':'Download chart','zh':'下载图表','it':'Scarica il grafico'}[tag]
    old_img='metro-'+q['file'].removesuffix('.html')+'.png'
    downloads+=f'<a href="../charts/{old_img}" download>{chart_label} · {copy["oldDate"]} <span>PNG</span></a>'
    also=''.join(f'<a href="{h}">{t}</a>' for h,t in zip(more,q['more']))
    org={'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'}
    ld=json.dumps({'@context':'https://schema.org','@type':'Article','datePublished':PUBLISHED,'dateModified':recent.WHEN,'image':recent.image(tag),'url':u,'mainEntityOfPage':u,'headline':q['intro'],'description':q['desc'],'author':org,'publisher':org,'inLanguage':lang,'isBasedOn':[base+t for t in [recent.FILE,'line-groups.csv','milan-filters.csv','common-ads.csv','line-pairs.csv']],'about':{'@type':'City','name':'Milano'},'citation':repo+'methods.html'},ensure_ascii=False)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{q['tab']}</title>
<meta name="description" content="{e(q['desc'])}">
<link rel="canonical" href="{u}">{seo}<link rel="alternate" hreflang="x-default" href="{base}">
<meta property="og:type" content="article"><meta property="og:site_name" content="CatCasa"><meta property="og:url" content="{u}">
<meta property="og:title" content="{e(q['tab'])}"><meta property="og:description" content="{e(q['desc'])}">
<meta name="theme-color" content="#102941"><link rel="icon" href="catcasa.png" type="image/png">
<link rel="stylesheet" href="metro.css?v=series30">
{recent.preview(tag)}
{metadata(tag)}
<link rel="alternate" type="application/atom+xml" href="{repo}studies.xml" title="CatCasa">
<script type="application/ld+json">{recent.dataset(copy,lang)}</script>
<script type="application/ld+json">{ld}</script>
<script id="sample" type="application/json">{payload}</script>
<script src="metro.js?v=series30" defer></script>
</head>
<body>
<a class="visually skip" href="#compare">{q['skip']}</a>
<header><div class="wrap">
<a class="brand" href="{site}"><img src="catcasa.png" width="34" height="34" alt="">CatCasa</a>
<nav aria-label="{q['navLabel']}">{loc}</nav>
<a class="topLink" href="#method">{q['feeds']}</a>
</div></header>
<main class="wrap">
<article>
<section class="hero">
<div class="lead"><div class="eyebrow">{q['brief']} <span> / </span> <time id="sample-day" datetime="2026-12-30">{q['date']}</time></div>
<h1>{q['intro']}</h1><p>{q['lead']}</p></div>
<div class="route">{route_map(q,lead)}</div>
</section>
<section class="calculator" tabindex="-1" id="compare" aria-label="{q['bars']}">
{recent.switch(copy)}
<div class="form">
<div><div class="field" id="line-label">{q['line']}</div><div class="picks" role="group" aria-labelledby="line-label">{control}</div></div>
<div class="filter"><label class="field" for="max">{q['cap']}</label><div class="select"><select id="max">{options}</select></div></div>
</div>
<div class="display">
<div class="finding" aria-live="polite" aria-atomic="true">
<h2 id="answer">{title}</h2><p id="math">{maths}</p>
<p id="delta">{q['less']}</p>
</div>
<table class="rank"><caption class="visually">{q['bars']}</caption>
<thead><tr><th scope="col">{q['lookup']}</th><th scope="col">{q['measure']}</th><th scope="col">{q['common']}</th><th scope="col">{q['united']}</th></tr></thead>
<tbody>{result}</tbody></table>
</div>
{recent.links(q)}
<div class="copyrow"><span>{q['by']} · <time id="foot-date" datetime="2026-12-30">{q['date']}</time></span><button id="copy" type="button" hidden><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.75 1.75M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.75-1.75"/></svg><span>{q['piece']}</span></button>
<input aria-label="{q['failure']}" readonly id="plain" hidden><span class="visually" role="status" id="status"></span></div>
</section>
{frontier(q,joined)}
{recent.snapshot({**copy,"none":q["none"],"langKey":tag,"chart":chart_label})}
<section class="reading">
<div><p class="kicker">{q['read']}</p><h2>{q['story']}</h2><p>{q['body']}</p><p>{q['take']}</p></div>
<div><h2>{q['countTitle']}</h2>{matrix(q)}<p class="note">{q['matrixBody']}</p></div>
</section>
<section class="breakdown">
<div><h2>{q['scope']}</h2><p>{q['scopeText']}</p><p>{q['scopeText2']}</p></div>
<div class="steps">{legend}</div>
</section>
<section class="area">
<h2>{q['tabTitle']}</h2><p>{q['tabIntro']}</p>
<div class="scroll" tabindex="0" role="region" aria-label="{q['tableCap']}">{table(q)}</div>
<p class="note">{q['roomMed']}</p>
</section>
<section class="method" id="method-archive">
<div><h2>{q['method']}</h2><p>{q['p1']}</p><p>{q['p2']}</p><p>{q['p3']}</p>
<p class="note">{q['credit']} <a href="{transit['url']}">Comune di Milano / AMAT</a> · <a href="{transit['license']}">CC BY 4.0</a>. {q['adapt']}</p></div>
<div><h2>{q['download']}</h2><div class="downloads">{downloads}</div></div></section>
</article></main>
<footer><div class="wrap"><div>{also}{footer(tag)}</div><a class="up" href="#compare">{q['backTop']}</a></div></footer>
</body></html>
'''
def publish():
    for page in pages:
        tag=page['lang'].split('-')[0]
        body=campus_revision.annotate('metro/'+page['file'],render(page))
        (dist/page['file']).write_text(recent.campus_link(tag,body),encoding='utf8')
    (dist/recent.FILE).write_bytes(recent.DATA)
    print("Wrote three editions",len(data),"rent settings, archive and current counts")
if __name__=='__main__':publish()
