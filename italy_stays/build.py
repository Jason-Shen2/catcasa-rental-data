"""Render the multilingual municipal reader without contacting Istat or visitors."""
from hashlib import sha256
from html import escape
from pathlib import Path
import csv
import json
import re
from .extract import OUT, HEAD, SOURCE, METHOD, LICENCE, TERMS, OBS

HERE=Path(__file__).resolve().parent
HOME='https://jason-shen2.github.io/catcasa-rental-data/'
BASE=HOME+'italy-stays/'
CODE='https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/italy_stays'
STAMP='2026-12-28T07:42:00Z'
COPY=json.loads((HERE/'copy.json').read_text())
LONG=['Affitti di lungo periodo','Long-term rents','意大利长租月租','Langzeitmieten','Loyers de longue durée',
      'Alquiler de larga duración','Arrendamentos de longa duração','イタリアの長期賃貸','Huur op lange termijn']
PRINCIPAL=['074012','059009','059014']
TOWNS=['074012','059009','059014','058079','068024','072006','008055','090003','099014','027042','037006','058091']
LINKS=[
    ('Ostuni','Regione Puglia','https://registroregionale.ect.regione.puglia.it/pubblico'),
    ('Gaeta','Parchi Lazio','https://www.parchilazio.it/monteorlando-ricerca_dormire'),
    ('Minturno','Visit Minturno Scauri','https://visitminturnoscauri.it/?tipologia-attivita=dove-dormire'),
]
DEFAULT='Buongiorno, vorrei un preventivo per 4 persone e 7 notti. Cerchiamo un alloggio con almeno 2 camere da letto. Potete confermare se avremo l’intero alloggio e indicare quanti letti ci sono in ciascuna camera? Quanto costa in totale il soggiorno, comprese le spese obbligatorie? Potete indicare a parte la cauzione rimborsabile? Grazie.'
# Search aliases refer to municipalities. The result always shows Istat's name, area and code.
ALIASES={
    '074012':'Villanova di Ostuni 奥斯图尼 オストゥーニ',
    '059009':'加埃塔 ガエータ Serapo',
    '059014':'Scauri 明图尔诺 ミントゥルノ',
    '058079':'Torvaianica Torvajanica',
    '058091':'Rom Rome Roma 罗马 羅馬 ローマ',
    '048017':'Florence Florenz Florencia Florença 佛罗伦萨 佛羅倫斯 フィレンツェ',
    '027042':'Venice Venedig Venise Venecia Veneza Mestre 威尼斯 ベネチア ヴェネツィア',
    '015146':'Milan Mailand Milaan Milán Milão 米兰 米蘭 ミラノ',
    '017179':'西尔苗内 シルミオーネ',
    '023043':'拉齐塞 ラツィーゼ',
    '008055':'San Remo 圣雷莫 サンレモ',
    '008065':'Vintimille 文蒂米利亚 ヴェンティミリア',
    '063049':'Naples Neapel Nápoles 那不勒斯 拿坡里 ナポリ',
    '063080':'Sorrente Sorrent 索伦托 ソレント',
    '037006':'Bologne Bolonia Bolonha 博洛尼亚 波隆那 ボローニャ',
    '050026':'Pise 比萨 比薩 ピサ',
    '013075':'科莫 コモ',
    '097084':'瓦伦纳 ヴァレンナ',
    '090003':'阿尔盖罗 アルゲーロ',
    '092009':'卡利亚里 カリャリ',
    '072006':'巴里 バーリ',
    '099014':'里米尼 リミニ',
    '001272':'Turin Turijn Turín Turim 都灵 都靈 トリノ',
    '023091':'Vérone 维罗纳 ヴェローナ',
    '032006':'Triest Triëst 的里雅斯特 トリエステ',
    '082053':'Palerme 巴勒莫 パレルモ',
    '028060':'Padua Padoue Pádova Pádua 帕多瓦 パドヴァ',
    '010025':'Genoa Genua Gênes Génova Gênova 热那亚 ジェノヴァ',
}
def canonical(k):
    slug=COPY[k]['path']
    return BASE+(slug+'/' if slug else '')

def esc(value):return escape(str(value),quote=True)
def compact(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def read():
    meta=json.loads((OUT/'source.json').read_bytes())
    assert sha256((OUT/'istat-2025.csv').read_bytes()).hexdigest()==meta['sha256']
    data={}
    areas={}
    with (OUT/'istat-2025.csv').open(newline='') as f:
        reader=csv.reader(f)
        assert tuple(next(reader))==HEAD
        for k,n,c,area,d,a,b,t,md,ma in reader:
            assert re.fullmatch('[0-9]{6}',k) and k not in data
            assert bool(d)==bool(b)==(not md) and bool(a)==bool(t)==(not ma)
            assert areas.setdefault(k[:3],area)==area
            data[k]=[n,*[int(v) if v else None for v in [d,a,b,t]]]
    assert len(data)==7896 and len(areas)==107 and all(k in data for k in ALIASES)
    assert [data[k][0] for k in PRINCIPAL]==[v[0] for v in LINKS]
    assert [sum(r[j] for r in data.values() if r[j] is not None) for j in range(1,5)]==[625369,738751,3275706,7687036]
    return data,areas

def pct(a,b):
    if a is None or b is None:return None
    return (2000*a+b)//(2*b)

def fmt(v,lang):
    if v is None:return '—'
    sep={'fr':'\u202f','pt-PT':'\u00a0','zh-Hans':',','en':',','ja':','}.get(lang,'.')
    return format(v,',d').replace(',',sep)

def share(a,b,lang):
    value=pct(a,b)
    if value is None:return '—'
    dot='.' if lang in ['en','zh-Hans','ja'] else ','
    suffix='\u00a0%' if lang in ['de','fr','es'] else '%'
    return str(value//10)+dot+str(value%10)+suffix

def numbers(a,b,lang):
    return fmt(a,lang)+' / '+fmt(b,lang)

def reading(v,t):
    lang=t['lang']
    blocks=[]
    for i,key in [(1,'est'),(3,'bed')]:
        a,b=v[i:i+2]
        width=pct(a,b)
        style=f'width:{width/10:.1f}%' if width is not None else 'width:0'
        blocks.append(f'''<div class="measure {key}">
              <dt>{esc(t[key])}</dt>
              <dd><strong>{share(a,b,lang)}</strong> <span>{numbers(a,b,lang)}</span>
              <i aria-hidden="true"><b style="{style}"></b></i></dd>
            </div>''')
    return '\n'.join(blocks)

def card(k,place,area,t,id):
    return f'''<div class="municipality" id="place-{id}">
    <p class="loc"><span>{esc(area)}</span> · <span>{k}</span></p>
    <h3>{esc(place[0])}</h3>
    <dl>{reading(place,t)}</dl>
    <p class="caution" hidden></p>
    <button class="switch" type="button" data-switch="{id}" aria-controls="finder" aria-expanded="false" hidden>{esc(t["find"])} <span aria-hidden="true">↗</span></button>
    </div>'''

def table(t,data,areas):
    lang=t['lang']
    rows=[]
    for code in dict.fromkeys([t['left'],t['right']]+TOWNS):
        name,he,all_e,hb,all_b=data[code]
        rows.append(f'''<tr><th scope="row">{esc(name)}<small>{esc(areas[code[:3]])} · {code}</small></th>
            <td>{share(he,all_e,lang)} <small>{numbers(he,all_e,lang)}</small></td>
            <td>{share(hb,all_b,lang)} <small>{numbers(hb,all_b,lang)}</small></td></tr>''')
    return f'''<table><caption>{esc(t['ratio'])}</caption><thead><tr><th scope="col">{esc(t['municipality'])}</th>
          <th scope="col">{esc(t['est'])}</th><th scope="col">{esc(t['bed'])}</th></tr></thead>
          <tbody>{''.join(rows)}</tbody></table>'''

def prompt(t):
    fields=''
    for id,maxi,val in [('guests',10,4),('nights',31,7),('rooms',6,2)]:
        options=''.join(f'<option value="{n}"{" selected" if n==val else ""}>{n}</option>' for n in range(1,maxi+1))
        fields+=f'<label>{esc(t[id])}<select id="{id}">{options}</select></label>'
    extras=''.join(f'<label><input type="checkbox" id="{key}"><span>{esc(t[key])}</span></label>' for key in ['late','access','agent'])
    return f'''<div class="request">
  <div><h2 id="ask">{esc(t['itrequest'])}</h2><p>{esc(t['leadit'])}</p>
  <div id="fields" hidden><div class="fields">{fields}</div><div class="options">{extras}</div></div></div>
  <div class="quote"><span class="kicker">IT · Italiano</span><p id="draft" lang="it" aria-live="polite">{DEFAULT}</p>
  <button type="button" data-copy="draft" hidden>{esc(t['copyit'])}</button>
  <div class="feedback" role="status"></div></div></div>
  <p class="minor" data-private hidden>{esc(t['local'])}</p>'''

def resources(t,k):
    locale='it' if t['lang']=='it' else 'en'
    atlas=t['path'] if t['path'] in ['zh','en'] else locale
    bridge=HOME+'notti/'+('' if locale=='it' else 'en.html')
    links=''
    for name,title,site in LINKS:
        key=name.lower()
        links+=f'''<div>
        <h3>{name}</h3><p>{esc(t[key])}</p>
        <p><a href="{esc(site)}" hreflang="it">{title} ↗</a>
        <a href="https://catcasa.io/{locale}/{key}" hreflang="{locale}">{esc(t['guide'])} · {name} ↗</a></p></div>'''
    return f'''<h2>{esc(t['intro3'])}</h2>
    <div class="steps">{links}</div>
    <div class="links"><a href="{bridge}" hreflang="{locale}">{esc(t['nightsLink'])} →</a>
    <a href="https://catcasa.io/{atlas}/rent-atlas/italy" hreflang="{atlas}">CatCasa · {esc(LONG[k])} ↗</a></div>'''

def metadata(t,k,url,art):
    org={'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'}
    ref={'@type':'Organization','name':'Istat','url':'https://www.istat.it/'}
    dataset={'@type':'Dataset','@id':BASE+'#istat-2025','name':'Istat · Capacità degli esercizi ricettivi per comune, 2025',
             'description':'Municipal counts of establishments and bed places in the Istat DWELLINGS and ALL categories. CatCasa reshaped 2025 observations into 7,896 rows with the 2025 area names and status marks.',
             'creator':ref,'publisher':org,'isBasedOn':SOURCE,'license':LICENCE,
             'url':BASE+'#data','temporalCoverage':'2025','inLanguage':'it',
             'spatialCoverage':{'@type':'Place','name':'Italia'},
             'variableMeasured':['NUM_EST / DWELLINGS','NUM_EST / ALL','BEDS / DWELLINGS','BEDS / ALL'],
             'distribution':{'@type':'DataDownload','contentUrl':BASE+'istat-2025.csv','encodingFormat':'text/csv'}}
    article={'@type':'Article','headline':t['heading'],'author':org,'publisher':org,
             'datePublished':STAMP,'dateModified':STAMP,'description':t['search'],'inLanguage':t['lang'],
             'image':art,'mainEntityOfPage':url,'url':url,'about':{'@id':dataset['@id']},
             'citation':[METHOD,SOURCE]}
    return compact({'@context':'https://schema.org','@graph':[article,dataset]})

def page(k,t,data,areas):
    url=canonical(k)
    thumb=url+'shares.png'
    lang=t['lang']
    m=t['mast']
    p='' if k==0 else '../'
    opts=''.join(f'<a lang="{v["lang"]}" hreflang="{v["lang"]}" href="{canonical(i)}"'+(' aria-current="page"' if k==i else '')+f'>{v["language"]}</a>' for i,v in enumerate(COPY))
    alternate='\n'.join(f'<link rel="alternate" hreflang="{v["lang"]}" href="{canonical(i)}">' for i,v in enumerate(COPY))
    cards=''.join(card(code,data[code],areas[code[:3]],t,c) for c,code in zip(['a','b'],[t['left'],t['right']]))
    conf=compact({key:t[key] for key in ['left','right','lang','small','mark','none','commonCount','missingPair','invalid','error','manual','copied','label','copiedText','find']})
    alt=f"{t['country']} 2025 · {t['category']} · {t['est']} {share(625369,738751,lang)} · {t['bed']} {share(3275706,7687036,lang)}"
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(t['title'])} | CatCasa</title>
<meta name="description" content="{esc(t['search'])}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="canonical" href="{url}">
{alternate}
<link rel="alternate" hreflang="x-default" href="{BASE}">
<link rel="alternate" type="text/csv" href="{BASE}istat-2025.csv" title="{esc(t['dataset'])}">
<link rel="icon" href="{HOME}studio-or-room/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}reader.css">
<meta property="og:url" content="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="CatCasa">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['search'])}">
<meta property="og:image" content="{thumb}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{thumb}">
<script type="application/ld+json">{metadata(t,k,url,thumb)}</script>
<script id="terms" type="application/json">{conf}</script>
<script defer src="{p}towns.js"></script>
<script defer src="{p}reader.js"></script>
</head>
<body>
<a class="skip" href="#compare">{esc(t['compare'])}</a>
<header><div class="wrap top"><a class="brand" href="{HOME}"><img src="{HOME}studio-or-room/mark.svg" width="33" height="33" alt="">CatCasa <span>{esc(m)}</span></a>
<nav aria-label="{esc(t['language'])}">{opts}</nav></div></header>
<main class="wrap">
<section class="intro">
<div>
<p class="kicker"><span>{esc(t['country'])}</span> · Istat 2025</p>
<h1>{esc(t['heading'])}</h1>
<p class="lead">{esc(t['intro'])}</p>
<div class="links"><a class="cta" href="#compare">{esc(t['compare'])} ↓</a><a href="#data">{esc(t['dataset'])} · CSV</a></div>
</div>
<figure><figcaption>{esc(t['country'])} &nbsp; / &nbsp; {esc(t['category'])} · 2025</figcaption>
<dl>{reading([t['country'],625369,738751,3275706,7687036],t)}</dl>
<a class="source" href="#data">Istat · {esc(t['head'])} ↓</a></figure>
</section>
<section id="compare" tabindex="-1">
<p class="kicker">01 &nbsp; / &nbsp; {esc(t['category'])}</p>
<h2>{esc(t['compare'])}</h2>
<p class="chosen">{esc(t['included'])} · 2025</p>
<div id="choices">{cards}</div>
<div id="finder" hidden>
<div class="find-header"><label for="search">{esc(t['label'])}</label><button id="exit" type="button">{esc(t['close'])} ×</button></div>
<input id="search" type="search" maxlength="85" placeholder="{esc(t['left'])} · {esc(data[t['left']][0])}" autocomplete="off" spellcheck="false" aria-describedby="help">
<p id="help">{esc(t['help'])}</p>
<p id="count" role="status"></p><div id="suggestions"></div></div>
<div id="info" role="status"></div>
<div id="actions" class="links" hidden><button type="button" data-copy="pair">{esc(t['copy'])}</button>
<button id="reset" type="button">{esc(t['reset'])}</button>
<button id="print" type="button">{esc(t['print'])}</button>
<div class="feedback" role="status"></div></div>
<p class="minor">{esc(t['glossary'])}</p>
<noscript><p><a href="{p}istat-2025.csv" download>{esc(t['lookup'])} ↓</a></p></noscript>
</section>
<section id="towns" class="examples">
<div class="note"><span class="kicker">02 &nbsp; / &nbsp; Istat 2025</span>
<h2>{esc(t['examples'])}</h2><p>{esc(t['story'])}</p>
<a href="{p}istat-2025.csv" download>{esc(t['lookup'])} · CSV ↓</a></div>
<div>{table(t,data,areas)}</div>
</section>
<section class="draft">
<p class="kicker">03 &nbsp; / &nbsp; Italiano</p>
{prompt(t)}
</section>
<section class="further">{resources(t,k)}</section>
<section id="data">
<p class="kicker">04 &nbsp; / &nbsp; Istat · 2025</p>
<h2>{esc(t['head'])}</h2>
<div class="method">
<div><p>{esc(t['terms'])}</p><p>{esc(t['units'])}</p><p>{esc(t['adjustment'])}</p><p>{esc(t['mark'])}</p><p>{esc(t['limits'])}</p></div>
<div class="records">
<p>{esc(t['when'])} <time datetime="{OBS}">{OBS}</time></p>
<p><a lang="it" href="{esc(METHOD)}">Istat · Capacità degli esercizi ricettivi</a> · <a href="{esc(SOURCE)}">SDMX</a></p>
<p><a href="{p}istat-2025.csv" download>{esc(t['dataset'])} · CSV ↓</a><br>
<a href="{p}source.json">JSON</a> · <a href="{CODE}">{esc(t['code'])} ↗</a></p>
<p><a href="{TERMS}">Istat 2025</a> · <a href="{LICENCE}">CC BY 4.0</a> · <a href="{thumb}" download>PNG ↓</a></p>
<p class="cite">{esc(t['citation'])}<br>CatCasa, <a href="{url}"><cite>{esc(t['title'])}</cite></a>, {OBS}. Istat, 2025 · 122_54_DF_DCSC_TUR_1.</p></div>
</div>
</section>
</main><footer><div class="wrap"><a href="{HOME}">CatCasa · {esc(t['mast'])}</a><a href="https://catcasa.io/">catcasa.io ↗</a></div></footer>
</body></html>
'''

def publish():
    data,areas=read()
    assert all(v or key=='path' for c in COPY for key,v in c.items())
    assert len({v['lang'] for v in COPY})==len(COPY)==9 and all(t.keys()==COPY[0].keys() for t in COPY)
    content={'towns':data,'areas':areas,'aliases':ALIASES}
    (OUT/'towns.js').write_text('"use strict";window.CatCasaStays='+compact(content)+';\n')
    for name in ['reader.js','reader.css']:(OUT/name).write_bytes((HERE/name).read_bytes())
    for k,t in enumerate(COPY):
        folder=OUT/t['path']
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'index.html').write_text(page(k,t,data,areas))
    return [canonical(k) for k in range(len(COPY))]
