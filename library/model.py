"""The reader uses a fixed Rent Atlas observation. A newer snapshot must have its own date and fresh validation."""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
from urllib.parse import urlencode
import hashlib,io,csv,json,re
from rent_fit.build import NAMES

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DOCS=ROOT/'docs'
OUT=DOCS/'rent-library'
HOST='https://catcasa.io'
SITE='https://jason-shen2.github.io/catcasa-rental-data/'
URL=SITE+'rent-library/'
PUBLISHER={'@type':'Organization','@id':HOST+'/#organization','name':'CatCasa','url':HOST+'/'}
SOURCE=HOST+'/rent-atlas-data/2026-12-26/all'
PROJECT='https://github.com/Jason-Shen2/catcasa-rental-data'
DATE='2026-12-26'
OBS=DATE+'T14:03:51.896Z'
STAMP='2026-12-29T11:40:00Z'
REVISED='2026-12-31T17:20:41Z'
FROZEN=json.loads((HERE/'sources.json').read_bytes())
GROUPS=FROZEN['files']
TYPES=('room','shared-room','studio','apartment')
COUNTRIES=('AT','BE','DE','ES','FR','IT','JP','PT')
# ISO language tag, display, initial area and type, language used by the interactive site
EDITIONS={
 'en':('en','English','berlin','room','en'),
 'zh':('zh-Hans','简体中文','milan','room','zh'),
 'zh-hant':('zh-Hant','繁體中文','tokyo','room','zh'),
 'it':('it','Italiano','rome','room','it'),
 'fr':('fr','Français','paris','room','fr'),
 'es':('es','Español','madrid','room','en'),
 'pt':('pt-PT','Português','lisbon','room','en'),
 'de':('de','Deutsch','vienna','studio','en'),
 'ja':('ja','日本語','tokyo','room','en'),
 'nl':('nl','Nederlands','bruxelles','room','en'),
 'ko':('ko','한국어','barcelona','room','en'),
 'id':('id','Bahasa Indonesia','munich','room','en')
}
FIRST=dict(AT='vienna',BE='bruxelles',DE='berlin',ES='madrid',FR='paris',IT='milan',JP='tokyo',PT='lisbon')
DATA_LABELS={
 'japan': ('2026-12-31',('JP',),'price',SITE+'japan-rent/','#dataset'),
 'distance': ('2026-12-31',('BE','DE','ES','FR','IT','PT'),'price',SITE+'campus-rooms/','#data'),
 'atlas': ('2026-12-26',COUNTRIES,'price',HOST+'/en/rent-atlas','#dataset'),
 'minimum': ('2026-12-30',('AT','BE','DE','ES','FR','IT','PT'),'price',SITE+'minimum-stay/','#data'),
 'lines': ('2026-12-30',('IT',),'transit',SITE+'metro/','#milano-20261230'),
 'deposit': ('2026-12-28',('AT','BE','DE','ES','FR','IT','PT'),'cash',SITE+'rent-deposit/','pairs.csv#2026-12-28'),
 'campus': ('2026-12-29',('IT','FR'),'transit',SITE+'campus-lines/','#data-2026-12-29'),
 'areas': ('2026-12-29',('IT','FR'),'price',URL+'#areas',''),
 'rail': ('2026-12-27',('JP',),'transit',SITE+'tokyo-lines/','#data'),
 'studio': ('2026-12-26',('DE','ES','FR','IT','PT'),'price',SITE+'studio-or-room/','#data'),
 'grants': ('2026-12-26',('AT','BE','DE','ES','FR','IT','PT'),'cash',SITE+'erasmus-rent/','#samples-2026-12-26'),
 'stay': ('2026-12-18',('JP',),'cash',SITE+'tokyo-stay/','#dataset'),
 'metro': ('2026-12-17',('IT',),'transit',SITE+'milan-campus-after-metro.html','#compare'),
 'archive': ('2026-12-17',('DE','ES','FR','IT','JP','PT'),'price',SITE,'#dataset')
}
def sha(b):return hashlib.sha256(b).hexdigest()
def path(tag):return '' if tag=='en'else tag+'/'
def canonical(tag):return URL+path(tag)
def language(tag):return EDITIONS[tag][0]
def atlas_lang(tag):return tag if tag in ('zh','it','en','fr','es','pt','de','ja')else 'zh' if tag=='zh-hant'else 'en'
def distance_edition(tag):
    if tag=='zh-hant':
        return 'zh'
    return tag if tag in ('zh','it','es','de','fr','pt') else 'en'

def landing(name,tag):
    base=DATA_LABELS[name][3]
    if name in ('minimum','japan'):return base+path(tag)
    if name=='distance':
        return base+path(distance_edition(tag))
    if name=='lines' and tag in ('zh','it'):return base+tag+'.html'
    if name=='atlas':return HOST+'/'+atlas_lang(tag)+'/rent-atlas'
    if name=='areas':return HOST+'/'+EDITIONS[tag][-1]+'/milan/near-bocconi#zone-rents'
    if name in ('campus','deposit') and tag in ('zh','it','es','fr','ja','pt','de','nl'):return base+tag+'/'
    if name=='grants' and tag in ('zh','it','es','fr','pt','de','nl'):return base+tag+'/'
    if name=='stay' and tag in ('zh','it','ja'):return base+tag+'.html'
    return base
def format_num(tag,number):
    c=Decimal(number)
    v=f'{c:,.2f}' if c%1 else f'{c:,.0f}'
    sep={'de':'.','it':'.','es':'.','nl':'.','pt':'\u00a0','fr':'\u202f','id':'.'}
    if tag in sep:
        v=v.replace(',','|').replace('.',',').replace('|',sep[tag])
    return v
def amount(tag,number,currency):
    money=format_num(tag,number)
    sign='€' if currency=='EUR'else '¥'
    if tag in ('zh','zh-hant') and sign=='¥':return money+(' 日元' if tag=='zh' else ' 日圓')
    if tag=='ja':return money+('ユーロ'if sign=='€'else '円')
    if tag=='ko':return money+('유로'if sign=='€'else '엔')
    if tag in ('fr','pt','de','es','it'):return money+'\u00a0'+sign
    return sign+('\u00a0' if tag=='nl'else '')+money
# Display only. Slugs and original labels in the source and exported row remain unchanged.
DISPLAY={
 'it':{'rome':'Roma','florence':'Firenze','venice':'Venezia','genoa':'Genova','turin':'Torino','naples':'Napoli',
       'padua':'Padova','munich':'Monaco di Baviera','cologne':'Colonia','tokyo':'Tokyo','paris':'Parigi',
       'bruxelles':'Bruxelles','berlin':'Berlino','vienna':'Vienna','lisbon':'Lisbona'},
 'fr':{'milan':'Milan','vienna':'Vienne','venice':'Venise','turin':'Turin','padua':'Padoue','lisbon':'Lisbonne',
       'tokyo':'Tokyo','genoa':'Gênes','barcelona':'Barcelone','hamburg':'Hambourg','seville':'Séville'},
 'es':{'milan':'Milán','rome':'Roma','munich':'Múnich','cologne':'Colonia','tokyo':'Tokio','paris':'París',
       'bruxelles':'Bruselas','berlin':'Berlín','vienna':'Viena','florence':'Florencia','bilbao':'Bilbao'},
 'pt':{'milan':'Milão','rome':'Roma','munich':'Munique','cologne':'Colónia','tokyo':'Tóquio','barcelona':'Barcelona',
       'bruxelles':'Bruxelas','berlin':'Berlim','vienna':'Viena','madrid':'Madrid','seville':'Sevilha'},
 'de':{'milan':'Mailand','rome':'Rom','venice':'Venedig','munich':'München','cologne':'Köln','tokyo':'Tokio',
       'bruxelles':'Brüssel','lisbon':'Lissabon','florence':'Florenz'},
 'nl':{'milan':'Milaan','bruxelles':'Brussel','liege':'Luik','ixelles':'Elsene','uccle':'Ukkel','berlin':'Berlijn',
       'lisbon':'Lissabon','cologne':'Keulen','munich':'München','tokyo':'Tokio','paris':'Parijs','vienna':'Wenen'},
 'ja':{'milan':'ミラノ','rome':'ローマ','munich':'ミュンヘン','cologne':'ケルン','tokyo':'東京','paris':'パリ',
       'bruxelles':'ブリュッセル','berlin':'ベルリン','vienna':'ウィーン','lisbon':'リスボン','madrid':'マドリード',
       'barcelona':'バルセロナ','porto':'ポルト'},
 'ko':{'milan':'밀라노','rome':'로마','munich':'뮌헨','cologne':'쾰른','tokyo':'도쿄','paris':'파리',
       'bruxelles':'브뤼셀','berlin':'베를린','vienna':'빈','lisbon':'리스본','madrid':'마드리드','barcelona':'바르셀로나',
       'porto':'포르투'},
 'zh-hant':{'milan':'米蘭','rome':'羅馬','munich':'慕尼黑','cologne':'科隆','tokyo':'東京','paris':'巴黎',
            'bruxelles':'布魯塞爾','berlin':'柏林','vienna':'維也納','lisbon':'里斯本','madrid':'馬德里',
            'barcelona':'巴塞隆納','porto':'波多'},
 'id':{'milan':'Milan','rome':'Roma','tokyo':'Tokyo','bruxelles':'Brussel','vienna':'Wina','lisbon':'Lisboa'}
}
def area_label(tag,r):
    key=r['area_id']
    original=r['area_label']
    if tag=='zh':return NAMES.get(key,[None,original])[1] if key!='tokyo' else '东京'
    if tag=='en':return NAMES.get(key,[original])[0] if key!='tokyo' else 'Tokyo'
    return DISPLAY.get(tag,{}).get(key,original)
def browse(tag,row):
    area=row['area_id']
    path={'milan':'/explore','paris':'/paris'}.get(area,'/cities/'+area)
    params={'term':'long'}
    if row['country_code']!='JP':
        params['types']='one-bedroom,multi-bedroom' if row['listing_type']=='apartment'else row['listing_type']
    params['lang']=EDITIONS[tag][-1]
    return HOST+path+'?'+urlencode(params)
def atlas():
    with (ROOT/'rent_fit/eur.csv').open(encoding='utf-8',newline='')as f:
        rows=list(csv.DictReader(f))+FROZEN['japan']
    assert len(rows)==267 and sum(int(r['listing_count'])for r in rows)==32527
    assert len({(r['area_id'],r['listing_type']) for r in rows})==267
    areas={}
    values=set()
    for r in rows:
        c,k,u=r['country_code'],r['area_id'],r['listing_type']
        assert c in COUNTRIES and re.fullmatch('[a-z0-9-]+',k) and u in TYPES
        assert c==areas.setdefault(k,c)
        assert r['observed_utc']==OBS and int(r['listing_count'])>=10
        assert r['currency']==('JPY'if c=='JP'else'EUR') and (u!='shared-room'or c=='JP')
        assert 0<Decimal(r['monthly_p25'])<=Decimal(r['monthly_median'])<=Decimal(r['monthly_p75'])
        values.add((k,u))
    assert len(areas)==194 and set(FIRST.values())<=areas.keys()
    assert {r[2:4]for r in EDITIONS.values()}<=values
    return sorted(rows,key=lambda r:(r['country_code'],r['area_label'].casefold(),r['area_id'],TYPES.index(r['listing_type'])))
def create_row(tag,r):
    key=r['area_id'];country=r['country_code']
    q=[Decimal(r['monthly_'+z])for z in ('p25','median','p75')]
    # Draw the middle half on its own scale, bounded by Q1/Q3. On a tie show one point.
    fraction=(Decimal(50) if q[0]==q[-1]else Decimal(100)*(q[1]-q[0])/(q[-1]-q[0]))
    mark=float(fraction.quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
    return dict(country=country,area=key,label=area_label(tag,r),original=r['area_label'],unit=r['listing_type'],
        count=format_num(tag,r['listing_count']),prices=[amount(tag,v,r['currency']) for v in q],mark=mark,
        equal=(q[0]==q[2]),search=browse(tag,r))
def signature(table):
    url=table['url']
    assert (url.startswith(SITE)or url.startswith(HOST+'/rent-atlas-data/'))and url.endswith('.csv')
    if url.startswith(SITE):
        raw=(DOCS/url.removeprefix(SITE)).read_bytes()
        assert sha(raw)==table['sha256'] and len(raw)==table['bytes']
    assert table['rows']>0 and len(table['columns'])==len(set(table['columns']))
def file_rows():
    assert GROUPS.keys()==DATA_LABELS.keys()and len(GROUPS)==14
    seen=set()
    for key,files in GROUPS.items():
        for f in files:
            signature(f)
            assert f['url']not in seen
            seen.add(f['url'])
            yield key,f
    assert len(seen)==29
def source_catalog(tag='en'):
    text=json.loads((HERE/'locales'/f'{tag}.json').read_bytes())
    org=PUBLISHER
    catalog={'@context':'https://schema.org','@type':'DataCatalog','@id':URL+'#catalog',
             'name':text['title'],'description':text['summary'],'url':URL,'publisher':org,
             'inLanguage':language(tag),'dataset':[]}
    for name,files in GROUPS.items():
        date,countries,_,origin,suffix=DATA_LABELS[name]
        heading,description=text['studies'][name]
        item={'@type':'Dataset','@id':origin+suffix,'url':origin,'name':heading,'description':description,
              'creator':org,'isAccessibleForFree':True,'temporalCoverage':date,
              'includedInDataCatalog':{'@id':URL+'#catalog'},
              'spatialCoverage':[{'@type':'Country','name':text['countries'][code],'identifier':code}for code in countries],
              'distribution':[{'@type':'DataDownload','contentUrl':f['url'],'name':f['url'].split('/')[-1],
                'encodingFormat':'text/csv','contentSize':str(f['bytes'])+' bytes','sha256':f['sha256']}for f in files]}
        if name in ('japan','distance'):
            item['identifier']=(origin+'campus-rooms.json' if name=='distance' else origin+suffix)
            item['datePublished']='2026-12-31'
        if name in ('lines','minimum'):item['datePublished']='2026-12-30'
        if name!='areas':item['sameAs']=origin
        if name=='atlas':item['identifier']=SOURCE+'.meta.json'
        catalog['dataset'].append(item)
    return catalog
def file_catalog():
    s=io.StringIO(newline='')
    c=csv.writer(s,lineterminator='\n')
    c.writerow(['study','observation_utc_date','countries','series','landing','table_url','rows_without_header','bytes','sha256','column_names'])
    for key,f in file_rows():
        d,countries,series,landing,_=DATA_LABELS[key]
        c.writerow([key,d,' '.join(countries),series,landing,f['url'],f['rows'],f['bytes'],f['sha256'],' '.join(f['columns'])])
    return s.getvalue()
