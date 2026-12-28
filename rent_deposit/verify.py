"""Independent replay of the published summaries, coverage, examples, links and JSON-LD, with no network."""
from collections import defaultdict
from decimal import Decimal as D
import csv, json, re, struct
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin, parse_qs
from xml.etree import ElementTree as ET
HERE=Path(__file__).parent.resolve()
ROOT=HERE.parent/'docs'
OUT=ROOT/'rent-deposit'
SITE='https://jason-shen2.github.io/catcasa-rental-data/'
BASE=SITE+'rent-deposit/'


class Index(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.ids=set()
        self.a=set()
        self.tags={}
        self.alt={}
        self.canonical=[]
        self.feed(path.read_text())
    def handle_starttag(self,tag,attrs):
        t=dict(attrs)
        if 'id' in t:
            assert t['id'] not in self.ids
            self.ids.add(t['id'])
        if tag=='a':self.a.add(t['href'])
        if tag=='link':
            if t.get('rel')=='canonical':self.canonical.append(t['href'])
            if 'hreflang' in t:self.alt[t['hreflang']]=t['href']
        if tag=='meta' and 'content'in t:self.tags[t.get('name',t.get('property'))]=t['content']


def validate():
    data=list(csv.DictReader((OUT/'pairs.csv').open()))
    counts=list(csv.DictReader((OUT/'coverage.csv').open()))
    assert len(data)==101 and len({r['area_id'] for r in data})==78 and len(counts)==7
    assert len(set((i['area_id'],i['type'])for i in data))==101
    assert set(r['type']for r in data)=={'room','studio','apartment'}
    assert len(data[0])==18 and len(counts[0])==7
    assert all(not re.search(r'^[\t\n\r=+\-@]',v) for r in data+counts for v in r.values())
    n=0
    caps={}
    active=defaultdict(set)
    for r in data:
        total=int(r['matched'])
        n+=total
        assert r['observed_utc']=='2026-12-28T15:41:35.520Z'
        assert total>=30 and total>=.8*int(r['listed'])
        assert D(r['pair_q1'])<=D(r['pair_mid'])<=D(r['pair_q3'])
        assert D(r['pair_mid'])>=max(D(r['rent_mid']),D(r['deposit_mid']))
        active[r['country']].add(r['area_id'])
        if r['above_one']!='':
            above=int(r['above_one'])
            assert above in (0,total)or min(above,total-above)>=10
        if r['cap']:
            m=D(r['cap'])
            assert m%100==0 and m-100<D(r['rent_mid'])<=m
            passed=int(r['within_rent'])
            both=int(r['within_both'])
            assert min(total-passed,passed-both,both)>=10
            caps[r['area_id'],r['type']]=(int(m),passed,both)
        else:assert r['within_rent']==r['within_both']==''
    assert n==27376 and len(caps)==31
    assert sum(int(i['listed']) for i in data)==27955
    assert sum(i['above_one']!='' for i in data)==76
    assert sum(i['pair_mid']!=i['all_pairs_mid']for i in data)==9
    assert sum(int(i['concentrated'])for i in data)==2
    assert sum(int(r['all_long']) for r in counts)==35091
    for r in counts:
        local=[i for i in data if i['country']==r['country']]
        assert int(r['published_groups'])==len(local)>0
        for key in ('matched','listed'):assert int(r[key+'_in_groups'])==sum(int(i[key]) for i in local)
    # Recompute every scenario independently from the example, in whole euros.
    expected={'en':(800,1357,685,1900,-300,0),'it':(700,268,37,1760,-360,0),
        'es':(700,1717,1496,1530,-130,0),'pt-PT':(500,98,85,975,25,0),
        'fr':(600,146,54,1500,-300,0),'de':(700,366,37,1035,365,640),
        'nl':(500,802,735,1050,-50,0),'zh-Hans':(800,1004,815,1690,-90,0),'ja':(1100,168,123,2330,-130,0)}
    profiles=json.loads((HERE/'profiles.json').read_text())
    sm=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')]
    atom={e.findtext('{*}id'):e for e in ET.parse(ROOT/'studies.xml').findall('{*}entry')}
    hrefs={p['lang']:BASE+(p['slug']+'/' if p['slug']else'')for p in profiles}
    assert len(hrefs)==len(profiles)==9 and set(hrefs)==set(expected)
    hreflangs={**hrefs,'x-default':BASE}
    home={urljoin(SITE,a)for a in Index(ROOT/'index.html').a}
    assert all(len(set(hrefs.values())&set(x))==9 for x in (sm,atom,home))
    assert len(sm)==len(set(sm))
    external=set()
    local_links=set()
    for p in profiles:
        code=p['lang']
        amt,a,b,due,balance,rest=expected[code]
        assert caps[p['id'],'room']==(amt,a,b)
        rent,d,first,fees,cash=p['sample']
        assert (rent+first+fees,cash-rent-first-fees,d-first)==(due,balance,rest)
        file=OUT/p['slug']/'index.html'
        raw=file.read_text()
        src=hrefs[code]
        html=Index(file)
        assert html.alt==hreflangs and html.canonical==[src]
        assert html.tags['og:url']==src
        assert 'noindex' not in html.tags.get('robots','')
        assert atom[src].findtext('{*}summary')==html.tags['description']
        assert '<html lang="'+code+'">'in raw and raw.count('<h1 ')==1
        assert 'undefined' not in raw and 'NaN' not in raw
        assert raw.count('id="limits-')==31 and raw.count('id="area=')==101
        assert raw.count('<li id="check-')==11
        assert raw.count('id="v-')==5
        assert html.tags['og:image']==BASE+'limits-'+p['id']+'.png'
        image=OUT/('limits-'+p['id']+'.png')
        content=image.read_bytes()
        assert content[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',content[16:24])==(1200,630)
        org,page,ds=json.loads(re.search('<script type="application/ld\\+json">(.+?)</script>',raw).group(1))['@graph']
        assert org['name']=='CatCasa' and page['mainEntity']['@id']==ds['@id']==BASE+'pairs.csv#2026-12-28'
        assert page['url']==src and ds['temporalCoverage']=='2026-12-28' and len(ds['spatialCoverage'])==7
        assert len(ds['distribution'])==2
        for f in ds['distribution']:
            path=f['contentUrl'].split(BASE)[1]
            assert path in ['pairs.csv','coverage.csv']
            assert (OUT/path).read_bytes()==(HERE/path).read_bytes()
            assert f['sha256']==sha256((OUT/path).read_bytes()).hexdigest()
        for href in html.a:
            url=urljoin(src,href)
            assert url.startswith('https://')
            u=urlsplit(url)
            if url.startswith(SITE):
                file=ROOT/u.path.split('/catcasa-rental-data/',1)[1]
                if u.path.endswith('/'):file/='index.html'
                assert file.is_file(),file
                if u.fragment:assert u.fragment in html.ids,(url,u.fragment)
                local_links.add(u.path)
            else:
                external.add(url)
        for asset in ('cash.js','cash.css'):
            assert (OUT/asset).read_bytes()==(HERE/asset).read_bytes()
            assert asset+'?v='+sha256((OUT/asset).read_bytes()).hexdigest()[:12] in raw
    assert len(set(hrefs.values()))==9
    assert sum(any(link in f.read_text() for link in hrefs.values())for f in (ROOT/'erasmus-rent').rglob('index.html'))==8
    return dict(ads=n,areas=len(set(i['area_id']for i in data)),groups=len(data),tests=len(caps),editions=len(hrefs),
        sitemap=len(sm),feed=len(atom),asset_pairs=2,conditions_verified=9,home_links=len(local_links),
        outgoing=len(external),from_erasmus=8,figure_count=9,tables=2)
if __name__=='__main__':print(json.dumps(validate(),indent=2))
