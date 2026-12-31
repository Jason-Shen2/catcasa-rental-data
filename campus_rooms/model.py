"""Campus pin study • all inputs aggregated before leaving the catalogue."""
from pathlib import Path
from urllib.parse import urlencode
import csv,io,json

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'docs'/'campus-rooms'
SITE='https://jason-shen2.github.io/catcasa-rental-data/'
ROOT=SITE+'campus-rooms/'
HOST='https://catcasa.io'
EXTRACT='2026-12-31'
NATIVES={'IT':'it','PT':'pt','FR':'fr','BE':'fr','ES':'es','DE':'de'}
UI={'en':'English','de':'Deutsch','es':'Español','fr':'Français','it':'Italiano','pt':'Português','zh':'简体中文'}
LANG={t:json.loads((HERE/'lang'/(t+'.json')).read_text())for t in UI}
SAMPLE=json.loads((HERE/'sample.json').read_text())
LIST=SAMPLE['centres']
BY_ID={x['id']:x for x in LIST}
LIMITS=SAMPLE['thresholds']
NAMES=json.loads((HERE/'names.json').read_text())
ASK=json.loads((HERE/'messages.json').read_text())
DEFAULT={'en':'lyon','fr':'lyon','it':'poggi','de':'berlin','es':'madrid','pt':'porto','zh':'milano'}
RADIUS={'inner':(0,2),'outer':(2,4),'wide':(0,4)}
def locale(k):return {'pt':'pt-PT','zh':'zh-Hans'}.get(k,k)
def host_lang(k):return k if k in ('fr','it','zh')else 'en'
def dest(k):return OUT if k=='en' else OUT/k
def origin(k):return ROOT if k=='en' else ROOT+k+'/'
def money(k,n):
    assert n*100==int(n*100)
    s=f'{n:.2f}'.rstrip('0').rstrip('.')
    return '€'+s if k in ('en','zh')else s.replace('.',',')+'\u00a0€'
def money_gap(k,n):
    return ('+' if n>0 else '−' if n<0 else '')+money(k,abs(n))
def integer(k,n):return f'{n:,}'.replace(',',','if k in ('en','zh')else '\u202f'if k in ('pt','fr')else '.')
def label(p):return p['place']+' · '+p['site']
def route(city,k,limit):
    assert city in NAMES and (not limit or limit in LIMITS)
    path='/explore' if city=='milan'else '/cities/'+city
    q={'term':'long','types':'room','lang':host_lang(k)}
    if limit:q['max']=limit
    return HOST+path+'?'+urlencode(q)
def data():
    fields=['country','place','reference','latitude','longitude','university_url','coordinate_url','wikidata_rev',
        'band','min_km','max_km','ads','pins_4dp','most_ads_per_pin','median_eur','median_of_pin_medians_eur','within_1_8_median_eur','within_2_2_median_eur']
    for limit in LIMITS:fields.extend([f'ads_le_{limit}',f'pins_le_{limit}'])
    out=[]
    for p in LIST:
        for r,d in p['rings'].items():
            coords=p.get('coordinate',p['source'])
            arr=[p['cc'],p['place'],p['site'],p['lat'],p['lng'],p['source'],coords,p.get('revision'),
                r,*RADIUS[r],d['ads'],d['points'],d['maxAtPoint'],d['median'],d['pointMedian'],
                *(p['sensitivity']if r=='inner'else [None,None])]
            for pair in d['available']:arr.extend(pair)
            out.append(dict(zip(fields,arr,strict=True)))
    return out

def downloads():
    rows=data()
    stream=io.StringIO(newline='')
    w=csv.DictWriter(stream,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    rest={'study':ROOT,'currency':'EUR','period':'month','observed_utc':SAMPLE['captured'],'publisher':'CatCasa',
        'population':'Spacest private-room long-term ads in the public CatCasa index. A snapshot of monthly asking rents.',
        'distances':'Haversine, R=6371.0088 km. Include the outer edge. The outer ring excludes exactly 2 km. Wide rows replace both small or sparse rings.',
        'unit':'One ad. Pins group latitude and longitude rounded to 4 decimals. A pin is not a building ID.',
        'limits':'At least 20 ads and 10 pins per price sample. A blank sensitivity result fails this threshold or does not apply. Multiple centres may include the same ad.',
        'rows':rows}
    return {'campus-rooms.csv':stream.getvalue(),'campus-rooms.json':json.dumps(rest,ensure_ascii=False,indent=2)+'\n'}
def validate():
    assert len(LIST)==19 and set(BY_ID)==set(ASK) and len(set(ASK.values()))==19
    assert len(data())==33 and set(NAMES)=={c for x in LIST for c,_ in x['search']}
    assert set(NATIVES)=={x['cc']for x in LIST}
    assert len({t['title']for t in LANG.values()})==len(LANG)
    for k,t in LANG.items():
        assert set(t)==set(LANG['en']) and all(v.strip()for v in t.values())
        assert 30<len(t['lead'])<340
    assert LIMITS==list(range(500,1001,100))
    for r in data():
        assert r['pins_4dp']>=10 and r['ads']>=20 and r['university_url'].startswith('https://')
    assert all(not s or s in LIMITS for x in LIST for _,s in x['search'])
