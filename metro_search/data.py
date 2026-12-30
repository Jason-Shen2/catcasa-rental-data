"""Render the 30 December view alongside the 17 December research archive."""
from pathlib import Path
import json,csv,hashlib,itertools,io
from urllib.parse import urlencode
from html import escape as e

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=ROOT/'docs'/'metro'
HOST='https://catcasa.io'
BASE='https://jason-shen2.github.io/catcasa-rental-data/metro/'
FILE='milan-room-lines-2026-12-30.csv'
HASH='9286fe7a7b812cfb5e7e2075e867f5df6cd633586b59eb41ef38d93e7d628564'
WHEN='2026-12-30T09:55:52Z'
LINES=('M1','M2','M3','M4','M5')
CAPS='500 550 600 650 675 700 750 800 850 900 all'.split()
DATA=(HERE/FILE).read_bytes()
COPY=json.loads((HERE/'words.json').read_bytes())
assert __debug__ and all(COPY[k].keys()==COPY['en'].keys()for k in COPY)
assert hashlib.sha256(DATA).hexdigest()==HASH

def load():
    groups={c:{}for c in CAPS}
    for row in csv.DictReader(io.StringIO(DATA.decode())):
        assert row['start_utc']=='2026-12-30T09:52:56+00:00'and row['end_utc']=='2026-12-30T09:55:52+00:00'
        g=groups[row['max_eur_month']]
        k=row['match_any']
        assert k not in g and int(row['line_count'])==(0 if k=='city'else len(k.split('+')))
        g[k]=int(row['room_ads'])
    expected=['city']+['+'.join(x) for i in range(1,6)for x in itertools.combinations(LINES,i)]
    assert all(list(v)==expected and v['city']==v[expected[-1]]for v in groups.values())
    for k in expected:
        counts=[g[k]for g in groups.values()]
        assert counts==sorted(counts)and min(counts)>0
    return groups

COUNTS=load()
def series():
    pairs={};sets={}
    for c,v in COUNTS.items():
        pairs[c]={}
        for a,b in itertools.combinations(LINES,2):
            both=v[a]+v[b]-v[a+'+'+b]
            assert 0<=both<=min(v[a],v[b])
            pairs[c][a+b]=[v[a],v[b],both]
        sets[c]=[[k,n,v['city']]for k,n in v.items()if k!='city']
    return pairs,sets

def route(tag,lines,cap):
    assert tag in COPY and all(x in LINES for x in lines)and str(cap)in CAPS
    params={'term':'long','types':'room'}
    if lines:params['lines']=','.join(lines)
    if str(cap)!='all':params['max']=str(cap)
    params['lang']=tag
    return HOST+'/explore?'+urlencode(params)
def switch(w):
    return f'''<div class="switch-data" role="group" aria-label="{e(w['mode'])}">
<button hidden data-edition="30" type="button" aria-pressed="true">{e(w['now'])}</button>
<button hidden data-edition="17" type="button" aria-pressed="false">{e(w['before'])}</button>
<p id="scope-note" aria-live="polite">{e(w['summary'])}</p></div>'''
def links(q):
    tag=q['lang'].split('-')[0]
    first=q['caseLine'];cap=str(q['caseCap'])
    w=COPY[tag]
    def anchor(chosen,text):
        url=e(route(tag,chosen,cap))
        title=w['mapTitle'].format(a=text,r='€'+cap)
        return f'<a href="{url}" aria-label="{e(title)}">{e(text)}</a>'
    offers=[anchor([first],w['single'].format(f=first))]
    for second in LINES:
        if second!=first:offers.append(anchor([first,second],w['pair'].format(f=first,s=second)))
    offers.append(anchor([],w['city']))
    return f'''<div class="map-options">
<h3>{e(w['buttons'])} <span id="map-cap">€{cap}</span></h3>
<nav id="searches" aria-label="{e(w['buttons'])}">{''.join(offers)}</nav><p>{e(w['mapNote'])}</p></div>'''

def snapshot(w):
    name=e(w['view'])
    table=['<thead><tr>'+''.join(f'<th scope="col">{e(x)}</th>'for x in w['viewcols'])+'</tr></thead><tbody>']
    for cap,g in COUNTS.items():
        amount='€'+cap if cap!='all'else w['none']
        first,second,total=g['M1'],g['M2'],g['M1+M2']
        nums=[first,second,first+second-total,total-first,total,g['city']]
        table.append(f'<tr><th scope="row"><span data-limit="{cap}">{e(amount)}</span></th>'+''.join(f'<td>{n}</td>'for n in nums)+'</tr>')
    table.append('</tbody>')
    return f'''<section class="compare-rent" id="milano-20261230">
<p class="kicker"><time datetime="2026-12-30">{e(w['date'])}</time> · M1 + M2</p>
<h2>{name}</h2><p>{e(w['viewlead'])} <span hidden id="show-comparison">{e(w['try'])}</span></p>
<div class="scroll" tabindex="0" role="region" aria-label="{name}"><table class="rent-compare"><caption class="visually">{name}</caption>{''.join(table)}</table></div>
<div class="milan-questions"><div><h3>{e(w['question'])}</h3><p>{e(w['answer'])}</p></div><div><h3>{e(w['question2'])}</h3><p>{e(w['answer2'])}</p></div></div>
</section>
<section class="sample-notes" id="method">
<div><h2>{e(w['methodNow'])}</h2><p>{e(w['scope'])}</p><p>{e(w['warning'])}</p></div>
<div><a class="get-csv" href="{FILE}" download>{e(w['file'])} <span>CSV ↓</span></a>
<p><a href="after-m1-{w['langKey']}.png" data-chart download>{e(w['chart'])} · {e(w['date'])} (PNG)</a></p>
<p class="note">{e(w['citation'])}</p></div>
</section>
<section class="older" id="milano-20261217"><h2>{e(w['older'])}</h2><p>{e(w['archiveIntro'])}</p></section>'''

def dataset(w,lang):
    url=BASE+'#milano-20261230'
    obj={'@context':'https://schema.org','@type':'Dataset','@id':url,'name':w['dataTitle'],'description':w['scope']+' '+w['warning'],
         'url':url,'identifier':'catcasa-milan-room-lines-2026-12-30','inLanguage':lang,'datePublished':'2026-12-30',
         'temporalCoverage':'2026-12-30T09:52:56Z/2026-12-30T09:55:52Z','version':'2026-12-30',
         'spatialCoverage':{'@type':'City','name':'Milano','containedInPlace':{'@type':'Country','name':'Italia'}},
         'creator':{'@type':'Organization','name':'CatCasa','url':HOST+'/'},
         'variableMeasured':['max_eur_month','match_any','line_count','room_ads'],
         'distribution':{'@type':'DataDownload','contentUrl':BASE+FILE,'contentSize':str(len(DATA))+' bytes','sha256':HASH,'encodingFormat':'text/csv'}}
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def image(tag):return BASE+'after-m1-'+tag+'.png'
def preview(tag):
    alt=e(COPY[tag]['alt'])
    return f'''<meta property="og:image" content="{image(tag)}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image(tag)}">
<meta name="twitter:image:alt" content="{alt}">'''
def campus_link(tag,body):
    point=body.index('</aside>',body.index('<aside class="campus-revision"'))
    lang=''if tag=='en'else tag+'/'
    item=f'\n<a href="{BASE[:-6]}campus-lines/{lang}">{e(COPY[tag]["campus"])}</a>'
    return body[:point]+item+body[point:]
