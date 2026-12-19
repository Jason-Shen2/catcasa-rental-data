"""Publish a multilingual, offline-capable campus comparison with a static first result."""
from pathlib import Path
from html import escape as e
import json
from verify_lisboa import BUDGETS, FILES, RADII, LIMITS, verify

PROJECT = Path(__file__).resolve().parent
DIST = PROJECT / 'docs' / 'lisboa'
LABELS = json.loads((PROJECT / 'lisboa_copy.json').read_text(encoding='utf-8'))
BASE = 'https://jason-shen2.github.io/catcasa-rental-data/lisboa/'
UMAP = 'https://umap.openstreetmap.fr/pt/map/lisboa-de-metro-10-locais-de-estudo-e-50-estacoes-_1499248'
GIST = 'https://gist.github.com/Jason-Shen2/1d7a7ee2fa2adfc84d47d945f10ae20b'
ORG = {'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'}
SCHOOL = 'https://dados.cm-lisboa.pt/dataset/ensino-superior'
TRANSIT = 'https://dados.gov.pt/pt/datasets/gtfs-do-metropolitano-de-lisboa/'
REPO = 'https://github.com/Jason-Shen2/catcasa-rental-data'
PALETTE = {'A':'#1466ac','B':'#c6860d','C':'#078365','D':'#d13d3c'}
HOME = {'en':'en', 'pt':'en', 'it':'it', 'zh':'zh'}


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def url(q):
    return BASE + (q['file'] if q['file'] != 'index.html' else '')


def records(tables):
    campus, stations, trips, distances, counts, two, choices = tables
    keys = [v['site'] for v in campus]
    by_station = {s['station']:s for s in stations}
    coords = list(stations)+list(campus)
    west = min(float(r['longitude']) for r in coords)
    north = max(float(r['latitude']) for r in coords)

    def xy(r):
        return [round((float(r['longitude'])-west)*4550+38,2),round((north-float(r['latitude']))*5830+40,2)]

    def ints(row,fields):
        return [int(row[k]) for k in fields.split()]

    def scope(row):
        return '-'.join(row[k] for k in ['max_eur','metres','max_stops'])

    def group(r):
        return keys.index(r)

    routes = {x['route']:x['line'] for x in trips}
    sites = []
    for c in campus:
        near = []
        for v in distances:
            if v['site'] != c['site']:
                continue
            station = by_station[v['station']]
            reach = next(m for m in RADII if v['radius_'+str(m)]=='1')
            near.append([v['station'],station['name'],round(float(v['metres'])),reach,
                         ' + '.join(routes[j] for j in station['lines'].split('+'))])
        sites.append(dict(key=c['site'],name=c['name'],ref=c['reference'],url=c['source'],pos=xy(c),near=near))
    groups = {}
    for r in counts:
        g = groups.setdefault(scope(r), [[],[]])
        assert group(r['site']) == len(g[0])
        g[0].append(ints(r,'direct ride unique_ads unique_points'))
    pairs = []
    for r in two:
        k = [group(r['first']),group(r['second'])]
        if k not in pairs:
            pairs.append(k)
        g = groups[scope(r)]
        assert pairs.index(k)==len(g[1])
        g[1].append(ints(r,'shared either shared_points shared_without_older'))
    assert len(groups)==80 and len(pairs)==45
    assert all(len(g[0])==10 and len(g[1])==45 for g in groups.values())
    info = dict(sites=sites,pairs=pairs,groups=groups,pool=BUDGETS)
    return info, {s['station']:xy(s) for s in stations}, routes


def diagram(q,tables,info,coords,routes):
    campus,stations,trips = tables[:3]
    shapes = []
    for k in routes:
        points = ' '.join('%g,%g'%tuple(coords[t['station']]) for t in trips if t['route']==k)
        shapes.append(f'<polyline points="{points}" stroke="{PALETTE[k]}" stroke-linejoin="round" stroke-linecap="round" stroke-width="6" fill="none"/>')
    focus = set(v[0] for i in (1,3) for v in info['sites'][i]['near'] if v[3]<=650)
    for s in stations:
        key = s['station']
        x,y = coords[key]
        cl = 'switch' if len(s['lines'])>1 else 'stop'
        lit = ' active' if key in focus else ''
        shapes.append(f'<circle class="{cl}{lit}" data-station="{key}" cx="{x}" cy="{y}" r="{6 if cl=="switch" else 4.4}"><title>{e(s["name"])}</title></circle>')
    for k,x,y,side in [('OD',293,49,'start'),('RB',34,315,'start'),('AP',488,182,'start'),('SP',520,515,'start'),('CS',380,555,'end')]:
        s=next(s for s in stations if s['station']==k)
        shapes.append(f'<text x="{x}" y="{y}" text-anchor="{side}" class="town">{e(s["name"])}</text>')
    for label,idx in [('a',1),('b',3)]:
        x,y = info['sites'][idx]['pos']
        shapes.append(f'<g class="pin {label}" id="pin-{label}" transform="translate({x} {y})"><circle class="radius" r="34.1"/><circle class="mark" r="15"/><text x="0" y="6.2" text-anchor="middle">{label.upper()}</text></g>')
    legend = ''.join(f'<span><i style="background:{PALETTE[k]}"></i>{e(v)}</span>' for k,v in routes.items())
    return f"""<figure><figcaption>{e(q['mapTitle'])}</figcaption>
<svg aria-labelledby="map-title" role="img" viewBox="0 0 670 590" id="network" width="670" height="590">
<title id="map-title">{e(q['mapTitle'])} · NOVA / Católica</title>
<defs><pattern id="grid" width="52.46" height="52.46" patternUnits="userSpaceOnUse"><path d="M52.46 0H0V52.46" stroke="#bfd8d4" stroke-width=".9" fill="none"/></pattern></defs>
<rect width="670" height="590" fill="url(#grid)"/>
{''.join(shapes)}<path d="M38 523v7h52.46v-7" stroke="#294b49" stroke-width="2.7" fill="none"/><text x="37" y="556" class="town">1 km</text>
</svg>
<div class="legend" aria-label="{e(q['lines'])}">{legend}</div>
<p class="minor">{e(q['hint'])}</p><a href="{UMAP}">{e(q['open'])} ↗</a></figure>"""


def build(code,q,tables,info,coords,routes):
    sites = info['sites']
    stats, cross = info['groups']['650-650-8']
    fit = cross[info['pairs'].index([1,3])]
    options = [(i,v['name']) for i,v in enumerate(sites)]
    def selector(key,label,values,selected,letter=''):
        items = ''.join('<option value="'+e(str(x))+'"'+(' selected' if x==selected else '')+'>'+e(name)+'</option>' for x,name in values)
        sign = '<b class="badge '+key+'">'+letter+'</b> ' if letter else ''
        return f'<label for="{key}">{sign}{e(label)}<select id="{key}">{items}</select></label>'
    site_lists = ''.join(selector(key,q['place'],[(s['key'],s['name']) for s in sites],sites[i]['key'],key.upper()) for key,i in [('a',1),('b',3)])
    filters = selector('budget',q['cap'],[(b,'€'+b if b!='any' else q['any']) for b in BUDGETS],'650')
    filters += selector('radius',q['radius'],[(m,str(m)+' m') for m in RADII],650)
    filters += selector('stops',q['hops'],[(i,q['close'] if not i else q['unlimited'] if i==17 else str(i)) for i in LIMITS],8)
    def counterpart(i,key):
        data = sites[i]
        around = ''.join(f'<li data-key="{v[0]}">{e(v[1])} · {v[2]} m · {e(v[4])}</li>' for v in data['near'] if v[3]<=650)
        return f"""<section class="card" id="info-{key}">
<h3><b class="badge {key}">{key.upper()}</b> <span class="site">{e(data['name'])}</span></h3>
<a class="address" href="{data['url']}">{e(data['ref'])} ↗</a>
<p><strong class="value">{stats[i][2]}</strong> {e(q['total'])}</p>
<h4>{e(q['stations'])}</h4><ul class="station-list">{around}</ul></section>"""
    head = ''.join('<th scope="col">'+e(q[k])+'</th>' for k in ['place','near','by','count','pt'])
    body = ''.join('<tr data-site="'+t['key']+'"><th scope="row"><a href="'+t['url']+'">'+e(t['name'])+'</a></th>'
                   + ''.join(f'<td>{n}</td>' for n in stats[i]) + '</tr>' for i,t in enumerate(sites))
    downloads = [name+'.csv' for name in FILES]+['lisboa.umap']
    schema = {'@context':'https://schema.org','@type':'Article','url':url(q),'headline':q['title'],
              'description':q['desc'],'inLanguage':q['lang'],'author':ORG,'publisher':ORG,
              'datePublished':'2026-12-18','dateModified':'2026-12-18','citation':TRANSIT,
              'isBasedOn':[BASE+n for n in downloads]}
    downlinks = ''.join('<li><a download href="'+fn+'">'+e(label)+'</a> <small>'+('CSV' if fn.endswith('.csv') else 'UMAP')+'</small></li>' for fn,label in zip(downloads,q['files'].split('|')))
    assert downlinks.count('download')==8
    alts = '\n'.join(f'<link rel="alternate" hreflang="{v["lang"]}" href="{url(v)}">' for v in LABELS.values())
    lang = ''.join('<a lang="'+other['lang']+'" hreflang="'+other['lang']+'" href="'+('./' if other['file']=='index.html' else other['file'])+'"'
                   + (' aria-current="page"' if code==k else '')+'>'+other['label']+'</a>' for k,other in LABELS.items())
    guide = 'https://catcasa.io/' + ('' if code=='zh' else HOME[code]+'/') + 'guides/lisbon-student-room-budget'
    text = {k:q[k] for k in ['noStation','denom','copied','copy','mapTitle']}
    faq = ''.join(f'<h3>{e(q[k])}</h3><p>{e(q[l])}</p><p>{e(q[m])}</p>' for k,l,m in [
        ('altTitle','example','note'),('howTitle','method','distances'),('sampleTitle','sample','limitation')])
    return f"""<!doctype html>
<html lang="{q['lang']}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(q['title'])} | CatCasa</title>
<meta name="description" content="{e(q['desc'])}"><meta name="author" content="CatCasa">
<link rel="canonical" href="{url(q)}">
{alts}
<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="article"><meta property="og:url" content="{url(q)}">
<meta property="og:title" content="{e(q['title'])}"><meta property="og:description" content="{e(q['desc'])}">
<meta property="og:image" content="{BASE.rsplit('lisboa/',1)[0]}metro/catcasa.png"><meta name="theme-color" content="#f8f8f3">
<link rel="icon" href="../metro/catcasa.png"><link rel="stylesheet" href="lisboa.css">
<script type="application/ld+json">{compact(schema)}</script><script src="lisboa.js" defer></script></head>
<body id="top" tabindex="-1"><a class="skip" href="#results">{e(q['skip'])}</a>
<header><a class="brand" href="../"><img width="30" height="30" alt="" src="../metro/catcasa.png">{e(q['brand'])}</a><nav>{lang}</nav></header>
<main><article>
<div class="hero"><p class="kicker">{e(q['kicker'])} <time datetime="2026-12-18">{e(q['date'])}</time></p>
<h1>{e(q['title'])}</h1><p class="lead">{e(q['lead'])}</p></div>
<div class="panel">
<div class="query"><h2>{e(q['compare'])}</h2><p class="minor">{e(q['summary'])}</p>
<noscript><p>{e(q['noscript'])}</p></noscript>
<div id="controls" hidden><div class="choice">{site_lists}</div><div class="filters">{filters}</div></div>
<div class="results" id="results" tabindex="-1" aria-live="polite" aria-atomic="true">
<div class="number"><strong id="common">{fit[0]}</strong><div><h3>{e(q['both'])}</h3><span id="sample">{e(q['denom'].format(n=14))}</span></div></div>
<dl><div><dt>{e(q['pins'])}</dt><dd id="pins">{fit[2]}</dd></div><div><dt>{e(q['either'])}</dt><dd id="union">{fit[1]}</dd></div><div><dt>{e(q['fresh'])}</dt><dd id="fresh">{fit[3]}</dd></div></dl></div>
<div class="actions" hidden><button type="button" id="share">{e(q['copy'])}</button><button type="button" id="reset">{e(q['reset'])}</button></div>
<input id="fallback" type="text" aria-label="{e(q['copy'])}" readonly hidden></div>
{diagram(q,tables,info,coords,routes)}</div>
<div class="cards">{counterpart(1,'a')}{counterpart(3,'b')}</div>
<section id="table"><h2>{e(q['overview'])}</h2>
<div class="scroll" tabindex="0"><table><caption>{e(q['tableNote'])} <strong id="scope">€650 · 650 m · 8</strong></caption>
<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
<p class="minor">{e(q['method'])}</p></section>
<div class="lower"><section><h2>{e(q['how'])}</h2><p>{e(q['intro'])}</p>{faq.replace('<p>'+e(q['method'])+'</p>','')}</section>
<aside><h2>{e(q['sources'])}</h2><h3>{e(q['downloads'])}</h3>
<ul>{downlinks}</ul><p>{e(q['rights'])}</p>
<ul><li><a href="{SCHOOL}">Lisboa Aberta · Ensino Superior</a> · <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a></li>
<li><a href="{TRANSIT}">Metropolitano de Lisboa · GTFS</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></li>
<li><a href="https://www.metrolisboa.pt/viajar/mapas-e-diagramas/">Metro · Mapas e diagramas</a></li>
<li><a href="{UMAP}">{e(q['mapCaption'])}</a></li>
<li><a href="{GIST}">{e(q['table'])} · Português</a></li>
<li><a href="{guide}">{e(q['guide'])}{' · English' if code=='pt' else ''}</a></li>
<li><a href="{REPO}/blob/main/verify_lisboa.py">{e(q['code'])}</a></li></ul></aside></div>
</article></main><footer><span>{e(q['credit'])} · {e(q['date'])}</span><a href="#top">{e(q['top'])} ↑</a></footer>
<script id="numbers" type="application/json">{compact({**info,'text':text})}</script>
</body></html>
"""


def publish():
    tables = verify(DIST)
    data = records(tables)
    for code,q in LABELS.items():
        (DIST/q['file']).write_text(build(code,q,tables,*data), encoding='utf-8')
    return [url(q) for q in LABELS.values()]


if __name__ == '__main__':
    print(publish())
