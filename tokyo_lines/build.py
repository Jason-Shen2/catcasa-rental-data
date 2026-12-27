"""Rebuild three static Tokyo line comparisons using only the aggregate snapshot."""
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from itertools import combinations, product
import json
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'docs' / 'tokyo-lines'
ROOT = 'https://jason-shen2.github.io/catcasa-rental-data/'
BASE = ROOT + 'tokyo-lines/'
SITE = 'https://catcasa.io'
SOURCE = 'https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/tokyo_lines'
LANGS = ('en', 'ja', 'zh-Hans')
SLUGS = ('', 'ja/', 'zh/')
LOCALES = ('en_US', 'ja_JP', 'zh_CN')
NAMES = ('English', '日本語', '中文')
SHA = '3e4d3255fa3ecd590618812e2eda1e446f55d3c9ac148ad941dd36935878b35e'
COPY = json.loads((HERE / 'text.json').read_bytes())
SNAP = json.loads((HERE / 'counts.json').read_bytes())
LINES = SNAP['roster']
CODES = [x['code'] for x in LINES]
DEFAULT = ('Y', 'F', 80000, 10)
SCENARIOS = {(s['max'],s['walk']): s for s in SNAP['scenarios']}
CSV = 'tokyo-line-pairs.csv'
DATE = '2026-12-27'

def esc(s):
    return escape(str(s), quote=True)

def clean_json(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def canonical(i):
    return BASE + SLUGS[i]

def comparison(case, a, b):
    i,j = CODES.index(a), CODES.index(b)
    m = case['counts']
    x, y, common = m[i][i], m[j][j], m[i][j]
    return x, y, x-common, common, y-common, x+y-common

def check():
    assert sha256((HERE/'counts.json').read_bytes()).hexdigest() == SHA
    assert SNAP['origin'] == SITE and SNAP['city']=='tokyo' and SNAP['currency']=='JPY'
    assert len(LINES)==len(set(CODES))==len(set(line['name'] for line in LINES))==23
    assert set(CODES)==set(COPY['lines'])
    assert all(COPY['lines'][x['code']][1]==x['name'] for x in LINES)
    assert len(SCENARIOS)==len(SNAP['scenarios'])==30
    assert set(SCENARIOS)==set(product(SNAP['prices'], SNAP['walks']))
    assert [SNAP[k] for k in ('ads','furnished','withStops','withMultipleLines')]==[1049,955,695,265]
    assert SCENARIOS[None,None]['represented']==692
    for (rent,walk),case in SCENARIOS.items():
        m = case['counts']
        assert len(m)==23 and all(len(r)==23 for r in m)
        assert 0 <= case['represented'] <= case['accessKnown'] <= case['all'] <= 955
        if walk:
            assert case['accessKnown']==case['all']
        for i,line in enumerate(LINES):
            assert 0 <= m[i][i] <= line['n'] == SCENARIOS[None,None]['counts'][i][i]
            assert line['n']>=10
            for j,x in enumerate(m[i]):
                assert type(x) is int and 0 <= x==m[j][i] <= min(m[i][i],m[j][j])
                assert m[i][i]+m[j][j]-x <= case['represented']
    for rent,walk,a,b,result in SNAP['controls']:
        assert comparison(SCENARIOS[rent,walk],a,b)[-1]==result
    assert len(SNAP['controls'])==180
    assert [comparison(SCENARIOS[80000,10],*s['codes']) for s in COPY['schools']]==[
        (15,14,2,13,1,16),(9,61,4,5,56,65),(14,22,14,0,22,36)]
    assert comparison(SCENARIOS[80000,15],'Y','F')[-1]==37

def export_csv():
    out=StringIO(newline='')
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(('observed_utc','max_yen','walk_minutes','area_ads','with_station','covered_by_23',
                     'a_code','a_name','b_code','b_name','ads_a','ads_b','only_a','both','only_b','union'))
    for (rent,walk),s in SCENARIOS.items():
        for a,b in combinations(LINES,2):
            writer.writerow((SNAP['at'],rent,walk,s['all'],s['accessKnown'],s['represented'],
                            a['code'],a['name'],b['code'],b['name'],*comparison(s,a['code'],b['code'])))
    return out.getvalue()

def search(k, codes=(), rent=80000, walk=10):
    params={'term':SNAP['term'],'query':SNAP['query']}
    if codes:
        params['lines']=','.join(LINES[CODES.index(c)]['name'] for c in codes)
    if rent: params['max']=rent
    if walk: params['stationWalk']=walk
    params['lang']='zh' if k==2 else 'en'
    return SITE+'/cities/tokyo?'+urlencode(params)

def linked_data(k):
    ui = {key:v[k] for key,v in COPY['ui'].items()}
    url = canonical(k)
    return {'@context':'https://schema.org','@type':'Dataset','@id':BASE+'#data',
        'identifier':BASE+'#data','name':ui['dataset'],'url':url,'inLanguage':LANGS[k],
        'description':' '.join([ui['desc'], COPY['methods'][2][k]]),
        'creator':{'@type':'Organization','name':'CatCasa','url':SITE+'/'},
        'isBasedOn':search(k,(),None,None),'datePublished':DATE,'temporalCoverage':SNAP['at'],
        'spatialCoverage':{'@type':'Place','name':'Tokyo area, Japan'},
        'measurementTechnique':COPY['methods'][3][k],
        'variableMeasured':[ui[v] for v in ['limit','foot','qty','both','comb','increment']],
        'distribution':[{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':BASE+CSV}],
        'image':BASE+'lines-'+SLUGS[k].strip('/')+'.png' if k else BASE+'lines-en.png'}

def build(k):
    url, lang = canonical(k), LANGS[k]
    root = '../' if k else './'
    t = {key:v[k] for key,v in COPY['ui'].items()}
    line_names = {code:names[k] for code,names in COPY['lines'].items()}
    slug = ('en','ja','zh')[k]
    prefix = ('/en','/ja','')[k]
    case = SCENARIOS[80000,10]
    def line(code):
        return f'{code} · {line_names[code]}'
    def option(value,label,selected):
        val = value if value is not None else 'any'
        return f'<option value="{esc(val)}"{" selected" if selected else ""}>{esc(label)}</option>'
    def select(name,label,pairs,pre):
        options=''.join(option(v,txt,pre==v) for v,txt in pairs)
        return f'<label for="{name}">{esc(t[label])}<select id="{name}">{options}</select></label>'
    def rent_label(n):
        if n is None: return t['any']
        return f'{n:,}円' if k==1 else f'¥{n:,}'
    def walk_label(n):
        return str(n)+(' ' if k!=1 else '')+t['minutes'] if n else t['any']
    opts = [(c,line(c)) for c in CODES]
    form = ''.join([
        select('a','base',opts,'Y'),
        select('b','second',opts,'F'),
        select('rent','limit',[(n,rent_label(n)) for n in SNAP['prices']],80000),
        select('walk','foot',[(n,walk_label(n)) for n in SNAP['walks']],10)])
    versions = ''.join(f'<link rel="alternate" hreflang="{l}" href="{canonical(i)}">\n' for i,l in enumerate(LANGS))
    nav = ''.join(f'<a class="lang" lang="{l}" hreflang="{l}" href="{canonical(i)}" ' +
                  ('aria-current="page"' if i==k else '') + f'>{NAMES[i]}</a>' for i,l in enumerate(LANGS))
    cards, presets = [], []
    for school in COPY['schools']:
        a,b = school['codes']
        x,y,_,common,extra,total = comparison(case,a,b)
        url_source = school['links'][0 if k==0 else 1]
        attrs = f'data-pair="{a},{b}"'
        presets.append(f'<button type="button" {attrs}>{esc(school["place"][k])}</button>')
        cards.append(f'''<article>
<h3>{esc(school["title"][k])}</h3>
<p class="pair">{esc(line(a))} + {esc(line(b))}</p>
<p class="example"><span>{x} + {y} − {common} = <b>{total}</b></span><span>{esc(t['extra'])} <b>+{extra}</b></span></p>
<p>{esc(school["body"][k])}</p>
<div class="reading"><a href="{esc(url_source)}" hreflang="{'en' if k==0 and school['site']!=0 else 'ja'}">{esc(t['src'])} ↗</a>
<button type="button" {attrs} hidden class="js-only">{esc(t['see'])} ↑</button></div></article>''')
    rows = []
    for c in CODES:
        _,count,_,common,extra,total = comparison(case,'Y',c)
        flag=t['ref'] if c=='Y' else (t['selected'] if c=='F' else '')
        rows.append((c!='Y',-extra,-count,CODES.index(c),
            f'<tr data-code="{c}"><th scope="row"><span class="station">{esc(line(c))}</span> '
            f'<small>{esc(flag)}</small></th><td>{count}</td><td>{common}</td><td>+{extra}</td></tr>'))
    table=''.join(r[-1] for r in sorted(rows))
    methods=''.join(f'<p>{esc(m[k])}</p>' for m in COPY['methods'])
    payload = {'lang':('en','en','zh')[k], 'lines':[[x['code'],x['name'],line_names[x['code']]] for x in LINES],
               'texts':{key:t[key] for key in ['ref','selected','done','share','liveFirst','liveSecond','liveAll','noCity','choose','mask','back']},
               'cases':SNAP['scenarios']}
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t['title'])}</title><meta name="description" content="{esc(t['desc'])}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{url}">
{versions}<link rel="alternate" hreflang="x-default" href="{BASE}">
<link rel="alternate" type="text/csv" title="{esc(t['dataset'])}" href="{BASE}{CSV}">
<link rel="alternate" type="application/atom+xml" title="CatCasa" href="{ROOT}studies.xml">
<meta property="og:type" content="article"><meta property="og:locale" content="{LOCALES[k]}">
<meta property="og:site_name" content="CatCasa"><meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(t['heading'])}"><meta property="og:description" content="{esc(t['lead'])}">
<meta property="og:image" content="{BASE}lines-{slug}.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t['chart'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{root}rail.css">
<script type="application/ld+json">{clean_json(linked_data(k))}</script>
<script src="{root}rail.js" defer></script>
</head><body>
<a href="#compare" class="skip">{esc(t['jump'])}</a>
<header class="wrap"><a class="brand" href="{ROOT}">CatCasa</a><a href="{ROOT}">{esc(t['menu'])}</a>
<nav aria-label="Language">{nav}</nav></header>
<main class="wrap">
<div class="intro"><div>
<p class="dateline"><span aria-hidden="true"></span>{esc(t['sub'])}</p>
<h1>{esc(t['heading'])}</h1>
<p class="lead">{esc(t['lead'])}</p>
</div><aside><p>{esc(t['scope'])}</p><a href="#method">{esc(t['data'])} ↓</a></aside></div>
<section id="compare" tabindex="-1" aria-labelledby="compareTitle">
<div class="controls">
<h2 id="compareTitle">{esc(t['calc'])}</h2><div class="js-only" hidden>
<p class="hint">{esc(t['instructions'])}</p>
<div class="fields">{form}</div>
<div class="tools"><button id="swap" type="button">⇄ {esc(t['swap'])}</button><button id="reset" type="button">{esc(t['reset'])}</button></div>
<p class="presets"><b>{esc(t['try'])}</b>{''.join(presets)}</p>
<p class="hint">{esc(t['sample'])}</p>
</div>
<p id="fallbackText">{esc(t['nojs'])}</p>
</div>
<div class="output">
<div class="board" aria-live="polite" aria-atomic="true">
<p class="limits" id="limits">{esc(rent_label(80000))} · {esc(walk_label(10))}</p>
<p class="route"><span id="nameA">{esc(line('Y'))}</span> <span class="divider">+</span> <span id="nameB">{esc(line('F'))}</span></p>
<div class="figures">
<div><span>{esc(t['comb'])}</span><strong id="union">16</strong></div>
<div><span>{esc(t['increment'])}</span><strong id="new">+1</strong></div>
</div>
<div class="strip" aria-hidden="true"><i style="width:12.5%"></i><i style="width:81.25%"></i><i style="width:6.25%"></i></div>
<div class="parts">{''.join(f'<span><i></i>{esc(t[key])} <b id="{key}">{n}</b></span>' for key,n in [('onlyA',2),('both',13),('onlyB',1)])}</div>
<p class="math">{esc(t['totalEq'])} <span id="math">15 + 14 − 13 = 16</span></p>
<p id="empty" hidden>{esc(t['empty'])}</p>
</div>
<div class="cta"><a id="live" href="{esc(search(k,('Y','F')))}">{esc(t['live'])} ↗</a>
<a id="wide" href="{esc(search(k))}">{esc(t['liveAll'])}</a></div>
<p class="hint">{esc(t['liveNote'])}</p>
</div>
</section>
<div class="actions js-only" hidden><button id="share" type="button">{esc(t['share'])}</button>
<button type="button" id="print">{esc(t['print'])}</button>
<span class="hint" role="status" id="status"></span>
<label for="fallback" hidden>{esc(t['copyLabel'])}<input id="fallback" readonly></label></div>
<section class="chapter" id="routes">
<div><h2>{esc(t['table'])}</h2>
<p>{esc(t['full'])} {esc(t['explain'])}</p>
<p class="js-only" hidden>{esc(t['tableHint'])}</p>
<dl class="summary">{''.join(f'<div><dt>{esc(t[key])}</dt><dd id="{key}">{n}</dd></div>' for key,n in [('details',252),('coverage',252),('mentioned',249)])}</dl>
<p class="hint">{esc(t['legend'])}</p>
<div id="single"><a id="liveA" href="{esc(search(k,('Y',)))}">{esc(t['liveFirst'])} · {esc(line('Y'))}</a>
<a id="liveB" href="{esc(search(k,('F',)))}">{esc(t['liveSecond'])} · {esc(line('F'))}</a></div>
</div>
<div><table id="ranking"><caption id="caption">{esc(line('Y'))} · {esc(rent_label(80000))} · {esc(walk_label(10))}</caption><thead><tr>
<th scope="col">{esc(t['line'])}</th><th scope="col">{esc(t['qty'])}</th><th scope="col">{esc(t['overlap'])}</th>
<th scope="col">{esc(t['extra'])}</th></tr></thead><tbody>{table}</tbody></table>
<div class="tabletools"><button type="button" id="reveal" aria-controls="ranking" hidden aria-expanded="false">{esc(t['mask'])}</button>
<a class="js-only" hidden href="#compare">{esc(t['compareAgain'])} ↑</a></div></div></section>
<section class="chapter" id="campus"><div><h2>{esc(t['station'])}</h2>
<p>{esc(t['stationIntro'])}</p><h3>{esc(t['faq'])}</h3><p>{esc(t['schoolNote'])}</p></div>
<div>{''.join(cards)}</div></section>
<section class="chapter" id="method"><div><h2>{esc(t['method'])}</h2>
<p><time datetime="{SNAP['at']}">{esc(t['printDate'])}</time></p>
<div class="downloads"><a href="{root}{CSV}" download>{esc(t['download'])}</a>
<a href="{SOURCE}">{esc(t['code'])} ↗</a><a href="{esc(search(k,(),None,None))}">{esc(t['citeSource'])} ↗</a></div></div>
<div>{methods}<p>{esc(t['noteCounts'])}</p><p class="cite"><b>{esc(t['cite'])}</b><br>CatCasa, <cite>{esc(t['dataset'])}</cite>, {esc(t['printDate'])}. <a href="{url}">{url}</a></p></div></section>
</main>
<footer class="wrap"><a class="brand" href="{ROOT}">CatCasa</a>
<a href="{SITE}{prefix}/guides/tokyo-rental-budget">{esc(t['read'])}</a>
<a href="{SITE}{prefix}/guides/rent-comparison#tokyo-5">{esc(t['fees'])}</a>
<a href="{SITE}/{slug}/tokyo">{esc(t['next'])}</a></footer>
<script type="application/json" id="data">{clean_json(payload)}</script>
</body></html>
'''

def publish():
    check()
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/CSV).write_text(export_csv(),encoding='utf-8')
    for i,slug in enumerate(SLUGS):
        directory=OUT/slug
        directory.mkdir(exist_ok=True,parents=True)
        (directory/'index.html').write_text(build(i),encoding='utf-8')
    return [canonical(i) for i in range(3)]

if __name__=='__main__':
    print(*publish(),sep='\n')
