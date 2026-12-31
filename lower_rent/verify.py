"""Validate each page, its sources, internal links and alternate language URLs."""
from .model import *
from .build import build,dataset
from .counts import hashes
from .reader import live,fields as columns,reader
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urldefrag,urlsplit
from xml.etree import ElementTree as ET
import csv,re,hashlib,json

def parse(path):
    return BeautifulSoup(path.read_bytes(),'html.parser',from_encoding='utf-8')
def check_pages():
    assert values()
    listed={e.text for e in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')}
    assert len(listed)==237
    assert {u for u in listed if u.startswith(uid)}=={origin(l)for l in words}
    stats=dict(languages=0,rows=0,alternates=0,atom=0,links=0,prices=0,searches=0)
    targets=set()
    top=parse(DOCS/'index.html')
    assert len(top.select('li[data-topic=lower-rent] [data-code]'))==9
    assert top.select_one('#lower-rent h2 a')['href']=='lower-rent/'
    articles={e.findtext('{*}id'):e for e in ET.parse(DOCS/'studies.xml').findall('{*}entry')}
    links=set()
    for l in words:
        page=parse(sound(l))
        fields=text(l)
        assert page.html['lang']==language(l)
        assert not page.find('meta',{'name':'robots'}) and page.select_one('link[rel=canonical]')['href']==origin(l)
        assert page.find('meta',{'name':'description'})['content']==fields['intro']
        assert page.h1.get_text()==fields['title'] and len(page.select('h1'))==1
        assert page.title.get_text()==fields['title']+' | CatCasa'
        assert page.select_one('.graph strong').text==ratio(l,21160,71524)
        assert page.select_one('blockquote').text==words[l]['quote']
        assert fields['local'] in page.get_text() and fields['control'] in page.get_text()
        assert not any(ch in page.get_text() for ch in ['undefined','NaN','{','}','�'])
        visible=[r.get('id')for r in page.select('[id]')]
        assert len(visible)==len(set(visible))
        assert len(page.select('.finding'))==2
        assert [z.get_text()for z in page.select('.finding > b')]==[ratio(l,12843,25829),ratio(l,2518,23403)]
        stats['languages']+=1
        links_attr={x['hreflang']:x['href'] for x in page.select('link[hreflang]')}
        assert links_attr=={**{language(t):origin(t)for t in words},'x-default':uid}
        stats['alternates']+=len(links_attr)
        assert page.select_one('a[aria-current]')['href']==origin(l)
        schema=json.loads(page.select_one('script[type="application/ld+json"]').string)
        assert schema==dataset(l,fields)and schema['identifier']==key
        assert [d['contentUrl']for d in schema['distribution']]==[uid+x+'.csv'for x in hashes]
        assert len({v['identifier'] for v in schema['spatialCoverage']})==7
        assert len(page.select('.area-row'))==85
        for r in areas:
            a=page.find(id=anchor(r));cells=a.find_all('td')
            assert a.a['href']==price(l,r['area_id'])and a.a.text==r['area_label']
            assert [c.text for c in cells[1:]]==[count(l,r['paired']),count(l,r['higher']),ratio(l,r['higher'],r['paired'])]
            search=a.select_one('a.direct-search')
            assert search['href']==live(l,r) and search['hreflang']==language(code(l))
            assert search.text==fields['types'][('room','studio','apartment').index(r['type'])]
            assert all(a['data-'+short]==count(l,r[k])for short,k in columns.items())
            targets.add(search['href'])
            assert a.select_one('.read-anchor')['href']=='#'+anchor(r)
            if anchor(r)!=anchor(feature(l)):
                plain=a.find_next_sibling('tr')
                assert 'fixed-figures' in plain.get('class',[])
                numbers={key:count(l,r[field]) for key,field in columns.items()}
                assert plain.p.text==reader[l]['quote'].format(**numbers)
                assert reader[l]['subset'].format(**numbers) in plain.text
            stats['prices']+=1
            stats['searches']+=1
        first=feature(l)
        assert reader[l]['guide'] in page.get_text()
        assert page.select_one('#local-card').find_previous_sibling('tr')['id']==anchor(first)
        assert page.select_one('#area-search')['href']==live(l,first)
        assert page.select_one('#area-source')['href']==origin(l)+'#'+anchor(first)
        assert page.select_one('#area-text').text.endswith(origin(l)+'#'+anchor(first))
        for sel,entries,cols in [('.nations',countries,['paired','higher','share','starts','some']),('.savings',bands,['paired','higher','share','extra500'])]:
            rows=page.select(sel+' tbody tr')
            assert len(rows)==len(entries)
            for r,entry in zip(rows,entries):
                assert [c.text for c in r.find_all('td')]==[ratio(l,entry['higher'],entry['paired'])if a=='share'else count(l,entry[a])for a in cols]
        stats['rows']+=len(page.select('tbody tr'))
        for entry in [articles[origin(l)]]+[e for e in ET.parse(DOCS/'feeds'/f'{l}.xml').findall('{*}entry')if e.findtext('{*}id')==origin(l)]:
            assert entry.findtext('{*}title')==page.title.text and entry.findtext('{*}summary')==fields['intro']
            assert entry.findtext('{*}updated')==stamp
            stats['atom']+=1
        for item in page.select('[href],[src]'):
            url,part=urldefrag(urljoin(origin(l),item.get('href',item.get('src'))))
            raw=urlsplit(url)
            assert raw.scheme=='https' and '//' not in raw.path
            if raw.query:
                assert url in targets and not part and (item.get('id')=='area-search' or 'direct-search' in item.get('class',[]))
                stats['links']+=1
                continue
            if url.startswith(SITE):
                f=DOCS/url[len(SITE):]
                assert (f/'index.html'if f.is_dir()else f).is_file(),f
                if part:assert url==origin(l)and part in visible
            else:
                assert raw.netloc in ('catcasa.io','github.com'),raw.netloc
                if raw.netloc=='catcasa.io':links.add(raw.path)
            stats['links']+=1
    assert stats['atom']==18 and len(links)==273
    assert len(targets)==340 and stats['searches']==765
    stats['siteUrls']=len(links)+len(targets)
    assert len({feature(l)['area_id']for l in words})==9
    for f,(_,value)in hashes.items():assert hashlib.sha256((out/(f+'.csv')).read_bytes()).hexdigest()==value
    assert json.loads((out/'citation.json').read_bytes())[0]['URL']==uid
    assert uid in (out/'citation.bib').read_text()
    return stats

if __name__=='__main__':
    assert __debug__
    print(json.dumps(check_pages(),indent=2))
