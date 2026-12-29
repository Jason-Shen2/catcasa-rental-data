"""Offline check of the published data, static examples, address links and language graph.
From project root run python3 -B -m campus_lines.check. Requires Python 3.9+.
"""
import hashlib,json,re,struct
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote,parse_qsl
from xml.etree import ElementTree as ET
from collections import Counter
from .data import (DAY,DOCS,SITE,ROOT,HERE,OUT,HASHES,EDITION,LAYOUT,build_data,link,
                   find,choices,guide,path,url,token,examples)
from .build import area_url, text, calculator
from .charts import dataset

class Page(HTMLParser):
    def __init__(self,doc,base):
        super().__init__()
        self.base=base
        self.ids={}
        self.meta={}
        self.lang=''
        self.canonical=[]
        self.alternates={}
        self.links=[]
        self.files=[]
        self.tags=Counter()
        self.feed(doc)
        self.close()
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        self.tags[tag]+=1
        assert not any(k.startswith('on')for k in d)
        if 'id'in d:
            assert d['id']not in self.ids
            self.ids[d['id']]=d
        if tag=='html':self.lang=d['lang']
        if tag=='a':
            assert not re.match(r'(?i)^(data|javascript):',d['href'])
            self.links.append(urljoin(self.base,d['href']))
        if tag=='link':
            rel=d.get('rel')
            if rel=='canonical':self.canonical.append(d['href'])
            if rel=='alternate'and'hreflang'in d:
                assert d['hreflang']not in self.alternates
                self.alternates[d['hreflang']]=d['href']
            if rel=='stylesheet':self.files.append(urljoin(self.base,d['href']))
        if tag=='script'and'src'in d:
            assert 'defer'in d
            self.files.append(urljoin(self.base,d['src']))
        if tag=='meta'and'content'in d:
            name=d.get('name',d.get('property',''))
            if name:
                assert name not in self.meta
                self.meta[name]=d['content']
                if name.lower()in ('robots','googlebot','bingbot'):assert not re.search('noindex|none',d['content'],re.I)

def validate():
    assert __debug__
    centres,sets=build_data()
    meta=json.loads((OUT/'metadata.json').read_bytes())
    for entry in meta['data']:
        body=(OUT/entry['file']).read_bytes()
        assert len(body)==entry['bytes'] and hashlib.sha256(body).hexdigest()==HASHES[entry['file']]==entry['sha256']
    assert {x['file']for x in meta['data']}==set(HASHES)
    for f in ('comparison.js','comparison.css'):
        assert (OUT/f).read_bytes()==(HERE/f).read_bytes()
    model={d['lang']:d for d in dataset()}
    alternates={e[0]:url(k)for k,e in EDITION.items()}
    assert meta['locale_pages']==alternates
    alternates['x-default']=ROOT
    titles,descriptions,charts=set(),set(),set()
    sources=[v.text for v in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    feed=ET.parse(DOCS/'studies.xml').findall('{*}entry')
    home=Page((DOCS/'index.html').read_text(encoding='utf8'),SITE)
    assert len(sources)==len(set(sources))
    samples=examples(sets)
    ready=0
    for lang,(tag,name,_) in EDITION.items():
        canonical=url(lang)
        body=(OUT/path(lang)/'index.html').read_text(encoding='utf8')
        doc=Page(body,canonical)
        t=text(lang)
        assert doc.tags['h1']==doc.tags['title']==doc.tags['main']==1 and doc.tags['select']==6
        assert doc.canonical==[canonical] and doc.lang==tag and doc.alternates==alternates
        assert sorted(doc.files)==[ROOT+'comparison.css',ROOT+'comparison.js']
        assert doc.meta['og:url']==canonical and doc.meta['og:title']==t['title']
        assert doc.meta['description']==doc.meta['og:description']==t['description']
        assert re.search(r'<title>([^<]+)</title>',body)
        titles.add(t['title']);descriptions.add(t['description'])
        assert canonical in sources and canonical in home.links and set(alternates.values())<=set(doc.links)
        entries=[e for e in feed if e.find('{*}id').text==canonical]
        assert len(entries)==1 and entries[0].find('{*}summary').text==t['description']
        for l in doc.links+doc.files:
            if not l.startswith(SITE):
                assert l.startswith('https://')
                continue
            frag=urlsplit(l).fragment
            if frag and l.split('#')[0]==canonical:assert frag in doc.ids
            f=DOCS/unquote(urlsplit(l[len(SITE):]).path)
            assert (f/'index.html'if f.is_dir()else f).is_file(),l
        schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',body)[1])
        browse,table=schema['@graph']
        assert browse['url']==canonical and browse['mainEntity']['@id']==table['@id']==ROOT+'#data-2026-12-29'
        assert table['temporalCoverage']==DAY and table['@type']=='Dataset'
        assert {x['name']:x['sha256']for x in table['distribution']}==HASHES
        assert all(x['contentUrl']in doc.links for x in table['distribution'])
        assert ROOT+'metadata.json'in doc.links
        png='charts/'+lang+'.png'
        assert doc.meta['og:image']==doc.meta['twitter:image']==browse['image']==ROOT+png
        assert doc.meta['og:image:alt']==doc.meta['twitter:image:alt']==model[lang]['alt']
        pic=(OUT/png).read_bytes()
        assert pic==(HERE/png).read_bytes() and struct.unpack('>II',pic[16:24])==(1200,630)
        charts.add(hashlib.sha256(pic).hexdigest())
        assert len(doc.meta['og:image:alt'])<350
        k,u,c,a,b=choices(lang)
        case=find(sets,centres[k]['city'],k,u,c,a,b)
        for field,mode in [('both','pair'),('just','first'),('all','all')]:
            assert doc.ids[field]['href']==link(case,lang,mode)
        assert doc.ids['address']['href']==centres[k]['source']
        assert calculator(lang)in doc.links
        for v in samples:
            assert link(v,lang)in doc.links and area_url(lang,v['city'],v['school'])in doc.links
        assert 'undefined'not in body and 'NaN'not in body
        assert len(doc.ids)==len(re.findall(r' id="',body))
        j=json.loads(re.search(r'<script type="application/json" id="source">(.*?)</script>',body)[1])
        assert j['initial']==token(case) and j['words']==t and j['centres']==centres and j['types']==LAYOUT
        assert len(j['groups'])==241
        for school,typ,n,base,counts,lines,pairs in j['groups']:
            ref=sets[centres[school]['city'],school,typ,n]
            assert ref['total']==base
            assert [ref['lines'][line]for line in lines]==counts
            assert {(lines[p],lines[q]):both for p,q,both in pairs}==ref['pairs']
            ready+=len(pairs)
    assert len(titles)==len(descriptions)==len(charts)==len(EDITION)==9
    assert ready==9*2332
    return dict(editions=len(EDITION),campuses=len(centres),samples=len(sets),comparisons=ready//len(EDITION),
       staticExamples=len(samples)*len(EDITION),uniqueCharts=len(charts),hrefLangPerPage=len(alternates),nativeMap=len(sources),feed=len(feed))
if __name__=='__main__':print(json.dumps(validate(),indent=2))
