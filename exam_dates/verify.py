"""Independent, network-free checks on all rendered editions."""
from pathlib import Path
from xml.etree import ElementTree
from html.parser import HTMLParser
from datetime import date, timedelta
from urllib.parse import urljoin
import csv, struct, json, re, hashlib
from .model import BASE, DOCS, OUT
from .build import page

class Parse(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags=[]
        self.ids=set()
        self.content=''
        self.schema=''
        self.script=False
    def handle_starttag(self,name,items):
        props=dict(items)
        if 'id'in props:
            assert props['id']not in self.ids
            self.ids.add(props['id'])
        self.tags.append((name,props))
        if name=='script': self.script=props.get('type')=='application/ld+json'
    def handle_data(self,s):
        if self.script:self.schema+=s
        self.content+=s
    def handle_endtag(self,tag):
        if tag=='script':self.script=False

def main():
    links=lambda f,n:[t.text for t in ElementTree.parse(DOCS/f).findall(n)]
    sitemap=links('sitemap.xml','{*}url/{*}loc')
    feed=links('studies.xml','{*}entry/{*}id')
    home=(DOCS/'index.html').read_text(encoding='utf8')
    csvfile=OUT/'calendar.csv'
    with csvfile.open(newline='',encoding='utf8')as f: rows=list(csv.DictReader(f))
    assert len(rows)==len(set(x['source']for x in rows))==24
    assert len({x['country']for x in rows})==8
    assert [r['checked'] for r in rows]==['2026-12-29']*16+['2027-01-01']*8
    assert {r['id']:int(r['nights']) for r in rows[16:]} == {
        'alicante':25,'valencia':21,'modena':77,'aix-en-provence':28,
        'aveiro':14,'dresden':21,'leuven':35,'yokohama':10,
    }
    sizes={}
    for r in rows:
        days=[date.fromisoformat(r[k])for k in ('teaching_end','checkout_after_teaching','exam_start','exam_end','checkout_after_exams')]
        assert days==sorted(days) and days[0]+timedelta(days=1)==days[1] and days[3]+timedelta(days=1)==days[4]
        assert days[4]-days[1]==timedelta(days=int(r['nights']))
        assert r['source'].startswith('https://')
    paths=[p for p in sorted(OUT.glob('**/index.html'))]
    urls={BASE+(p.parent.name+'/'if p.parent!=OUT else'')for p in paths}
    assert len(urls)==12
    langs,meta,titles,homes=set(),set(),set(),set()
    for file in paths:
        suffix=file.parent.name+'/'if file.parent!=OUT else ''
        tag=suffix.strip('/')or'en'
        expected=BASE+suffix
        assert home.count('href="exam-rent/'+suffix+'"')>=1
        assert sitemap.count(expected)==feed.count(expected)==1
        library=(DOCS/'rent-library'/suffix/'index.html').read_text()
        assert 'href="'+expected+'"'in library
        s=file.read_text(encoding='utf8')
        assert s==page(tag)
        p=Parse()
        p.feed(s)
        tags=lambda name:[a for n,a in p.tags if n==name]
        lang=tags('html')[0]['lang']
        assert lang not in langs and len(tags('h1'))==1
        langs.add(lang)
        assert len(tags('tr'))==len(rows)+1
        assert csvfile.name in s and hashlib.sha256(csvfile.read_bytes()).hexdigest()in s
        m={a.get('name',a.get('property')):a.get('content')for a in tags('meta')}
        assert m['og:url']==expected and m['og:image']==expected+'calendar.png'
        assert m['twitter:image']==m['og:image']and m['og:image:alt']
        assert 'noindex' not in s.lower()
        assert len(tags('title'))==1
        assert re.findall('<title>(.*?)</title>',s)
        titles.add(re.search('<title>(.*?)</title>',s)[1])
        meta.add(m['description'])
        assert [a['href']for a in tags('link')if a['rel']=='canonical']==[expected]
        alternates={a['hreflang']:a['href']for a in tags('link')if 'hreflang'in a}
        assert alternates['x-default']==BASE and len(alternates)==13 and set(alternates.values())==urls
        anchors={urljoin(expected,a['href'])for a in tags('a')}
        assert urls<=anchors and {x['source']for x in rows}<=anchors
        city_links={u for u in anchors if u.startswith('https://catcasa.io/')}
        assert len(city_links)==24
        homes|=city_links
        assert all(a['href'][1:]in p.ids for a in tags('a')if a['href'].startswith('#'))
        g=json.loads(p.schema)['@graph']
        assert len(g)==3
        dataset=next(x for x in g if x['@type']=='Dataset')
        assert dataset['isBasedOn']==[x['source']for x in rows]
        assert dataset['distribution']['contentUrl']==BASE+'calendar.csv'
        assert dataset['@id']==BASE+'#calendar-data'
        assert dataset['datePublished']=='2026-12-29'
        assert dataset['dateModified']==dataset['version']=='2027-01-01'
        assert all(expected+'#row-'+r['id'] in anchors for r in rows)
        cover=(file.parent/'calendar.png').read_bytes()
        assert cover[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',cover[16:24])==(1200,630)
        sizes[tag]=len(cover)
    assert len(langs)==len(titles)==len(meta)==12
    assert len(homes)==108
    print(json.dumps(dict(calendars=len(rows),countries=8,editions=len(paths),home_links=len(homes),
          languages=sorted(langs),unique_titles=len(titles),unique_descriptions=len(meta),
          sitemap=len(sitemap),atom=len(feed),charts_1200x630=sizes),indent=2))
if __name__=='__main__':
    main()
