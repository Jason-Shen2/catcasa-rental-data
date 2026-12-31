"""python3 -B -m japan_rent.verify. Public aggregates and static assets only."""
from collections import Counter
import csv, json, struct, hashlib
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, parse_qsl

from .model import HERE,OUT,KEYWORD,ROWS,SAMPLE,LABELS,NAMES,CAPS,ROOT,HOST,JASSO,SITE,dest,origin,locale,guide,hits,source,lead,key,example,validate,guide_lang
from .build import page
from .attach import STAMP

DOCS=OUT.parent

class Doc(HTMLParser):
    def __init__(self,f):
        super().__init__()
        self.tags=[]
        self.feed(f.read_text(encoding='utf8'))
        self.close()
    def select(self,node,**criteria):
        return [a for tag,a in self.tags if tag==node and all(a.get(k)==v for k,v in criteria.items())]
    def handle_starttag(self, tag, attrs): self.tags.append((tag,dict(attrs)))

def check():
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    validate()
    assert (OUT/'starting-rents.json').read_bytes()==(HERE/'sample.json').read_bytes()
    with (OUT/'starting-rents.csv').open(encoding='utf8',newline='')as f:flat=list(csv.reader(f))
    assert len(flat)==10 and len(flat[0])==13
    assert flat[0][-6:]==[f'at_most_{n}_jpy' for n in CAPS]
    for line,r in zip(flat[1:],ROWS):
        assert line[:5]==[SAMPLE['endUTC'],'JP','XROSS HOUSE',r['city'],KEYWORD[r['type']]]
        assert list(map(int,line[5:]))==[r['n'],r['medianJPY'],*r['atMost']]
        assert set(r)=={'city','n','type','medianJPY','atMost'}
    assert sum(r['n'] for r in ROWS)==1531
    assert sum(r['atMost'][0] for r in ROWS if r['city']=='tokyo')==76
    assert [(r['type'],r['n']) for r in ROWS if r['type']!='apt']==[('private',73),('shared',21)]
    assert len(set((r['city'],r['type']) for r in ROWS))==9
    assert not [t for row in flat for t in row if t.startswith(('=','+','@','-'))]
    for a in ['japan.css','japan.js']:
        assert (HERE/a).read_bytes()==(OUT/a).read_bytes()
    origins={origin(k) for k in LABELS}
    canonical={locale(k):origin(k) for k in LABELS}
    covered={p.name[:-4] for p in (DOCS/'feeds').glob('*.xml')}
    appendix=set(LABELS)-covered
    assert appendix=={'vi','ne','hi','my','si','ta'}
    home=Doc(DOCS/'index.html')
    direct=Counter(urljoin(SITE,x['href']) for x in home.select('a') if x.get('href'))
    entries=ET.parse(DOCS/'studies.xml').findall('{*}entry')
    assert len(set(e.findtext('{*}id') for e in entries))==len(entries)
    paths=Counter(x.text for x in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc'))
    allLinks=set()
    allCards=set()
    for tag,t in LABELS.items():
        url=origin(tag)
        f=dest(tag)/'index.html'
        html=f.read_text(encoding='utf8')
        assert len(html.encode())<48000 and 'noindex' not in html.lower() and html==page(tag)
        doc=Doc(f)
        assert paths[url]==1 and direct[url]>0
        assert len(doc.select('h1'))==1
        assert not doc.select('iframe') and not doc.select('form')
        assert doc.select('link',rel='canonical')==[dict(rel='canonical',href=url)]
        assert len(doc.select('link',rel='alternate'))==20
        assert {x['hreflang']:x['href'] for x in doc.select('link',rel='alternate') if 'hreflang'in x}=={**canonical,'x-default':ROOT}
        assert {x['href']for x in doc.select('a')if x.get('href')in origins}==origins-{url}
        assert doc.select('meta',name='description')[0]['content']==lead(tag)
        sl,src=source(tag)
        assert len(doc.select('a',href=src,hreflang=sl))==len(doc.select('a',href=JASSO))==1
        lessons=[a for a in doc.select('a') if a.get('class')=='read-lesson']
        if tag in ('en','zh','zh-hant','ja','ko','id'):
            sub='' if tag=='en' else tag+'/'
            assert len(lessons)==1 and lessons[0]['href']==SITE+'read-rent/'+sub
            assert lessons[0]['hreflang']==locale(tag)
        else:assert not lessons
        for a in doc.select('a'):
            href=urljoin(url,a['href'])
            if href.startswith(SITE):
                p=urlsplit(href).path.removeprefix('/catcasa-rental-data/')
                file=DOCS/p
                if file.is_dir():file/='index.html'
                assert file.is_file()
                if urlsplit(href).fragment:assert 'id="'+urlsplit(href).fragment+'"' in file.read_text(encoding='utf8')
            elif href.startswith(HOST+'/'):allLinks.add(href)
            else:assert href in {src,JASSO}
        for row in ROWS:
            assert doc.select('a',href=guide(tag,row),hreflang=guide_lang(tag))
            assert len(doc.select('tr',id='row-'+key(row)))==1
        sample=example(tag)
        query=doc.select('a',id='search')[0]['href']
        assert query==hits(tag,sample['group'],t['preset'][1]-t['preset'][2])
        assert [k for k,v in parse_qsl(urlsplit(query).query)]==['term','query','max','lang']
        for feed in ['studies.xml']+(['feeds/'+tag+'.xml']if tag in covered else []):
            matching=[x for x in ET.parse(DOCS/feed).findall('{*}entry') if x.findtext('{*}id')==url]
            assert len(matching)==1
            entry=matching[0]
            assert entry.findtext('{*}summary')==lead(tag)
            assert entry.findtext('{*}published')==STAMP<=entry.findtext('{*}updated')
            assert entry.findtext('{*}title')==t['title']+' | CatCasa'
            assert entry.attrib['{http://www.w3.org/XML/1998/namespace}lang']==locale(tag)
        png=(OUT/(tag+'.png')).read_bytes()
        assert png[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',png[16:24])==(1200,630)
        allCards.add(hashlib.sha256(png).hexdigest())
    assert len(allCards)==len(origins)==18
    assert {x for x in paths if x.startswith(ROOT)}==origins
    assert len({x for x in allLinks if '/cities/' not in x and '/rent-atlas/'not in x})==35
    return dict(editions=len(LABELS),groups=len(ROWS),countries=1,cities=len(NAMES),n=sum(r['n']for r in ROWS),
                images=len(allCards),nativeLinks=18*17,staticTargets=len(allLinks),uniqueCityGuides=35,
                newAtomFeedLinks=len(LABELS)+len(covered),allUrls=len(paths),allAtomEntries=len(entries))
if __name__=='__main__':print(json.dumps(check(),indent=2))
