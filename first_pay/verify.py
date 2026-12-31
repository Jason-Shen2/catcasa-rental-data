"""Offline evidence for all first-pay editions. Uses no earnings or listing data."""
from datetime import date
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
from .build import render, markup, NEXT, HOST_QUESTION
from .model import DATA,TAGS,ITEMS,UNITS,SITE,HERE,DOCS,OUT,BASE,VISITING,RTL,publication,part,language,address,comparison,money,example

EXPECTED = {
  "en":(2280,"03-03",2280,2530,130),"zh":(2100,"03-17",2100,2440,100),
  "zh-hant":(55500,"04-01",55500,60000,4500),"de":(3100,"03-03",3100,3380,0),
  "es":(2050,"04-01",1770,2050,300),"fr":(2180,"04-01",2160,2480,80),
  "ja":(205000,"03-01",205000,234000,0),"id":(2270,"03-03",2270,2540,20),
  "it":(2450,"03-03",2450,2650,0),"ko":(5980000,"03-03",5980000,6220000,180000),
  "fa":(2300,"04-01",2300,2660,100),"ar":(925,"10-01",920,1050,25),
  "tr":(1375,"02-05",1375,1575,75),"vi":(233600,"03-25",233600,251600,8600),
  "nl":(3070,"03-03",3070,3070,170),"pt":(2150,"04-01",2150,2400,500),
}
class Page(HTMLParser):
    def __init__(self, text, url):
        super().__init__()
        self.url = url
        self.links = []
        self.meta = {}
        self.ids = set()
        self.fragments = []
        self.scripts = []
        self.text = []
        self.h1 = 0
        self.feed(text)
        self.close()
        assert set(self.fragments)<=self.ids
    def handle_starttag(self,tag,attrs):
        assert tag not in ('iframe','frame','form','object','base')
        a = dict(attrs)
        assert not any(k.startswith("on") for k in a)
        if "id" in a:
            assert a["id"] not in self.ids
            self.ids.add(a["id"])
        if tag=="h1": self.h1+=1
        if tag in ("a","link"):
            self.links.append(a)
            if a['href'].startswith('#'): self.fragments.append(a['href'][1:])
            assert urljoin(self.url,a['href']).startswith('https://')
        if tag=="script":
            if "src" in a: self.scripts.append(urljoin(self.url,a["src"]))
            else: assert a.get("type")=="application/ld+json"
        if tag=="meta": self.meta[a.get("name",a.get("property"))] = a.get("content")
    def handle_data(self,s):
        self.text.append(s)

def verify():
    if not __debug__: raise RuntimeError("Run without -O")
    assert set(TAGS)==set(EXPECTED)=={f.stem for f in (HERE/'editions').glob('*.json')}
    assert len(UNITS)==len(set(UNITS))==25 and all(re.fullmatch('[A-Z]{3}',a) for a in UNITS)
    site = (DOCS/'index.html').read_text()
    assert 'data-topic="first-pay" data-kind="tool"' in site
    assert site.count('id="first-pay"')==1
    assert "first-pay/" in site.partition('id="studies"')[0]
    sitemap = [node.text for node in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    combined = ET.parse(DOCS/'studies.xml')
    assert len(sitemap)==len(set(sitemap))
    urls = {language(k):address(k) for k in TAGS}
    urls["x-default"]=BASE
    unique = set()
    total = 0
    for k,v in DATA.items():
        assert list(v['rows'])==list(ITEMS)
        assert v['identity'][3] in UNITS
        assert len(v['news'])<=380 and len(v['intro'])<=210
        assert set(v)==set(DATA['en'])
        assert all(t.strip() for t in v.values() if isinstance(t,str))
        assert len(v['amounts'])==11 and len(v['dates'])==10
        assert all(date.fromisoformat(d).isoformat()==d for d in v['dates'] if d)
        r=example(k)
        assert (r['peak'], r['when'][5:], r['before'], r['late'], r['gap'])==EXPECTED[k]
        total+=len(r['days'])
        html=(OUT/part(k)/'index.html').read_text()
        assert html==render(k)+'\n'
        direction = ' dir="rtl"' if k in RTL else ''
        assert '<html lang="'+language(k)+'"'+direction+'>' in html
        assert not re.search(r'undefined|[>\"=]null[<\"]|noindex|localhost|127\.0\.0\.1|/Users/|@example\.',html)
        page=Page(html,address(k))
        assert page.h1==1 and v['h1'] in page.text and v['walk'] in page.text
        assert [x['href'] for x in page.links if x.get('rel')=='canonical']==[address(k)]
        coded = [x for x in page.links if x.get("hreflang")]
        if k in VISITING:
            url,lang,label=NEXT[k]
            assert label+" ↗" in page.text and HOST_QUESTION[k][2] in page.text
            coded.remove({"href":url,"hreflang":lang})
            if url.startswith(SITE):
                assert (DOCS/url[len(SITE):]/'index.html').is_file()
        for head in (False,True):
            group=[x for x in coded if (x.get('rel')=='alternate')==head]
            assert len(group)==len(TAGS)+int(head)
            assert {x["hreflang"]:x['href'] for x in group}==({**urls} if head else {language(i):address(i) for i in TAGS})
        feeds = {SITE+'studies.xml'}
        if k not in VISITING:
            feeds.add(SITE+'feeds/'+k+'.xml')
        assert {x['href'] for x in page.links if x.get('type')=='application/atom+xml'}==feeds
        assert v['href'].startswith("https://")
        assert {v['href'],comparison(k),SITE+'rent-library/'+('' if k in VISITING else part(k))}<={x['href'] for x in page.links}
        assert page.scripts==[BASE+"calendar.js?v=2"]
        obj=json.loads(markup(k))
        assert obj['citation']==v['href'] and obj['url']==page.meta["og:url"]==address(k)
        assert obj['description']==v['intro']==page.meta['description']
        assert obj['mainEntity']['isAccessibleForFree']
        assert page.meta['og:image']==page.meta['twitter:image']==BASE+k+".png"
        png=(OUT/(k+'.png')).read_bytes()
        assert png[0:8]==b'\x89PNG\r\n\x1a\n' and tuple(int.from_bytes(png[a:a+4],'big') for a in [16,20])==(1200,630)
        unique.add(sha256(png).hexdigest())
        for name in ('peak','late','gap','before'):
            assert f'id="result-{name}">{money(k,r[name])}</strong>' in html
        assert address(k) in sitemap and ('href="first-pay/'+part(k)+'"') in site
        assert obj['datePublished']==publication(k)[:10]
        channels = [combined]
        if k not in VISITING:
            channels.append(ET.parse(DOCS/'feeds'/(k+'.xml')))
        for feed in channels:
            entries=[e for e in feed.findall('{*}entry') if e.findtext('{*}id')==address(k)]
            assert len(entries)==1
            e=entries[0]
            assert e.findtext('{*}published')==e.findtext('{*}updated')==publication(k)
            assert e.findtext('{*}summary')==v['news']
            assert e.find('{*}link').attrib['href']==address(k)
    assert len(unique)==len(TAGS)
    for field in ('title','h1','intro','walk','news','ask','href'):
        assert len({v[field] for v in DATA.values()})==len(TAGS)
    for name in ['calendar.js','calendar.css']:
        assert (HERE/name).read_bytes()==(OUT/name).read_bytes()
    assert not re.search(r'localStorage|sessionStorage|XMLHttpRequest|fetch\(|sendBeacon|innerHTML|location\.|document.cookie', (OUT/'calendar.js').read_text())
    print(json.dumps(dict(editions=len(DATA),sources=len(DATA),units=len(UNITS),dayRows=total,
                          shareCharts=len(unique),sitemap=len(sitemap),alternates=len(DATA)*len(urls))))

if __name__=='__main__':
    verify()
