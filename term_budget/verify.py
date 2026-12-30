"""Check every rendered edition, numeric example, reciprocal locale link and download offline."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from html.parser import HTMLParser
from io import StringIO
import json
import re
from urllib.parse import urljoin
from xml.etree.ElementTree import parse
from . import build as b

class Page(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.alt={}
        self.meta={}
        self.canonical=[]
        self.urls=set()
        self.ids=set()
        self.counts={}
        self.lang=None
        self.feed(body)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        self.counts[tag]=self.counts.get(tag,0)+1
        if 'id' in a:
            assert a['id'] not in self.ids
            self.ids.add(a['id'])
        if tag=='html':self.lang=a['lang']
        if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
        if tag=='link' and 'hreflang' in a:
            assert a['hreflang'] not in self.alt
            self.alt[a['hreflang']]=a['href']
        if tag=='meta':self.meta[a.get('name',a.get('property'))]=a.get('content')
        if tag=='a':
            if 'href' not in a:
                assert set(a)=={'data-stay','data-one','data-many','hidden'}
                assert self.lang in ('zh-Hant','ja')
            else:
                assert a['href']
                self.urls.add(a['href'])

def decimal_str(v,code):
    scale = D('1') if code in ('ISK','IDR','JPY','KRW') else D('0.01')
    return str(v.quantize(scale,rounding=ROUND_HALF_UP))

def check():
    folder=b.OUT.parent
    data=b.rows()
    assert len(b.RATES)==30
    assert all(D(v)>0 for v in b.RATES.values())
    examples=(b.OUT/'comparisons.csv').read_text(encoding='utf8')
    assert examples==b.workbook(data)
    rows=list(csv.DictReader(StringIO(examples)))
    assert len(rows)==24
    assert len(set(x['country'] for x in rows))==8
    assert b.HOME in (folder/'index.html').read_text(encoding='utf8')
    home=Page((folder/'index.html').read_text(encoding='utf8'))
    nav={urljoin(b.HOME,path) for path in home.urls}
    urls=parse(folder/'sitemap.xml').findall('.//{*}loc')
    locs=[x.text for x in urls]
    assert len(set(locs))==len(locs)
    feed=parse(folder/'studies.xml')
    entries=[e.findtext('{*}id') for e in feed.findall('.//{*}entry')]
    assert len(set(entries))==len(entries)
    echoes={lang:b.canonical(i) for i,lang in enumerate(b.LANGS)}
    echoes['x-default']=b.BASE
    totals=[]
    for k,c in enumerate(b.EXAMPLES):
        lang=c['lang']
        url=b.canonical(k)
        assert url in nav and url in locs and url in entries
        html=(b.OUT/c['slug']/'index.html').read_text(encoding='utf8')
        assert html==b.build(k,data)
        doc=Page(html)
        assert (doc.lang,doc.canonical,doc.alt)==(lang,[url],echoes)
        assert doc.counts['h1']==1 and doc.counts['noscript']==1
        assert not re.search(r'noindex|<iframe|<form|<script [^>]*src="https?://',html,re.I)
        assert doc.meta['og:image']==doc.meta['twitter:image']==url+'comparison.png'
        assert doc.meta['description']==b.COPY[lang]['intro']
        assert (b.OUT/c['slug']/'comparison.png').read_bytes()[12:24]==bytes.fromhex('49484452000004b000000276')
        assert {urljoin(url,x) for x in doc.urls}.issuperset(echoes.values())
        assert {'a','b','ma','mb','fx','unit','w','winner','gap','example','method','compare','fields'}<=doc.ids
        schema=json.loads(html.split('<script type="application/ld+json">')[1].split('</script>')[0])
        assert schema['url']==url and schema['inLanguage']==lang
        assert set(schema['citation'])=={b.SOURCE+'.csv',b.ECB['pdf']}
        model=json.loads(html.split('id="data">')[1].split('</script>')[0])
        assert model['defaults']=={key:c[key] for key in b.FIELDS}
        assert len(model['rows'])==266
        for typ in b.TYPES:
            group=[r for r in model['rows'] if r['type']==typ]
            assert len(group)==len(set(r['choice'] for r in group))
        fx=c['fx']
        sides=rows[2*k:2*k+2]
        periods=[]
        for side,x in zip('ab',sides):
            raw=data[c['unit'],c[side]]
            assert x['page']==url and x['lang']==lang and x['display_currency']==fx
            assert x['rent_snapshot_utc']==b.OBS and x['fx_date']==b.ECB['date']
            assert x['side']==side.upper() and x['area_id']==raw['id'] and int(x['n'])==raw['n']
            native=raw['currency']
            assert x['rent_currency']==native and int(x['payments'])==c['m'+side] and int(x['weeks'])==c['w']
            assert D(x['median_per_month'])==D(raw['mid'])/100
            q=D(x['median_per_month'])*c['m'+side]*D(b.RATES[fx])/D(b.RATES[native])
            periods.append(q)
            assert x['total']==decimal_str(q,fx) and x['per_study_week']==decimal_str(q/c['w'],fx)
        gap=decimal_str(abs(periods[0]-periods[1]),fx)
        assert all(x['absolute_difference']==gap for x in sides)
        totals.append([lang,sides[0]['total'],sides[1]['total'],gap])
    assert totals[0]==['en','3930.41','4459.82','529.40']
    assert totals[8]==['ja','282000','277136','4864']
    assert decimal_str(D('180')*18-3675*D(b.RATES['GBP']),'GBP')=='163.36'
    assert decimal_str(4170*D(b.RATES['GBP'])-D('180')*18,'GBP')=='251.04'
    return dict(links=len(locs),editions=len(totals),scenarios=totals,rows=len(rows),
                currencies=len(b.RATES),sample=sum(r['n'] for r in data.values()),groups=len(data),
                downloads_sha256=sha256(examples.encode()).hexdigest())

if __name__=='__main__':print(json.dumps(check(),indent=2))
