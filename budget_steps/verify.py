"""Recompute every cumulative row and every possible two-cap question. No network or dependencies."""
import re,json,csv,hashlib,struct,zlib,io
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from urllib.parse import urljoin,urlsplit,parse_qs
from collections import defaultdict
from .model import *
from .build import page,alt
class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.nodes=defaultdict(list)
        self.ids=set()
        self.visible=True
        self.content=[]
        self.scripts=[]
    def handle_starttag(self,tag,attrs):
        node=dict(attrs)
        assert len(attrs)==len(node)
        if 'id'in node:
            assert node['id'] and node['id'] not in self.ids
            self.ids.add(node['id'])
        assert not any(n.startswith('on')for n in node)
        self.nodes[tag].append(node)
        if tag in ('script','style'):self.visible=False
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.visible=True
    def handle_data(self,s):
        if self.visible:self.content.append(s)
        elif s.strip():self.scripts.append(json.loads(s))
def inputs():
    return json.loads((HERE/'bins.json').read_bytes())
def independent():
    raw=inputs()
    data=(out/'counts.csv').read_bytes()
    assert data==steps()
    values=list(csv.DictReader(io.StringIO(data.decode())))
    assert len(values)==1938
    by_area=defaultdict(dict)
    for r in values:
        k=r['area_id'];m=int(r['monthly_ceiling_inclusive'])
        assert r['observed_utc']=='2027-01-01T11:53:53Z'
        assert r['country']==raw[k]['cc'] and r['currency']==('JPY'if raw[k]['cc']=='JP'else'EUR')
        assert m not in by_area[k]
        by_area[k][m]=r
        assert not any(x.startswith(('=','+','-','@','\t','\r')) for x in r.values())
    assert by_area.keys()==raw.keys()
    pairs,groups,ads=0,0,0
    for k,item in raw.items():
        japan=item['cc']=='JP'
        vals=item['bins']
        total=sum(n for seq in vals.values() for n in seq)
        assert total>=30
        ads+=total
        qs=list(by_area[k])
        assert qs==list(range(30000,130001,10000)if japan else range(300,2001,100))
        active=['room','shared-room','furnished']if japan else['room','apartment','studio']
        simple=lambda typ,j:sum(vals.get(typ,[])[:j+1])
        for i,cap in enumerate(qs):
            r=by_area[k][cap]
            assert int(r['all_at_any_price'])==total
            assert int(r['all'])==sum(simple(g,i)for g in active)
            for g in ['room','apartment','studio','shared-room','furnished']:
                key=g.replace('-','_')
                assert r[key]==(str(simple(g,i)) if g in active else '')
            for g in [*active,'all']:
                series=[sum(simple(a,j)for a in active)if g=='all'else simple(g,j) for j in range(len(qs))]
                for j in range(i+1,len(qs)):
                    pairs+=1
                    x=measure(k,cap,qs[j],g)
                    assert x['first']==series[i] and x['second']==series[j] and x['delta'][g]==series[j]-series[i]
                    nxt=next((p for p in range(j+1,len(qs)) if series[p]!=series[j]),None)
                    assert (x['next'],x['gain'])==((qs[nxt],series[nxt]-series[j]) if nxt is not None else (None,0))
        groups+=len(vals)
    assert ads==32890 and pairs==(104*153+6*55)*4
    return dict(rows=len(values),areas=len(raw),comparisons=pairs,groups=groups,listings=ads)
def check():
    assert __debug__
    stats=independent()
    assert summary()=={
        'EUR':dict(areas=104,ads=31376,areasWithRooms=101,more=937,moreWithRooms=919,pairs=1768,sameRooms=423,sameWithRooms=405),
        'JPY':dict(areas=6,ads=1514,areasWithRooms=5,more=36,moreWithRooms=30,pairs=60,sameRooms=27,sameWithRooms=21)}
    samples={'en':(191,201,187,188),'zh':(125,322,72,73),'ja':(322,712,73,73),'it':(1778,2085,1678,1824),
        'es':(1732,2317,1726,2287),'de':(15,18,15,15),'fr':(15,57,15,54),'pt':(191,201,187,188),
        'nl':(33,43,21,21),'ko':(28,66,8,8),'zh-hant':(366,480,366,478),'id':(879,1972,879,1972)}
    assert set(samples)==set(tags)
    destinations=[]
    editions={language(x):origin(x)for x in tags}
    editions['x-default']=base
    counts=set()
    urls=[e.findtext('{*}loc') for e in ET.parse(DOCS/'sitemap.xml').getroot()]
    assert len(urls)==len(set(urls))
    feed=[e.findtext('{*}id')for e in ET.parse(DOCS/'studies.xml').getroot().findall('{*}entry')]
    for t in tags:
        k,a,b=features[t]
        ex=measure(k,a,b)
        assert tuple(ex[z]for z in ('old','new','first','second'))==samples[t]
        if t=='de':assert ex['next']==1100 and ex['gain']==1
        lang=language(t)
        html=sound(t).read_text()
        assert page(t)==html and not re.search(r'\b(undefined|NaN|Infinity)\b|<iframe|<form(?:\s|>)',html)
        audit=Audit();audit.feed(html);audit.close()
        nodes=audit.nodes
        assert nodes['html']==[{'lang':lang}]
        assert len(nodes['title'])==len(nodes['h1'])==len(nodes['main'])==1
        assert len(nodes['table'])==9
        assert set(z['data-key']for z in nodes['span']if 'data-key'in z)==places.keys()
        assert {z['hreflang']:z['href']for z in nodes['link']if 'hreflang'in z}==editions
        assert [z['href']for z in nodes['link']if z['rel']=='canonical']==[origin(t)]
        assert [z['src']for z in nodes['script']if 'src'in z]==[prefix(t)+'compare.js']
        assert len(audit.scripts)==2 and audit.scripts[-1]['series']==places
        graph=audit.scripts[0]['@graph']
        assert [v['@type']for v in graph]==['WebPage','Article','Dataset','WebApplication']
        assert graph[0]['url']==origin(t) and graph[1]['headline']==text(t)['title']
        counts.add(json.dumps(graph[2],sort_keys=True))
        assert graph[2]['distribution'][0]['contentUrl']==base+'counts.csv'
        assert graph[3]['url']==origin(t)+'#compare'
        assert audit.scripts[-1]['labels']==text(t) and text(t).keys()==text('en').keys()
        body=' '.join(audit.content)
        assert all(z in body for z in [text(t)['title'],text(t)['intro'],text(t)['source'],text(t)['japan'],text(t)['europe'],text(t)['detail']])
        assert not re.search(r'(?i)(?:^| )noindex',html)
        for n in nodes['a']:
            u=urljoin(origin(t),n['href'])
            assert u.startswith(('https://catcasa.io/','https://github.com/Jason-Shen2/catcasa-rental-data/',SITE))
            if u.startswith(SITE):
                p=urlsplit(u)
                file=DOCS / p.path.removeprefix(urlsplit(SITE).path)
                if file.is_dir():file=file/'index.html'
                assert file.is_file(),file
                if p.fragment:assert file==sound(t)and p.fragment in audit.ids
            if n.get('id')in ('find','any'):
                mode='room'if n['id']=='find'else 'all'
                assert u==search(k,b,mode,t)
                destinations.append(u)
        assert urls.count(origin(t))==feed.count(origin(t))==1
        localfeed=ET.parse(DOCS/'feeds'/(t+'.xml')).getroot()
        assert [e.findtext('{*}id')for e in localfeed.findall('{*}entry')].count(origin(t))==1
        metadata={z.get('property',z.get('name')):z.get('content')for z in nodes['meta']}
        assert metadata['description']==text(t)['intro']
        assert metadata['og:image']==base+asset(t)and metadata['og:url']==origin(t)and metadata['og:image:alt']==alt(t)
        png=(out/asset(t)).read_bytes()
        assert png[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',png[16:24])==(1200,630)
        i=8
        while i<len(png):
            size=struct.unpack('>I',png[i:i+4])[0];payload=png[i+4:i+8+size]
            assert zlib.crc32(payload)==struct.unpack('>I',png[i+8+size:i+12+size])[0]
            i+=size+12
        assert i==len(png)
    assert len(counts)==1 and len(destinations)==24 and len(tags)==12
    for f in ('compare.css','compare.js'):assert (out/f).read_bytes()==(HERE/f).read_bytes()
    assert not re.search(r'fetch\(|XMLHttpRequest|localStorage|sessionStorage|\.cookie|beacon|innerHTML', (out/'compare.js').read_text(),re.I)
    stats.update(sitemap=len(urls),articles=len(feed),locales=len(tags),liveLinks=len(destinations),datasets=len(counts))
    return stats
if __name__=='__main__':print(json.dumps(check(),indent=2))
