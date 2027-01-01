"""Independent checks of the generated markup, chart dimensions, feeds and arithmetic."""
from .audit import read,MAIN,PAIRS,DIGESTS,OBSERVED
from .model import name,base,origin,path,stamp,language,sound,guide,calculator,edition,DOCS,SITE,out,words,areas,ordering
from .build import build_page,examples
from .cards import alt
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urljoin
from collections import Counter
import json, re, hashlib
from pathlib import Path

class Markup(HTMLParser):
    def __init__(self,raw):
        super().__init__()
        self.tags=[]
        self.feed(raw)
        self.close()
    def handle_starttag(self,t,attrs):self.tags.append((t,dict(attrs)))
    def items(self,node,**attrs):
        return [a for t,a in self.tags if t==node and all(a.get(k)==v for k,v in attrs.items())]

def feeds(file):
    return [e.findtext('{*}id')for e in ET.parse(file).findall('{*}entry')]
def sha(b):return hashlib.sha256(b).hexdigest()
def verify():
    keys,regions,grid,pair=read(out)
    files={*DIGESTS,'dates.js','dates.css'}
    counts,charts,urls,choices=Counter(),set(),set(),set()
    assert areas==regions
    all_urls=ET.parse(DOCS/'sitemap.xml').findall('{*}url')
    sm=[u.findtext('{*}loc')for u in all_urls]
    feed=feeds(DOCS/'studies.xml')
    index=(DOCS/'index.html').read_text()
    index_links={urljoin(SITE,a['href']) for a in Markup(index).items('a')if 'href'in a}
    for tag in words:
        url=origin(tag)
        doc=sound(tag)
        files.add(doc.relative_to(out).as_posix())
        file='spring-'+tag+'.png'
        files.add(file)
        png=(out/file).read_bytes()
        assert 18000<len(png)<400000 and png[:8]==b'\x89PNG\r\n\x1a\n'
        assert int.from_bytes(png[16:20],'big')==1200 and int.from_bytes(png[20:24],'big')==630
        charts.add(sha(png))
        raw=doc.read_text()
        assert raw==build_page(tag) and raw.count('<h1>')==1 and raw.count('<main>')==1
        assert set(re.findall(r'\{[a-z]+\}',raw))=={'{from}','{to}'}
        assert not re.search(r'\ufffd|noindex|rel="nofollow"|\u00ad|undefined|data:image|<form|<iframe|<img|https?://127\.',raw,re.I)
        assert len(raw.encode())<115000
        m=Markup(raw)
        assert len(m.items('html',lang=language(tag)))==1
        assert len(m.items('link',rel='canonical'))==len(m.items('link',rel='canonical',href=url))==1
        assert len(m.items('meta',name='description',content=words[tag]['intro']))==1
        assert len(m.items('meta',property='og:image',content=base+file))==1
        assert len(m.items('meta',property='og:image:alt',content=alt(tag)))==1
        assert url in index_links and sm.count(url)==feed.count(url)==1
        assert feeds(DOCS/'feeds'/f'{tag}.xml').count(url)==1
        assert [(l['hreflang'],l['href'])for l in m.items('link',rel='alternate')if'hreflang'in l]==[(language(t),origin(t))for t in words]+[('x-default',base)]
        assert sorted(a['href']for a in m.items('a')if'data-i18n'in a)==sorted(map(origin,words))
        assert len(m.items('select'))==3 and all('disabled'in f for f in m.items('select'))
        assert len(m.items('script'))==3 and len(m.items('script',src=base+'dates.js'))==1
        assert len(m.items('table'))==2 and len(m.items('tr'))==79 and len(m.items('td'))==462
        for place in regions:
            a=m.items('a',**{'data-guide':place})
            assert len(a)==1 and a[0]['href']==guide(tag,place) and a[0]['hreflang']==language(edition(tag,place))
            assert len(m.items('tr',**{'data-key':place}))==1
        urls.update(a['href']for a in m.items('a')if a.get('href','').startswith('https://catcasa.io/'))
        choices.add(sha(alt(tag).encode()))
        assert m.items('button',id='preset')[0]['data-city']==examples[tag][0]
        data=json.loads(raw.split('<script type="application/json" id="counts">')[1].split('</script>')[0])['data']
        graph=json.loads(raw.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
        assert len(graph)==3 and graph[1]['mainEntity']['@id']==graph[2]['@id']==base+'#data'
        assert graph[1]['url']==url and graph[1]['inLanguage']==language(tag)
        assert graph[2]['temporalCoverage']==OBSERVED[:10] and graph[2]['datePublished']==stamp
        assert {r['identifier']for r in graph[2]['spatialCoverage']}==set(areas.values())
        assert {d['contentUrl']for d in graph[2]['distribution']}=={base+f for f in DIGESTS}
        assert set(data)==set(keys)
        for k in keys:
            for m in (2,3,4):
                slices=data[k][m-2]
                for i,n in enumerate((3,5,6)):
                    assert tuple(slices[i])==grid[k,m,n][:10]
                    counts['periods']+=1
                assert tuple(slices[3])==pair[k,m][1:]
                counts['comparisons']+=1
        counts['pages']+=1
        counts['tableRows']+=77
        counts['alternatePairs']+=12
    assert len(charts)==len(choices)==len(words)==12
    assert urls=={guide(t,k)for t in words for k in regions}|{calculator(t)for t in words}|{'https://catcasa.io/'}
    assert files=={f.relative_to(out).as_posix()for f in out.rglob('*')if f.is_file()}
    assert not re.search(r'\b(?:fetch|localStorage|sendBeacon|sessionStorage|XMLHttpRequest|cookie|innerHTML|eval)\b',(out/'dates.js').read_text())
    return dict(counts,figures=len(charts),downloads=len(DIGESTS),urls=len(urls)-1,assets=len(files))
if __name__=='__main__':print(json.dumps(verify(),indent=2))
