"""Render the English, Italian and Chinese walking study from public tables."""
from pathlib import Path
from html import escape as esc
import json, math
from verify_walk import verify,read
from station_thresholds import build as thresholds, generate as threshold_csv
project=Path(__file__).resolve().parent
dist=project/'docs'/'polimi-walk'
BASE='https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/'
ROOT='https://jason-shen2.github.io/catcasa-rental-data/'
CIVIC='https://dati.comune.milano.it/dataset/ds634-numeri-civici-coordinate'
CAMPUS='https://www.polimi.it/campus-e-servizi/spazi-e-aule-studio/spazi/portinerie'
DESIGN='https://www.dipartimentodesign.polimi.it/it/contatti'
OSM='https://www.openstreetmap.org/copyright'
REPO='https://github.com/Jason-Shen2/catcasa-rental-data/'
DATE='2026-12-18'
LANGS=json.loads((project/'walk_copy.json').read_text(encoding='utf-8'))
FILES=['gate-counts.csv','gate-pairs.csv','station-metrics.csv','addresses.csv','station-walks.geojson','station-thresholds.csv']
SCENES={'bovisa':(9.16458,45.50353,2720,1570),'leonardo':(9.23088,45.48145,1730,1140)}
STATIONS={'bovisa':'Milano Bovisa Politecnico','villapizzone':'Milano Villapizzone','dergano':'Dergano · M3','piola':'Piola · M2','lambrate':'Lambrate FS · M2'}
DOORS={a['gate']:a for a in read(dist,'addresses')}
GATES=list(DOORS)
REFS=read(dist,'station-metrics')
ROOMS=read(dist,'gate-counts')
PAIRS=read(dist,'gate-pairs')
NAMES={'durando':'Durando 10','lamasa':'La Masa 34','lambruschini':'Lambruschini 4','leonardo':'Leonardo 32'}
def url(q):
    return BASE+('' if q['file']=='index.html' else q['file'])
def js(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def map_point(g,point):
    cx,cy,w,h=SCENES['leonardo' if g=='leonardo' else 'bovisa']
    x,y=point
    px=round((x-cx)*111195*math.cos(math.radians(cy))+w/2)
    py=round((cy-y)*111195+h/2)
    assert 0<px<w and 0<py<h
    return [px,py]
def pack():
    def group(rows,keys):
        info={}
        for row in rows:
            tag=row['rent_cap_eur']+'-'+row['minutes_each_way']
            name=row.get('gate') or row['gate_a']+'-'+row['gate_b']
            info.setdefault(tag,{})[name]=[int(row[z]) if row[z] else None for z in keys]
        return info
    segments=json.loads((dist/'station-walks.geojson').read_text(encoding='utf-8'))['features']
    tracks={}
    for t in segments:
        p=t['properties']
        route=[map_point(p['gate'],xy) for xy in t['geometry']['coordinates']]
        tracks[p['gate'],p['osm_node'],p['direction']]='M'+' '.join(str(x)+','+str(y) for x,y in route)
    data={}
    for g,gate in DOORS.items():
        stops={}
        for code in STATIONS:
            options=[]
            for r in REFS:
                if r['gate']!=g or r['station']!=code:continue
                node=r['osm_node']
                nums=[int(r[k]) for k in ['to_gate_metres','to_gate_seconds','return_metres','return_seconds']]
                pt=map_point(g,(float(r['station_lon']),float(r['station_lat'])))
                options.append([node,*nums,pt,tracks[g,node,'to_gate'],tracks[g,node,'to_station']])
            if options:stops[code]=options
        data[g]={'zone':('leonardo' if g=='leonardo' else 'bovisa'),'point':map_point(g,(float(gate['longitude']),float(gate['latitude']))),'routes':stops,'label':gate['address'],'short':NAMES[g],'id':gate['polimi_offices']}
    return dict(doors=data,stations=STATIONS,scenes={k:v[2:] for k,v in SCENES.items()},
      rooms=group(ROOMS,['city_ads','city_within_limit','city_near_limit','campus_ads','campus_within_limit']),
      pairs=group(PAIRS,['within_both','within_either']))
def options(values,selected):
    return ''.join('<option value="'+str(k)+'"'+(' selected' if k==selected else '')+'>'+esc(str(v))+'</option>' for k,v in values)
def clock_time(s):
    return f"{s//60}:{s%60:02d}"

def station_ranges(q,pack):
    out=[]
    for door,g in pack['doors'].items():
        data=[]
        for code,paths in g['routes'].items():
            def bounds(position,conversion):
                ns=[conversion(p[position]) for p in paths]
                a,b=str(min(ns)),str(max(ns))
                return a if a==b else a+'–'+b
            m=bounds(1,int)
            a,b=min(p[2] for p in paths),max(p[2] for p in paths)
            seconds=clock_time(a) if a==b else clock_time(a)+'–'+clock_time(b)
            data.append(f'<tr><th scope="row">{STATIONS[code]}</th><td>{len(paths)}</td><td>{m} m</td><td>{seconds}</td></tr>')
        label=esc(g['label']+' · '+g['id'])
        out.append(f'<tbody><tr><th scope="rowgroup" class="group" colspan="4">{label}</th></tr>'+''.join(data)+'</tbody>')
    return ''.join(out)
def render(q,pack):
    u=url(q)
    lang=q['lang']
    alts=''.join(f'<link rel="alternate" hreflang="{w["lang"]}" href="{url(w)}">' for w in LANGS)
    switch=''.join('<a lang="'+w['lang']+'" hreflang="'+w['lang']+'" href="'+('./' if w['file']=='index.html' else w['file'])+'"'+(' aria-current="page"' if w==q else '')+'>'+w['locale']+'</a>' for w in LANGS)
    org={'@type':'Organization','url':'https://catcasa.io/','name':'CatCasa'}
    schema={'@context':'https://schema.org','@type':'Article','headline':q['title'],'url':u,'mainEntityOfPage':u,
            'description':q['desc'],'datePublished':DATE,'publisher':org,'author':org,'inLanguage':lang,
            'isBasedOn':[BASE+f for f in FILES],'citation':CAMPUS,'spatialCoverage':{'@type':'Place','name':'Milano, Italy'}}
    c=lambda x:esc(q[x])
    gates=options(((k,p['polimi_offices']+' · '+p['address']) for k,p in DOORS.items()),'durando')
    start=pack['doors']['durando']['routes']
    stations=options([(k,STATIONS[k]) for k in start],'bovisa')
    first=start['bovisa'][0]
    entries=options([(v[0],str(i+1)+' · '+str(v[1])+' m') for i,v in enumerate(start['bovisa'])],first[0])
    caps=options([(str(x),(str(x)+' €' if lang=='it' else '€'+str(x))) for x in (600,650,700,750,800)]+[('all',q['any'])],'all')
    times=options([(x,f"{x} {c('minutes')}") for x in (10,15,20,25,30)],20)
    names=[q['row'+v] for v in 'ABCD']
    lines=[]
    for i,k in enumerate(GATES):
        total,matched,near,local,localfit=pack['rooms']['all-20'][k]
        lines.append(f'<tr data-gate="{k}"><th scope="row"><span>{esc(names[i])}</span><small>{DOORS[k]["polimi_offices"]}</small></th><td>{localfit} / {local}</td><td>{matched} / {total}</td><td>{near}</td></tr>')
    pairs=[]
    for i,sel in enumerate(['durando-lamasa','durando-lambruschini','lamasa-lambruschini']):
        counts=pack['pairs']['all-20'][sel]
        pairs.append(f'<tr data-pair="{sel}"><th scope="row">{q["pair"+"ABC"[i]]}</th><td>{counts[0]}</td><td>{counts[1]}</td></tr>')
    files=''.join(f'<li><a href="{fn}" download>{esc(title)}<small>{fn.split(".")[-1].upper()} ↓</small></a></li>' for title,fn in zip(q['files'],FILES))
    threshold_rows=[]
    metrics=thresholds()
    for minute in [5,8,10,15,20,25,30]:
        v=metrics['all','all',minute]
        threshold_rows.append(f'<tr><th scope="row">{minute} {c("minutes")}</th><td>{v[3]} m</td><td>{v[5]} / {v[4]}</td><td>{v[9]} / {v[4]}</td></tr>')
    words={k:q[k] for k in ['pointTime','minutes','gate','station','mapAlt','share','copied','go','back','north','point']}
    words['locale']=lang
    xx,yy=first[5]
    tx,ty=pack['doors']['durando']['point']
    marker='<circle r="27" stroke="#fff" stroke-width="8"/>'
    html=f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{c('head')} · CatCasa</title>
<meta name="description" content="{c('desc')}">
<link rel="canonical" href="{u}">{alts}<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="article"><meta property="og:site_name" content="CatCasa Rental Data"><meta property="og:title" content="{c('head')}"><meta property="og:description" content="{c('desc')}"><meta property="og:url" content="{u}">
<link rel="icon" href="../metro/catcasa.png"><link rel="stylesheet" href="walking.css?v=2"><script type="application/ld+json">{js(schema)}</script>
</head>
<body><header><div class="top frame">
<a href="../" class="brand"><img src="../metro/catcasa.png" width="36" height="36" alt="">CatCasa <span>{c('nav')}</span></a>
<nav id="locale" aria-label="{c('other')}">{switch}</nav>
</div></header>
<main class="frame"><article>
<div class="intro">
<p class="dateline">{c('scope')} <i></i> <time datetime="2026-12-17">{c('date')}</time></p>
<h1>{c('title')}</h1>
<p class="lede">{c('intro')}</p><p class="by">{c('by')}</p>
</div>
<section class="station" aria-labelledby="stationTitle">
<div class="box">
<p class="tag">01 &nbsp;/&nbsp; {c('mapLabel')}</p>
<h2 id="stationTitle">{c('mapTitle')}</h2>
<label>{c('address')}<select id="door">{gates}</select></label>
<label>{c('from')}<select id="station">{stations}</select></label>
<label>{c('exit')}<select id="node">{entries}</select></label>
<p class="hint">{c('doorline')}</p>
</div>
<figure>
<div class="map-head"><div class="route-nav" role="group" aria-label="{c('direction')}">
<button id="forward" aria-pressed="true">{c('go')}</button><button id="return" aria-pressed="false">{c('back')}</button></div>
<p class="north"><span aria-hidden="true">↑</span> {c('north')}</p></div>
<div class="chart">
<svg id="diagram" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2720 1570" role="img" aria-label="{esc(q['mapAlt'].format(s=STATIONS['bovisa'],d=DOORS['durando']['address']))}">
<image id="street" href="bovisa.svg" width="2720" height="1570"/>
<g stroke-linejoin="round" stroke-linecap="round" fill="none">
<path id="whitepath" d="{first[6]}" stroke="#fff" stroke-width="38"/>
<path id="walkpath" d="{first[6]}" stroke="#057165" stroke-width="21"/>
</g>
<g id="baseMark" fill="#0d3545" transform="translate({xx} {yy})">{marker}</g>
<g id="addrMark" fill="#bf441b" transform="translate({tx} {ty})">{marker}</g></svg>
<span class="place sta" id="sta-label" style="left:{xx/27.2:.2f}%;top:{yy/15.7:.2f}%">Milano Bovisa</span>
<span class="place des" id="gate-label" style="left:{tx/27.2:.2f}%;top:{ty/15.7:.2f}%">Durando 10</span>
<div class="scale"><i></i><span id="metres">200 m</span></div>
<a class="credit" href="{OSM}">© OpenStreetMap contributors</a>
</div>
<figcaption><div class="measure" aria-live="polite"><p id="summary">{c('go')}</p><b id="duration">{c('pointTime').format(m=first[2]//60,s=first[2]%60)}</b><span id="distance">{first[1]} m</span></div>
<a href="https://www.openstreetmap.org/node/{first[0]}" id="source">{c('detail')} ↗</a></figcaption>
</figure>
<p class="hint note">{c('move')} {c('secNote')}</p>
</section>
<noscript><p>{c('plain')}</p></noscript>
<section class="housing" aria-labelledby="rentalTitle">
<p class="tag">02 &nbsp;/&nbsp; {c('adsLabel')}</p>
<div class="row"><h2 id="rentalTitle">{c('adsTitle')}</h2><div class="tools">
<button id="copy" hidden>{c('share')}</button><button id="print" hidden>{c('print')}</button></div></div>
<label id="shareFallback" hidden>{c('copyHelp')}<input readonly id="shareLink"></label>
<p class="opening">{c('adsIntro')}</p>
<div class="picker"><label>{c('budget')}<select id="cap">{caps}</select></label><label>{c('limit')}<select id="time">{times}</select></label></div>
<div class="results" aria-live="polite">
<table id="counts"><thead><tr><th scope="col">{c('gate')}</th><th scope="col">{c('campus')}</th><th scope="col">{c('city')}</th><th scope="col">{c('near')}</th></tr></thead>
<tbody>{''.join(lines)}</tbody></table>
<p class="hint">{c('tblHelp')} {c('nearHelp')}</p>
<h3>{c('pair')}</h3>
<table id="pairs"><thead><tr><th scope="col">{c('duo')}</th><th scope="col">{c('both')}</th><th scope="col">{c('either')}</th></tr></thead>
<tbody>{''.join(pairs)}</tbody></table></div></section>
<section class="reading"><p class="tag">03 &nbsp;/&nbsp; {c('take')}</p><div class="flow">
<div><p>{c('body1')}</p><p>{c('body2')}</p></div>
<aside><p>{c('body3')}</p><a href="{c('siteGuide')}">{c('linkGuide')} ↗</a></aside></div>
<h2>{c('stationTitle')}</h2><p class="opening">{c('stationIntro')}</p>
<table id="times"><caption>{c('rangeTitle')}</caption>
<thead><tr><th scope="col">{c('station')}</th><th scope="col">{c('points')}</th><th scope="col">{c('length')}</th><th scope="col">{c('time')}</th></tr></thead>
{station_ranges(q,pack)}</table>
</section>
<section class="reading radii" id="station-thresholds" aria-labelledby="radius-title">
<h2 id="radius-title">{c('stationCap')}</h2>
<p class="opening">{c('stationLead')}</p>
<table id="thresholds"><caption>{c('stationTable')}</caption>
<thead><tr><th scope="col">{c('leg')}</th><th scope="col">{c('rad')}</th><th scope="col">{c('inside')}</th><th scope="col">{c('ok')}</th></tr></thead>
<tbody>{''.join(threshold_rows)}</tbody></table>
<p class="hint">{c('stationLimit')}</p>
<div class="radius-nav"><a href="https://umap.openstreetmap.fr/it/map/milano-dalla-m2-a-piedi-al-politecnico-piola-o-lam_1499550" hreflang="it">{c('newMap')} ↗</a>
<a href="station-thresholds.csv" download>CSV ↓</a>
<a href="{REPO}blob/main/docs/polimi-walk/README.md" hreflang="en">{c('dataLink')} ↗</a></div>
</section>
<section class="method"><div><h2>{c('model')}</h2>
<p>{c('method1')}</p><p>{c('method2')}</p><p>{c('method3')}</p><p>{c('method4')}</p><p>{c('adExplain')}</p></div>
<div><h2>{c('download')}</h2><ul class="files">{files}</ul>
<h3>{c('sources')}</h3>
<ul class="links"><li><a href="{CAMPUS}">{c('campusLink')} ↗</a></li>
<li><a href="{DESIGN}">{c('designLink')} ↗</a></li>
<li><a href="{CIVIC}">{c('cityLink')} ↗</a></li></ul>
<p class="hint">{c('credit')}</p>
<p class="hint">Comune di Milano · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>
<p class="hint">{c('license')} · © <a href="{OSM}">OpenStreetMap contributors</a> · <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a></p>
</div></section>
</article></main>
<footer><div class="frame"><strong>{c('related')}</strong><a href="../milan-campus-map.html" hreflang="en">{c('linkMap')} ↗</a><a href="../metro/{q['file'] if lang!='en' else ''}">{c('linkMetro')} ↗</a><a href="../workbook.html" hreflang="en">{c('linkPdf')} ↗</a><a href="{REPO}">GitHub ↗</a></div></footer>
<script id="labels" type="application/json">{js(words)}</script>
<script id="dataset" type="application/json">{js(pack)}</script><script src="walking.js?v=2"></script></body></html>
"""
    (dist/q['file']).write_text(html,encoding='utf-8')

def publish():
    verify(dist)
    assert (dist/'station-thresholds.csv').read_bytes()==threshold_csv().encode()
    data=pack()
    for q in LANGS:render(q,data)
    return [url(q) for q in LANGS]

if __name__=='__main__':publish()
