"""Audit the shipped assets independently. Read the 7,590-row CSV without regenerating it."""
from csv import DictReader
from hashlib import sha256
from html.parser import HTMLParser
import itertools
import json
from pathlib import Path
from struct import unpack
import xml.etree.ElementTree as ET
import build

DOCS=build.OUT.parent
raw=json.loads((build.HERE/'counts.json').read_bytes())

class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.nodes=[]
        self.rows=[]
        self.script=None
        self.objects={}
        self.ids=set()
    def handle_starttag(self,tag,pairs):
        attrs=dict(pairs)
        assert len(attrs)==len(pairs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids
            self.ids.add(attrs['id'])
        self.nodes.append((tag,attrs))
        if tag=='tr' and 'data-code' in attrs: self.rows.append(attrs['data-code'])
        if tag=='script' and attrs.get('type'): self.script=attrs['type']
    def handle_data(self,s):
        if self.script: self.objects[self.script]=json.loads(s)
    def handle_endtag(self,tag):
        if tag=='script': self.script=None
    def items(self,tag):
        return [v for t,v in self.nodes if t==tag]

def run():
    build.check()
    assert (build.OUT/build.CSV).read_bytes()==build.export_csv().encode()
    line={x['code']:i for i,x in enumerate(raw['roster'])}
    def num(x):return int(x) if x else None
    seen=set()
    with (build.OUT/build.CSV).open(encoding='utf8',newline='') as f:
        for row in DictReader(f):
            assert row['observed_utc']==raw['at'] and len(row)==16
            m,w=num(row['max_yen']),num(row['walk_minutes'])
            i,j=line[row['a_code']],line[row['b_code']]
            assert i<j
            assert (m,w,i,j) not in seen
            seen.add((m,w,i,j))
            assert row['a_name']==raw['roster'][i]['name'] and row['b_name']==raw['roster'][j]['name']
            s=next(x for x in raw['scenarios'] if x['max']==m and x['walk']==w)
            assert [int(row[k]) for k in ('area_ads','with_station','covered_by_23')]==[s['all'],s['accessKnown'],s['represented']]
            a,b,u,v,z,t=(int(row[k]) for k in ('ads_a','ads_b','only_a','both','only_b','union'))
            assert a==u+v==s['counts'][i][i] and b==v+z==s['counts'][j][j]
            assert v==s['counts'][i][j] and t==u+v+z==a+z==b+u
    assert len(seen)==7590
    for limits in [raw['walks'],raw['prices']]:
        walk=limits==raw['walks']
        for ln,hi in zip(limits,limits[1:]):
            for other in raw['prices' if walk else 'walks']:
                a,b=[build.SCENARIOS[(other,x) if walk else (x,other)] for x in [ln,hi]]
                for k in ('all','accessKnown','represented'):assert a[k]<=b[k]
                for i,j in itertools.combinations_with_replacement(range(23),2):
                    assert a['counts'][i][j]<=b['counts'][i][j]
                    def union(s):
                        c=s['counts']
                        return c[i][i]+c[j][j]-c[i][j]
                    assert union(a)<=union(b)
    urls=[build.canonical(i) for i in range(3)]
    sitemap=[e.text for e in ET.parse(DOCS/'sitemap.xml').findall('.//{*}loc')]
    feed=ET.parse(DOCS/'studies.xml')
    ids=[e.text for e in feed.findall('./{*}entry/{*}id')]
    assert len(sitemap)==len(set(sitemap))
    for idx,sub in enumerate(build.SLUGS):
        url=urls[idx]
        assert sitemap.count(url)==ids.count(url)==1
        page=build.OUT/sub/'index.html'
        html=page.read_text(encoding='utf8')
        assert html==build.build(idx)
        p=Reader()
        p.feed(html)
        assert len(p.items('h1'))==1 and p.items('html')[0]['lang']==build.LANGS[idx]
        assert p.rows[0]=='Y' and len(p.rows)==23 and set(p.rows)==set(line)
        assert p.objects['application/json']['cases']==raw['scenarios']
        ds=p.objects['application/ld+json']
        assert ds['identifier']==build.BASE+'#data' and ds['url']==url
        assert ds['distribution'][0]['contentUrl']==build.BASE+build.CSV
        assert [e['href'] for e in p.items('link') if e['rel']=='canonical']==[url]
        assert [e['href'] for e in p.items('link') if 'hreflang' in e]==urls+[urls[0]]
        image=build.OUT/ds['image'].rsplit('/',1)[1]
        assert image.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
        assert unpack('>II',image.read_bytes()[16:24])==(1200,630)
        assert 'noindex' not in html.lower() and 'undefined' not in html
        for e in p.items('a')+p.items('link')+p.items('script'):
            target=e.get('href',e.get('src',''))
            if target.startswith('#'):assert target[1:] in p.ids
            elif target and not target.startswith('https://'):assert (page.parent/target).is_file()
        assert all(e['for'] in p.ids for e in p.items('label'))
    print(json.dumps({'triples':len(seen),'pages':len(urls),'data_sha256':build.SHA,
        'csv_sha256':sha256((build.OUT/build.CSV).read_bytes()).hexdigest(),'sitemap':len(sitemap),
        'atom_entries':len(ids),'controls':len(raw['controls'])}))

if __name__=='__main__':run()
