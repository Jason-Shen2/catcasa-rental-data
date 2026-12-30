"""Offline publication checks for the dated minimum-stay table, HTML, links and feeds."""
import hashlib, html, json, re, struct
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from collections import Counter
from .build import page
from .model import (SITE,BASE,CSV,DOCS,OUT,URL,FILE,HERE,HASH,MARKETS,EDITIONS,LIMITS,
                     language,message,start,canonical,path,load,areas,figures,direct,examples,target_lang)
# First column is within the budget. Last two columns are revised totals after
# one additional month or the next rent limit. These figures are used in the prose.
EXAMPLES={
 'en':(341,168,322,172),'zh':(1354,1117,1214,1378),'zh-hant':(1726,1190,1405,1629),
 'it':(244,13,22,23),'fr':(234,211,211,233),'es':(802,472,744,645),
 'pt':(99,87,88,152),'de':(180,109,162,122),'ja':(283,252,279,334),
 'nl':(16,0,0,0),'ko':(1050,645,952,752),'id':(801,661,712,1457)
}
class Scan(HTMLParser):
    def __init__(self,raw):
        super().__init__()
        self.tags=Counter()
        self.ids=[]
        self.canonical=[]
        self.alts={}
        self.tools=[]
        self.examples=[]
        self.links=[]
        self.feed(raw)
        self.close()
    def handle_starttag(self,name,attrs):
        attr=dict(attrs)
        assert len(attr)==len(attrs)
        self.tags[name]+=1
        if 'id'in attr:self.ids.append(attr['id'])
        if name=='a':
            self.links.append(attr['href'])
            if attr.get('class')=='examples-link':self.examples.append((attr['href'],attr['hreflang']))
            if attr.get('class')=='map':self.tools.append(attr['href'])
        if name=='link':
            if attr['rel']=='canonical':self.canonical.append(attr['href'])
            if attr.get('hreflang'):
                assert attr['hreflang']not in self.alts
                self.alts[attr['hreflang']]=attr['href']
def verify():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    assert (OUT/FILE).read_bytes()==CSV
    assert set(EXAMPLES)==set(EDITIONS)
    for asset in ('minimum.js','minimum.css'):
        assert (HERE/asset).read_bytes()==(OUT/asset).read_bytes()
    groups=load()
    assert set(r['info']['country_code']for r in groups.values())==set(MARKETS)
    assert (len(groups),sum(x['counts'][-1][0]for x in groups.values()))==(119,29988)
    all_cases=0
    for item in groups.values():
        g=item['counts']
        for i,c in enumerate(g):
            for month in range(1,13):
                f=figures(g,LIMITS[i],month)
                assert f['longer']+f['missing']+f['passed']==f['within']==c[0]
                assert f['sample']==g[-1][0]
                assert f['passed']==c[month]
                assert f['extra_month']==(c[month+1]-c[month] if month<12 else None)
                assert f['next_limit']==(g[i+1][month]-c[month] if i<len(g)-1 else None)
                all_cases+=1
    assert all_cases==19992
    assert sum(x['counts'][-1][5]for x in groups.values())==26008
    news=[e.text for e in ET.parse(DOCS/'studies.xml').findall('{*}entry/{*}id')]
    links=[e.text for e in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    assert len(links)==len(set(links))and len(news)==len(set(news))
    home=(DOCS/'index.html').read_text()
    alts={language(k):canonical(k)for k in EDITIONS}
    alts['x-default']=BASE
    charts=set()
    titles=set()
    summaries=set()
    for tag in EDITIONS:
        t=message(tag)
        url=canonical(tag)
        folder=OUT/path(tag)
        assert links.count(url)==news.count(url)==1
        assert 'href="minimum-stay/'+path(tag)+'"'in home
        assert url in [e.text for e in ET.parse(DOCS/'feeds'/(tag+'.xml')).findall('{*}entry/{*}id')]
        source=(folder/'index.html').read_text()
        assert source==page(tag)
        scan=Scan(source)
        assert scan.tags['h1']==scan.tags['title']==1
        assert scan.tags['tr']==120 and scan.tags['blockquote']==2
        assert scan.tags['form']==scan.tags['iframe']==0
        assert not re.search(r'noindex|undefined|NaN|localhost|127\.0\.0\.1|/Users/|/tmp/',source)
        assert len(scan.ids)==len(set(scan.ids))
        assert scan.canonical==[url]and scan.alts==alts
        assert URL in scan.links and all(v in scan.links for v in alts.values())
        assert all(x[1:]in scan.ids for x in scan.links if x.startswith('#'))
        assert all(x.startswith(('https://','#'))for x in scan.links)
        assert source.count('name="description"')==1
        assert html.escape(t['desc'])in source and html.escape(t['title'])in source
        assert ('<html lang="'+language(tag)+'">')in source
        for name in ['og:image','twitter:image']:
            assert name+'" content="'+url+'minimum.png"'in source
        titles.add(t['title'])
        summaries.add(t['desc'])
        structured=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',source)[1])
        website,tool,table=structured['@graph']
        assert website['url']==url==tool['url']and website['about']['@id']==table['@id']==BASE+'#data'
        assert table['distribution']['contentUrl']==URL and table['distribution']['sha256']==HASH
        assert table['temporalCoverage']=='2026-12-30'
        assert len(table['spatialCoverage'])==7 and len(table['variableMeasured'])==15
        assert not any(k in table for k in ('license','isAccessibleForFree','offers','aggregateRating'))
        image=(folder/'minimum.png').read_bytes()
        assert image[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',image[16:24])==(1200,630)
        charts.add(hashlib.sha256(image).hexdigest())
        entries=areas(tag)
        assert entries.keys()==groups.keys()
        a,b,m,limit=start(tag)
        r=entries[a]
        assert r['typ']==entries[b]['typ']
        f=figures(r['v'],limit,m)
        assert (f['within'],f['passed'],f['passed']+f['extra_month'],f['passed']+f['next_limit'])==EXAMPLES[tag]
        assert scan.examples==[(examples(tag,entries[k]['city'],entries[k]['typ'],limit,m),language(target_lang(tag,entries[k]['city'])))for k in (a,b)]
        assert scan.tools==[direct(tag,entries[k]['city'],entries[k]['typ'],limit)for k in (a,b)]
        for k,v in entries.items():
            assert k!=v['peer']and entries[v['peer']]['typ']==v['typ']
    assert len(charts)==len(titles)==len(summaries)==12
    assert groups['bruxelles.studio']['counts'][LIMITS.index(1600)]==[16]+[0]*8+[16]*4+[0]
    assert sum(x['counts'][-1][0]for x in groups.values()if x['info']['listing_type']=='room')==19992
    return dict(editions=len(titles),uniqueCharts=len(charts),ads=29988,areas=90,groups=119,months=12,
                monthlyLimits=len(LIMITS),csvLinesWithoutHeader=1666,checkedCombinations=all_cases,
                fingerprint=HASH,mainFeed=len(news),sitemap=len(links))
if __name__=='__main__':print(json.dumps(verify(),indent=2))
