"""Independent Decimal replay of the published CSV tables, sample membership, semantic links and default calculations."""
from collections import Counter
from csv import DictReader
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
from urllib.parse import parse_qsl, urlsplit, urljoin
from xml.etree import ElementTree as XML

HERE=Path(__file__).resolve().parent
DOCS=HERE.parent/'docs'
OUT=DOCS/'erasmus-rent'
HOME='https://jason-shen2.github.io/catcasa-rental-data/'
BASE=HOME+'erasmus-rent/'
D0=D('0.01')
RULES={
    # country, higher / lower study rates, case days, eligible area counts and example outcome
    'leuven': ('BE',419,369,150,149,22,22,'1317.50'),
    'lille':  ('FR',292,225, 90, 84, 0, 0,'2800.00'),
    'utrecht':('NL',390,330,112,154, 9, 1,'2219.00'),
    'wien':   ('AT',520,470,115,154,63,15,'1306.67'),
    'bologna':('IT',400,350,150,128,20,20,'1100.00'),
    'ehu':    ('ES',350,300,120,124, 1, 0,'1200.00'),
    'lisboa': ('PT',500,450, 90,144,55, 1,'1025.00'),
    'fu':     ('DE',600,540, 90,141,89, 5,'880.00'),
}
SAMPLE=HERE.parent/'rent_fit'/'eur.csv'
def table(f):
    with f.open(encoding='utf8',newline='') as fp:return list(DictReader(fp))

def cents(n):
    return str(n.quantize(D0,rounding=ROUND_HALF_UP))

class Page(HTMLParser):
    def __init__(self,content):
        super().__init__()
        self.links=[];self.alternates={};self.canon=[];self.h1=0;self.ids=set();self.lang=None
        self.ld=[];self.scripts=[];self.key=None;self.card=None;self.alltext=[]
        self.feed(content)
    def handle_starttag(self,t,a):
        a=dict(a)
        if 'id' in a:
            assert a['id'] not in self.ids;self.ids.add(a['id'])
        if t=='html':self.lang=a['lang']
        if t=='h1':self.h1+=1
        if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
        if t=='link' and 'hreflang' in a:self.alternates[a['hreflang']]=a['href']
        if t=='meta' and a.get('name')=='robots':assert not any(w in a['content'].lower() for w in ['none','noindex'])
        if t=='meta' and a.get('property')=='og:image':self.card=a['content']
        if t=='script':
            self.key=a.get('type','')
            if a.get('src'):self.scripts.append(a['src'])
        if t=='a':self.links.append(a['href'])
    def handle_data(self,data):
        if self.key=='application/ld+json':self.ld.append(json.loads(data))
        if self.key is None:self.alltext.append(data)
    def handle_endtag(self,t):
        if t=='script':self.key=None

def check():
    assert sha256(SAMPLE.read_bytes()).hexdigest()=='4bc58f2f261371fe0e6300827dbd0e52b27319b6f9fe6fce750529a3fe8216ca'
    raw=table(SAMPLE)
    index={(x['area_id'],x['listing_type']):x for x in raw}
    assert len(index)==len(raw)==265 and len({a for a,t in index})==193
    assert sum(int(x['listing_count']) for x in raw)==32433
    assert sum(int(x['listing_count']) for x in raw if x['listing_type']=='room')==21239
    assert all(x['currency']=='EUR' and int(x['listing_count'])>=10 for x in raw)
    profiles=table(OUT/'profiles.csv'); cases=table(OUT/'examples.csv'); matrix=table(OUT/'comparisons.csv')
    assert len(cases)==len(profiles)==8 and len(matrix)==1855
    assert all(not s.startswith(('=','-','+','@','\t','\n')) or name=='rent_minus_grant_EUR'
               for row in profiles+cases+matrix for name,s in row.items())
    counts=Counter();crossed={};positive=set()
    for row in matrix:
        code=row['profile'];key=(row['area_id'],row['type'])
        x=index[key];country=x['country_code']
        home,high,low,days,_,_,_,_=RULES[code]
        assert country==row['destination'] and home!=country
        rate=low if country in ('PT','ES') else high
        rent=D(x['monthly_median'])
        grant=D(days*rate)/30
        assert row['observed_utc']==x['observed_utc']
        assert row['monthly_rate_EUR']==cents(D(rate)) and int(row['funded_days'])==days
        assert row['listing_count']==x['listing_count'] and row['area_label']==x['area_label']
        for field in ('monthly_p25','monthly_median','monthly_p75'):
            assert row[field+'_EUR']==cents(D(x[field]))
        assert row['rent_payments']=='5' and row['rent_total_EUR']==cents(rent*5)
        assert row['model_grant_EUR']==cents(grant) and row['rent_minus_grant_EUR']==cents(rent*5-grant)
        assert row['scenario'].split('#')[0]==BASE
        assert parse_qsl(urlsplit(row['scenario']).fragment)==[('from',code),('area',key[0]),('unit',key[1]),('rent','5')]
        assert (code,key) not in crossed
        crossed[code,key]=row
        if key[1]=='room':
            counts[code,0]+=1;counts[code,1]+=int(rent<=rate);counts[code,2]+=int(rent*5<=grant)
            if code=='utrecht' and rent*5<=grant:positive.add(key[0])
    assert positive=={'jerez-de-la-frontera'}
    assert set(crossed)=={(code,k) for code in RULES for k,x in index.items() if x['country_code']!=RULES[code][0]}
    for p in profiles:
        c=p['profile']
        h,a,b,d,n,m,t,_=RULES[c]
        assert h==p['home_country'] and p['study_year']=='2026/27' and int(p['funded_days'])==d
        assert {i:p[i+'_EUR'] for i in ['AT','BE','DE','ES','FR','IT','PT']}=={
          i:('' if i==h else str(b if i in ('ES','PT') else a)) for i in ['AT','BE','DE','ES','FR','IT','PT']}
        assert (n,m,t)==tuple(counts[c,i] for i in range(3))
        assert (n,m,t)==tuple(int(p[k]) for k in ['room_areas','one_rate_meets_one_room_median','grant_meets_five_room_medians'])
    sitemap=[v.text for v in XML.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    feed=[v.text for v in XML.parse(DOCS/'studies.xml').findall('{*}entry/{*}id')]
    root=Page((DOCS/'index.html').read_text(encoding='utf8'))
    intro={urljoin(HOME,a) for a in root.links}
    languages={x['language']:x['edition'] for x in cases}
    assert len(languages)==8
    languages['x-default']=BASE
    illustrations=json.loads((HERE/'copy.json').read_bytes())
    for ex in cases:
        c=ex['profile']
        ref=crossed[c,(ex['area_id'],ex['type'])]
        assert ex['rent_minus_grant_EUR']==RULES[c][-1]
        assert all(ref[key]==ex[key] for key in set(ref)&set(ex))
        url=ex['edition'];loc=OUT/url[len(BASE):]/'index.html'
        assert url in intro and sitemap.count(url)==feed.count(url)==1
        page=Page(loc.read_text(encoding='utf8'))
        assert page.lang==ex['language'] and page.h1==1
        assert page.canon==[url] and page.alternates==languages
        assert len(page.scripts)==1 and urljoin(url,page.scripts[0])==BASE+'study.js?v=rent1'
        ui=illustrations[page.lang]
        plain='\n'.join(page.alltext)
        for field in ('h1','intro','detail','ask','method','math','caveat'):
            assert ui[field] in plain,field
        assert all(rule in plain for rule in ui['rules'].values())
        assert all(e['rate_source'] in page.links and (not e['context'] or e['context'] in page.links) for e in cases)
        assert len(page.ld)==1
        graph=page.ld[0]['@graph']
        assert [g['@type'] for g in graph]==['WebPage','WebApplication','Dataset']
        assert graph[0]['url']==url and graph[0]['inLanguage']==page.lang
        assert graph[2]['@id']==BASE+'#samples-2026-12-26'
        for f in graph[2]['distribution']:
            assert f['contentUrl'].startswith(BASE) and (OUT / f['contentUrl'].split('/')[-1]).is_file()
        assert page.card==BASE+'case-'+c+'.png'
        image=(OUT / ('case-'+c+'.png')).read_bytes()
        assert image.startswith(b'\x89PNG') and struct.unpack('>II',image[16:24])==(1200,630)
    assert sum(1 for path in (DOCS/'term-budget').rglob('index.html') if BASE in path.read_text())==12
    # Arithmetic quoted in the editorial introductions.
    assert D('682.5')*6-419*5==2000
    assert 225*2==450 and D('0.70')*675==D('472.50')
    assert 390*5-390*112//30==494 and index['jerez-de-la-frontera','room']['listing_count']=='25'
    assert D(index['jerez-de-la-frontera','room']['monthly_median'])==245
    assert (D(index['bologna','room']['monthly_p75'])-D(index['bologna','room']['monthly_p25']))*5==675
    assert D(index['lisbon','studio']['monthly_median'])*5-350*5==4000 and index['lisbon','studio']['listing_count']=='136'
    assert D(index['lille','room']['monthly_median'])*6-350*4==1720
    assert D(index['valencia','room']['monthly_median'])*5-450*5==125
    assert [D(index['porto','room'][field]) for field in ['monthly_p25','monthly_p75']]==[475,575]
    return {'editions':len(cases),'matrix':len(crossed),'groups':len(index),'profiles':len(profiles),
            'atlas':len({k[0] for k in index}),'room_only':sum(k[1]=='room' for k in index),
            'groups_over_one_and_five':{c:[counts[c,j] for j in range(3)] for c in RULES},
            'sitemap':len(sitemap),'feed':len(feed),'full_uu_coverage':sorted(positive)}

if __name__=='__main__':
    print(json.dumps(check(),indent=2))
