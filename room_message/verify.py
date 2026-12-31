"""Run locally after render.py. Reads the output and the authored message pairs."""
import hashlib, json, re, struct
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urljoin
from html.parser import HTMLParser
from .model import OUT, DATA, HERE, SITE, DOCS, SLUG, STAMP, TAGS, KEYS, PRESETS, LIMIT, iso, address, part, REPLY, guides
from .build import build

class Html(HTMLParser):
    def __init__(self):
        super().__init__()
        self.nodes=[]
    def handle_starttag(self,t,a):
        self.nodes.append((t,dict(a)))
    def select(self,element,**attrs):
        return [d for t,d in self.nodes if t==element and all(k in d and d[k]==v for k,v in attrs.items())]

def tests():
    assert __debug__ and len(TAGS)==len(KEYS)==12 and len(PRESETS)==4 and LIMIT==4
    assert set(KEYS)==set.union(*(set(x) for x in PRESETS))
    assert all(len(p)<=LIMIT and tuple(x for x in KEYS if x in p)==p for p in PRESETS)
    assert len(set(iso(t) for t in TAGS))==12
    assert len({x['title'] for x in DATA.values()})==len({x['intro'] for x in DATA.values()})==12
    assert len({x['links']['ref'] for x in DATA.values()})==12
    assert all(len(set(t['languages']))==12 and len(set(t['presets']))==4 for t in DATA.values())
    assert all(set(row)==set(DATA['en']) for row in DATA.values())
    assert all(isinstance(v,list) and len(v)==2 and all(v) for d in DATA.values() for v in d['questions'].values())
    assert all(tuple(t['questions'])==KEYS for t in DATA.values())
    assert len(REPLY)==8
    assert all(len(guides(t))==201 for t in TAGS)
    urls=[x.findtext('{*}loc') for x in ET.fromstring((DOCS/'sitemap.xml').read_bytes())]
    assert len(set(urls))==len(urls)
    got=Html()
    got.feed((DOCS/'index.html').read_text(encoding='utf8'))
    direct={urljoin(SITE,x.get('href','')) for x in got.select('a')}
    outputs={}
    for tag,t in DATA.items():
        url=address(tag)
        f=OUT/part(tag)/'index.html'
        body=f.read_text(encoding='utf8')
        assert body==build(tag)
        assert len(body.encode('utf8'))<65000
        assert not re.search(r'noindex|undefined|\ufffd|\u00ad|<iframe|<form|<input [^>]*name=',body,re.I)
        assert '12 m²' in body and '64 m²' in body
        assert set(re.findall(r'\{[a-z]+\}',t['span']))=={'{from}','{to}'}
        assert t['span'].count('{')==2
        assert urls.count(url)==1 and url in direct
        doc=Html()
        doc.feed(body)
        for name in ('h1','title','main','header','footer','noscript','svg'):
            assert len(doc.select(name))==(2 if name=='svg' else 1),name
        for name in ('dt','dd','option'):assert len(doc.select(name))==12
        assert doc.select('link',rel='canonical')==[dict(rel='canonical',href=url)]
        assert doc.select('html')==[dict(lang=iso(tag))]
        alternates={x['hreflang']:x['href'] for x in doc.select('link',rel='alternate') if 'hreflang' in x}
        assert alternates=={**{iso(k):address(k) for k in TAGS},'x-default':address('en')}
        for dest in ('ref','guide','compare'):
            assert len(doc.select('a',href=t['links'][dest]))==1
        for node in doc.select('a')+doc.select('link')+doc.select('script'):
            u=node.get('href') or node.get('src')
            if not u:continue
            path=urljoin(url,u)
            if path.startswith(SITE):
                local=path.removeprefix(SITE).split('#')[0]
                if not local or local.endswith('/'):local+='index.html'
                assert (DOCS/local).is_file(),path
            else: assert path.startswith('https://catcasa.io/') or path==t['links']['ref']
        assert len(doc.select('input',type='date'))==2
        assert len(doc.select('input',type='checkbox'))==12
        assert [e['value'] for e in doc.select('input',type='checkbox') if 'checked' in e]==list(PRESETS[0])
        assert len(doc.select('script'))==3
        assert doc.select('meta',name='description')[0]['content']==t['intro']
        image=(OUT/(tag+'.png')).read_bytes()
        assert image[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',image[16:24])==(1200,630)
        assert doc.select('meta',property='og:image')[0]['content']==urljoin(address('en'),tag+'.png')
        for feed in ['studies.xml','feeds/'+tag+'.xml']:
            assert len(doc.select('link',rel='alternate',href=SITE+feed))==1
            r=ET.fromstring((DOCS/feed).read_bytes())
            rows=[x for x in r.findall('{*}entry') if x.findtext('{*}id')==url]
            assert len(rows)==1 and rows[0].findtext('{*}published')==STAMP
            assert rows[0].findtext('{*}summary')==t['intro']
        outputs[tag]=dict(address=url,bytes=len(body.encode()),sha256=hashlib.sha256(body.encode()).hexdigest(),reply=t['links']['target'],card=hashlib.sha256(image).hexdigest())
    assert len({v['card'] for v in outputs.values()})==len(outputs)
    return dict(languages=len(outputs),guideLanguages=len(set(x[1] for k in TAGS for x in guides(k).values())),countries=len(REPLY),
                linked=len(outputs),phrases=len(KEYS)*len(TAGS),mapSize=len(urls),checks=outputs)

if __name__=='__main__':
    print(json.dumps(tests(),indent=2))
