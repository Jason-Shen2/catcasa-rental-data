"""Offline release checks. No network, credentials, analytics or live listings."""
from collections import Counter
from csv import DictReader
from decimal import Decimal
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from urllib.parse import parse_qsl,urljoin,urlsplit
from xml.etree import ElementTree as ET
import json
import re
import struct
from .model import (HERE,DOCS,OUT,SITE,URL,DATE,SOURCE,OBS,GROUPS,COUNTRIES,EDITIONS,
                    DATA_LABELS,DISPLAY,TYPES,canonical,language,path,atlas,sha,file_rows)
from .build import text,page,quote

class Reader(HTMLParser):
    def __init__(self,source):
        super().__init__()
        self.tags={}
        self.ids=set()
        self.notes={}
        self.capture=None
        self.feed(source)
        self.close()

    def handle_starttag(self,tag,kv):
        d=dict(kv)
        assert len(kv)==len(d),(tag,kv)
        assert not any(k.startswith('on')for k in d)
        self.tags.setdefault(tag,[]).append(d)
        if 'id'in d:
            assert d['id']not in self.ids
            self.ids.add(d['id'])
        if tag=='script'and 'src'not in d:self.capture=d['type']
        if tag=='title':self.capture=tag

    def handle_data(self,s):
        if self.capture:self.notes[self.capture]=self.notes.get(self.capture,'')+s

    def handle_endtag(self,tag):
        if tag in ['title','script']:self.capture=None

def files_ok():
    files=dict((f['url'],f)for _,f in file_rows())
    assert len(files)==29
    assert len(GROUPS)==14
    rows=list(DictReader((OUT/'tables.csv').read_text(encoding='utf8').splitlines()))
    assert len(rows)==len(files)
    for row in rows:
        k=row['study']
        f=files[row['table_url']]
        assert f in GROUPS[k]
        day,countries,subject,link,suffix=DATA_LABELS[k]
        assert (day,' '.join(countries),subject,link)==tuple(row[field]for field in
            ['observation_utc_date','countries','series','landing'])
        assert int(row['rows_without_header'])==f['rows'] and int(row['bytes'])==f['bytes']
        assert row['sha256']==f['sha256']and re.fullmatch('[a-f0-9]{64}',row['sha256'])
        assert row['column_names'].split()==f['columns']
        if f['url'].startswith(SITE):
            with (DOCS/f['url'][len(SITE):]).open(newline='',encoding='utf-8-sig')as stream:
                data=DictReader(stream)
                assert data.fieldnames==f['columns']
                assert sum(1 for _ in data)==f['rows']
    catalog=json.loads((OUT/'catalog.jsonld').read_bytes())
    assert catalog['@type']=='DataCatalog' and catalog['url']==URL
    assert catalog['@id']==URL+'#catalog'
    assert len(catalog['dataset'])==14
    seen=set()
    for k,item in zip(GROUPS,catalog['dataset']):
        date,countries,_,origin,suffix=DATA_LABELS[k]
        assert item['@id']==origin+suffix and item['url']==origin
        assert item['@type']=='Dataset' and item['temporalCoverage']==date
        assert item['creator']['name']=='CatCasa' and item['includedInDataCatalog']['@id']==catalog['@id']
        assert 'license'not in item and item['isAccessibleForFree']is True
        assert [v['identifier']for v in item['spatialCoverage']]==list(countries)
        assert len(item['distribution'])==len(GROUPS[k])
        for u in item['distribution']:
            assert u['@type']=='DataDownload' and u['encodingFormat']=='text/csv'
            f=files[u['contentUrl']]
            assert f in GROUPS[k] and f['sha256']==u['sha256']
            assert u['contentUrl']not in seen
            seen.add(u['contentUrl'])
    assert seen==files.keys()
    return seen,{entry['@id']for entry in catalog['dataset']}

def check_group(value,r,site):
    a,u,c=r['area_id'],r['listing_type'],r['country_code']
    assert value['country']==c and value['area']==a and value['unit']==u
    assert value['original']==r['area_label']
    assert int(re.sub(r'\D','',value['count']))==int(r['listing_count'])
    pos=urlsplit(value['search'])
    q=dict(parse_qsl(pos.query,strict_parsing=True))
    assert pos.scheme=='https'and pos.netloc=='catcasa.io'and not pos.fragment
    assert pos.path=={'milan':'/explore','paris':'/paris'}.get(a,'/cities/'+a)
    expect=dict(lang=site,term='long')
    if c!='JP':
        expect['types']='one-bedroom,multi-bedroom' if u=='apartment'else u
    else:assert a=='tokyo'and u in ['room','shared-room']
    assert q==expect
    amounts=[Decimal(r['monthly_'+name])for name in ('p25','median','p75')]
    f=50 if amounts[2]==amounts[0]else (amounts[1]-amounts[0])*100/(amounts[2]-amounts[0])
    assert abs(float(f)-value['mark'])<=.005000001
    assert value['equal']==(amounts[2]==amounts[0])
    for number,word in zip(amounts,value['prices']):
        assert re.sub(r'\D','',word)==re.sub(r'\D','',format(number,'.2f'if number%1 else'.0f'))
        assert any(s in word for s in (['€','유로','ユーロ']if c!='JP'else['¥','円','日元','日圓','엔'])),word

def validate():
    assert __debug__
    rows=atlas()
    keyed={(r['area_id'],r['listing_type']):r for r in rows}
    assert len(rows)==len(keyed)==267
    assert Counter(r['country_code']for r in rows)['JP']==2
    assert sum(int(r['listing_count']) for r in rows if r['country_code']=='JP')==94
    assert set.union(*(set(d)for d in DISPLAY.values()))<={r['area_id']for r in rows}
    assert sum(int(r['listing_count'])for r in rows)==32527
    from .references import files as bibliographies, reference
    from .model import source_catalog, REVISED
    files,datasets=files_ok()
    refs=dict(bibliographies())
    assert len(refs)==30
    assert all((OUT/'references'/n).read_bytes()==body.encode()for n,body in refs.items())
    assert json.loads(refs['all.json'])==[reference(k)for k in GROUPS]
    titles=set()
    outgoing=set()
    for tag,(iso,_,area,unit,site) in EDITIONS.items():
        t=text(tag)
        assert t.keys()==text('en').keys()
        assert t['studies'].keys()==GROUPS.keys()
        assert list(t['countries'])==list(COUNTRIES)and list(t['types'])==list(TYPES)
        folder=OUT/path(tag)
        html=(folder/'index.html').read_text(encoding='utf8')
        assert html==page(tag,rows)
        card=(folder/'rent.png').read_bytes()
        assert card[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',card[16:24])==(1200,630)
        assert all(word not in html for word in ('undefined','noindex','javascript:','name="author"'))
        info=Reader(html)
        tags=info.tags
        assert len(tags['h1'])==len(tags['title'])==1 and tags['html'][0]['lang']==iso
        assert info.notes['title']==t['title']
        titles.add(t['title'])
        assert len(tags['article'])==14 and set(GROUPS)<=info.ids
        assert len(tags['script'])==3
        assert {'publisher','publisher-title','japan','distance'}<=info.ids
        assert '29' in t['summary'] and len(t['publisher'])==4
        about_links=[a for a in tags['a'] if a.get('href','').endswith('/about')]
        assert not any(a['href']=='https://catcasa.io/zh/about' for a in about_links)
        if tag in ('zh','zh-hant'):
            assert any(a['href']=='https://catcasa.io/about' and a.get('hreflang')=='zh' for a in about_links)
        assert [v['href']for v in tags['link']if v.get('rel')=='canonical']==[canonical(tag)]
        alternates={v['hreflang']:v['href']for v in tags['link']if v.get('hreflang')}
        assert alternates=={**{language(k):canonical(k)for k in EDITIONS},'x-default':URL}
        meta={m.get('name',m.get('property')):m.get('content')for m in tags['meta']}
        assert meta['og:url']==canonical(tag)
        assert meta['og:title']==t['title'] and meta['og:description']==meta['description']==t['summary']
        markup=json.loads(info.notes['application/ld+json'])
        entry,catalog=markup['@graph']
        assert entry['@type']=='CollectionPage' and entry['inLanguage']==iso and entry['url']==canonical(tag)
        assert entry['mainEntity']['@id']==catalog['@id']==URL+'#catalog'
        assert {v['@id']for v in catalog['dataset']}==datasets
        assert entry['dateModified']==REVISED and entry['datePublished']<REVISED
        assert catalog['dataset']==source_catalog(tag)['dataset']
        assert len(tags['cite'])==14 and 'references'in info.ids
        for k,dset in zip(GROUPS,catalog['dataset']):
            assert [dset['name'],dset['description']]==t['studies'][k]
            assert dset['url']==reference(k)['URL'] and dset['temporalCoverage']in reference(k)['note']
            assert dset['name'] and dset['description'] and dset['distribution']
        links={urljoin(canonical(tag),v['href'])for v in tags['a']if v.get('href')}
        assert {URL+"references/"+n for n in refs}<=links
        assert files<=links and {SOURCE+'.meta.json',SOURCE+'.csv',URL+'catalog.jsonld',URL+'tables.csv'}<=links
        for link in links:
            assert link.startswith((SITE,'https://catcasa.io/')) and not any(v in link for v in ('..','@'))
            if link.startswith(SITE):
                normalized,f,anchor=link.partition('#')
                target=DOCS/normalized[len(SITE):]
                if target.is_dir():target=target/'index.html'
                assert target.is_file(),link
                if f:assert f'id="{anchor}"'in target.read_text(encoding='utf8'),link
        cfg=json.loads(info.notes['application/json'])
        assert len(cfg['data'])==len(keyed)
        labels={}
        found=set()
        for value in cfg['data']:
            k=value['area'],value['unit']
            assert k not in found
            found.add(k)
            record=keyed[k]
            assert labels.setdefault(value['label'],k[0])==k[0]
            check_group(value,record,site)
            outgoing.add(value['search'])
            statement=quote(value,t)
            assert 'CatCasa'in statement and '2026'in statement and '{' not in statement
            csv=cfg['header']+'\r\n'+value['line']+'\r\n'
            assert list(DictReader(StringIO(csv)))==[record]
            if k==(area,unit):
                assert meta['og:image:alt']==statement
                assert value['search'] in links
        assert found==keyed.keys() and len(labels)==194
    assert len(titles)==12 and len(outgoing)==1064
    for stem in ('library.js','library.css'):
        assert (HERE/stem).read_bytes()==(OUT/stem).read_bytes()
    feed=ET.parse(DOCS/'studies.xml')
    sitemap=ET.parse(DOCS/'sitemap.xml')
    entries=[node.text for node in feed.findall('{*}entry/{*}id')]
    locs=[node.text for node in sitemap.findall('{*}url/{*}loc')]
    for tag in EDITIONS:
        assert entries.count(canonical(tag))==locs.count(canonical(tag))==1
    print(json.dumps(dict(pages=len(titles),links=len(outgoing),tables=len(files),
        studies=len(datasets),samples=len(keyed),csvExports=len(keyed)*len(titles),
        sitemap=len(locs),atom=len(entries),observation=OBS),indent=2))

if __name__=='__main__':
    validate()
