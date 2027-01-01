"""Check all public examples without running page scripts. Requires beautifulsoup4."""
from .model import *
from .build import build_html
from .cards import labels
from bs4 import BeautifulSoup as BS
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET
import struct

def verify():
    assert __debug__
    rows=list(csv.DictReader(io.StringIO(csvtext())))
    assert len(rows)==4
    assert (out/'examples.csv').read_text()==csvtext()
    for file in ('board.css','board.js'):
        assert (out/file).read_bytes()==(root/file).read_bytes()
    assert all(word.keys()==words['en'].keys() and all(t.strip() for t in word.values()) for word in words.values())
    for key,v in cases.items():
        r=compute(v)
        assert 0<=r['numerator']-r['ceiling']*v['months']<v['months']
    for j,(a,b,limit) in enumerate([
      ('4580.00','4520.00','662.00'),('7245.54','7300.00','593.94'),
      ('3868.80','3860.00','597.20'),('488400','529000','60880')]):
        data=rows[j]
        assert [data[f]for f in ['residence_total','private_total','maximum_rent']]==[a,b,limit]
        assert Decimal(a)-Decimal(b)==Decimal(data['private_saving'])
        w=Decimal(data['food_weeks'])
        assert Decimal(a)==Decimal(data['package_total'])+w*Decimal(data['residence_food_per_week'])+Decimal(data['residence_extras'])
        assert Decimal(b)==Decimal(data['rent_payments'])*Decimal(data['rent_per_payment'])+Decimal(data['package_retained'])+w*Decimal(data['private_food_per_week'])+Decimal(data['private_extras'])
    assert compute(dict(cases['generic'],months=6))['difference']==-59000
    assert compute(dict(cases['generic'],kept=35000))['ceiling']==59200
    assert compute(dict(cases['generic'],kept=410000))['ceiling'] is None
    assert compute(dict(cases['generic'],kept=331000))['ceiling']==0
    pages=[origin(tag)for tag in words]
    mapping={language(t):origin(t)for t in words}|{'x-default':origin('en')}
    sm=[r.text for r in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    titles=set()
    local=0
    for k,w in words.items():
        p=origin(k)
        page=sound(k).read_text()
        assert build_html(k)==page and not any(x in page for x in ('undefined','NaN','None','http://'))
        soup=BS(page,'html.parser')
        assert soup.html['lang']==language(k)
        assert soup.find('h1').get_text()==w['heading']
        assert len(soup.find_all('h1'))==1
        titles.add(soup.title.text)
        assert sm.count(p)==1
        assert soup.select_one('link[rel=canonical]')['href']==p
        assert {n['hreflang']:n['href']for n in soup.select('link[hreflang]')}==mapping
        assert [n['href']for n in soup.select('nav a[hreflang]')]==pages
        assert soup.select_one('nav a[aria-current]')['href']==p
        assert soup.select_one('[name=description]')['content']==w['intro']
        assert len(soup.select('[id]'))==len(set(n['id']for n in soup.select('[id]')))
        assert not soup.select('form,iframe,[name=robots][content*=noindex]')
        ld=json.loads(soup.select_one('script[type="application/ld+json"]').string)
        assert ld['inLanguage']==language(k) and ld['url']==p and ld['citation']==refs
        assert ld['description']==w['intro'] and ld['datePublished']==stamp[:10]
        urls=[a['href']for a in soup.select('a[href]')]
        for u in refs:assert urls.count(u)==1
        assert sum('guides/rent-comparison'in url for url in urls)==1
        for url in urls+[i['src']for i in soup.select('[src]')]+[i['href']for i in soup.select('link')]:
            if url.startswith('#'):assert soup.find(id=url[1:]),url
            loc=urljoin(p,url)
            if loc.startswith(SITE):
                path=DOCS/urlsplit(loc[len(SITE):]).path
                if path.is_dir():path/='index.html'
                assert path.is_file(),loc
                local+=1
            else:assert url in refs or url==src or url.startswith('https://catcasa.io/')
        assert len(soup.select('article'))==4
        for key,v in cases.items():
            r=compute(v)
            t=soup.find('article',id=key)
            assert w[key+'Note'] in t.get_text()
            assert [td.text for td in t.select('tbody tr:last-child td')]==[label(r[f],v['currency'],k)for f in ('hall','rent')]
            assert t.select_one('.line b').text==label(r['ceiling'],v['currency'],k)
        assert soup.select_one('meta[property="og:image"]')['content']==origin('en')+k+'.png'
        assert soup.select_one('meta[property="og:image:alt"]')['content']==' · '.join(labels(k)[0])
        assert struct.unpack('>II',(out/(k+'.png')).read_bytes()[16:24])==(1200,630)
        for feed in ('studies.xml',f'feeds/{k}.xml'):
            entries=[el for el in ET.parse(DOCS/feed).findall('{*}entry')if el.findtext('{*}id')==p]
            assert len(entries)==1
            assert entries[0].findtext('{*}summary')==w['intro']
            assert entries[0].findtext('{*}title')==soup.title.text
    assert len(titles)==len(words)==9
    print(json.dumps(dict(languages=len(words),cards=9,local=local,samples=36,alternates=90,identity=18,rows=len(rows),map=len(sm))))
if __name__=='__main__':verify()
