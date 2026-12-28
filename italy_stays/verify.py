"""Offline checks for the public municipal table, charts, percentages and HTML."""
import json,re,struct
from decimal import Decimal, ROUND_HALF_UP
from xml.etree import ElementTree as ET
from . import build as b

def ratio(a,t):
    return (Decimal(a)*100/Decimal(t)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)

def run():
    rows,areas=b.read()
    source=json.loads((b.OUT/'source.json').read_bytes())
    assert b.SOURCE==source['source_query']
    assert source['licence_of_istat_observations']==b.LICENCE and source['accessed']==b.OBS
    totals=[0,0,0,0]
    dash=0
    ratio_checks=0
    for row in rows.values():
        for i,n in enumerate(row[1:]):
            if n is not None:totals[i]+=n
        for j in [1,3]:
            a,t=row[j:j+2]
            if a is None:
                assert b.pct(a,t) is None
                dash+=1
                continue
            assert 0<a<=t and b.pct(a,t)==int(10*ratio(a,t))
            ratio_checks+=1
    assert totals==list(source['published_country_counts'].values())
    assert (dash,ratio_checks)==(1846,13946)
    assert len(areas)==107 and len({(n[0],areas[k[:3]]) for k,n in rows.items()})==7896
    docs=b.OUT.parent
    sitemap=[x.text for x in ET.parse(docs/'sitemap.xml').findall('{*}url/{*}loc')]
    feed=[x.find('{*}id').text for x in ET.parse(docs/'studies.xml').findall('{*}entry')]
    ids=set()
    for k,v in enumerate(b.COPY):
        intro={s.replace(',','.') for s in re.findall(r'(\d+[,.]\d)\s*%',v['intro'])}
        assert intro=={'84.7','42.6'}
        expected=[str(ratio(rows[q][i],rows[q][i+1])) for q in [v['left'],v['right']] for i in (1,3)]
        actual=[s.replace(',','.') for s in re.findall(r'(\d+[,.]\d)\s*%',v['story'])]
        assert set(expected)==set(actual)
        loc=b.canonical(k)
        assert loc in sitemap and loc in feed
        page=(b.OUT/v['path']/'index.html').read_text()
        assert page==b.page(k,v,rows,areas)
        assert '<h1>'+b.esc(v['heading'])+'</h1>' in page
        assert '<link rel="canonical" href="'+loc+'">' in page
        assert all('hreflang="'+t['lang']+'" href="'+b.canonical(j)+'"' in page for j,t in enumerate(b.COPY))
        assert page.count('<th scope="row">')>=12 and 'noindex' not in page
        meta=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page)[1])['@graph']
        article,dataset=meta
        assert article['url']==loc and article['inLanguage']==v['lang']
        assert dataset['license']==b.LICENCE and dataset['creator']['name']=='Istat' and 'license' not in article
        assert dataset['distribution']['contentUrl']==b.BASE+'istat-2025.csv'
        ids.add(dataset['@id'])
        img=(b.OUT/v['path']/'shares.png').read_bytes()
        assert img[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',img[16:24])==(1200,630)
    assert len(ids)==1
    return dict(municipalities=len(rows),areas=len(areas),numeric_ratios=ratio_checks,marked_ratios=dash,
                locales=len(b.COPY),unique_datasets=len(ids),totals=totals,sha256=source['sha256'])

if __name__=='__main__':print(json.dumps(run(),indent=2))
