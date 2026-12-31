"""Check the actual rendered study, archive, references, extracts and language variants."""
import csv
from collections import Counter, defaultdict
from html import unescape
from html.parser import HTMLParser
import io,json,re,struct,hashlib
from urllib.parse import urljoin,urlsplit,urldefrag,parse_qs
from xml.etree import ElementTree as ET

from .model import (LIST,LANG,OUT,SITE,ROOT,HOST,EXTRACT,ASK,NATIVES,LIMITS,SAMPLE,
                    locale,dest,origin,host_lang,money,integer)
from .attach import STAMP

DOCS=OUT.parent
XML='application/atom+xml'

def file(url):
    assert url.startswith(SITE),url
    path=urldefrag(url)[0].removeprefix(SITE)
    assert '?' not in path and '..' not in path
    target=DOCS/path
    if not path or path.endswith('/'):
        target=target/'index.html'
    assert target.is_file(),(url,target)
    return target

class Parsed(HTMLParser):
    def __init__(self,text):
        super().__init__()
        self.ids=set()
        self.tags=defaultdict(list)
        self.feed(text)
        self.close()
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        assert len(attrs)==len(d)
        self.tags[tag].append(d)
        if 'id'in d:
            assert d['id'] and d['id'] not in self.ids,d['id']
            self.ids.add(d['id'])

def downloads():
    d=json.loads((OUT/'campus-rooms.json').read_text())
    assert d['study']==ROOT and d['currency']=='EUR' and d['period']=='month'
    assert d['observed_utc']==SAMPLE['captured']
    raw=(OUT/'campus-rooms.csv').read_text()
    other=list(csv.DictReader(io.StringIO(raw)))
    assert len(other)==len(d['rows'])==33 and len(other[0])==30
    by=defaultdict(dict)
    for a,b in zip(d['rows'],other,strict=True):
        assert {k:str(v)if v is not None else ''for k,v in a.items()}==b
        assert not any(re.match(r'^[=+@]|^-[^0-9]',s)for s in b.values())
        assert a['ads']>=20 and 10<=a['pins_4dp']<=a['ads']
        assert 1<=a['most_ads_per_pin']<=a['ads']-a['pins_4dp']+1
        prev=(0,0)
        for n in LIMITS:
            q=a['ads_le_'+str(n)],a['pins_le_'+str(n)]
            assert prev[1]<=q[1]<=a['pins_4dp'] and prev[0]<=q[0]<=a['ads']
            assert 0<=q[1]-prev[1]<=q[0]-prev[0] and bool(q[0])==bool(q[1])
            if n<a['median_eur']:assert 2*q[0]<=a['ads']
            elif n>a['median_eur']:assert 2*q[0]>=a['ads']
            prev=q
        assert (a['min_km'],a['max_km'])=={'inner':(0,2),'outer':(2,4),'wide':(0,4)}[a['band']]
        assert a['band'] not in by[a['reference']]
        by[a['reference']][a['band']]=a
    assert len(by)==19
    gaps=Counter()
    for p in LIST:
        rows=by[p['site']]
        for a in rows.values():
            assert (a['latitude'],a['longitude'],a['country'])==(p['lat'],p['lng'],p['cc'])
            assert a['university_url']==p['source'] and a['coordinate_url']==p.get('coordinate',p['source'])
            assert a['wikidata_rev']==p.get('revision')
        if set(rows)=={'wide'}:continue
        assert set(rows)=={'inner','outer'}
        gap=rows['outer']['median_eur']-rows['inner']['median_eur']
        gaps['lower'if gap<0 else 'higher'if gap>0 else 'equal']+=1
        if p['id']in ('lyon','poggi'):assert gap==(-80 if p['id']=='lyon'else 80)
    assert gaps=={'lower':8,'higher':5,'equal':1}
    return by,gaps

def checkfeeds():
    paths=[e.text for e in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    assert len(paths)==len(set(paths))
    urls={origin(k)for k in LANG}
    assert {s for s in paths if s.startswith(ROOT)}==urls
    count=0
    for name in ['studies.xml',*['feeds/'+k+'.xml'for k in LANG]]:
        doc=ET.parse(DOCS/name)
        entries=[e for e in doc.findall('{*}entry')if e.findtext('{*}id').startswith(ROOT)]
        if name=='studies.xml':
            assert {e.findtext('{*}id')for e in entries}==urls and len(entries)==len(LANG)
            assert doc.findtext('{*}updated')>=STAMP
        else:
            k=name[6:-4]
            assert len(entries)==1 and entries[0].findtext('{*}id')==origin(k)
        for e in entries:
            count+=1
            url=e.findtext('{*}id')
            k=next(k for k in LANG if origin(k)==url)
            assert e.findtext('{*}updated')==e.findtext('{*}published')==STAMP
            assert e.find('{*}link').get('href')==url
            assert e.findtext('{*}title')==LANG[k]['title']+' | CatCasa'
            assert e.findtext('{*}summary')==LANG[k]['lead']
    home=(DOCS/'index.html').read_text()
    block=home.split('id="campus-rooms">',1)[1].split('</section>',1)[0]
    intro={urljoin(SITE,x['href'])for x in Parsed(block).tags['a']}
    assert intro==urls|{ROOT+'#'+q for q in ['lyon','poggi','compare']}
    return {'urls':len(paths),'entries':count,'homepage':len(intro)}

def study(k,by,official):
    t=LANG[k]
    base=origin(k)
    text=file(base).read_text()
    parsed=Parsed(text)
    tags=parsed.tags
    assert len(tags['h1'])==1 and len(tags['details'])>=19 and len(tags['table'])==19
    assert tags['html'][0]['lang']==locale(k)
    assert not re.search(r'noindex|nofollow|javascript:|http://|\bundefined\b|\bNaN\b',text,re.I)
    assert [x['href']for x in tags['link']if x['rel']=='canonical']==[base]
    langs={x['hreflang']:x['href']for x in tags['link']if 'hreflang'in x}
    assert langs==dict({locale(v):origin(v)for v in LANG},**{'x-default':ROOT})
    assert {x['href']for x in tags['a']if x.get('href','').startswith(ROOT)}>=set(langs.values())
    assert [x['href']for x in tags['link']if x.get('type')==XML]==[SITE+'studies.xml']
    meta={x.get('name',x.get('property')):x.get('content')for x in tags['meta']}
    assert meta['og:url']==base and meta['description']==meta['og:description']==t['lead']
    assert meta['og:title']==t['h1'] and meta['og:image']==ROOT+'rents-'+k+'.png'
    img=file(meta['og:image']).read_bytes()
    assert img[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',img[16:24])==(1200,630)
    jsonld=re.findall(r'<script type="application/ld\+json">(.*?)</script>',text,re.S)
    assert len(jsonld)==1
    page,dataset=json.loads(jsonld[0])['@graph']
    assert page['mainEntity']['@id']==dataset['@id']==base+'#data'
    assert page['url']==base and dataset['@type']=='Dataset'
    for ent in (page,dataset):
        assert ent['inLanguage']==locale(k) and ent['name']==t['title']
        assert ent['datePublished']==ent['dateModified']==EXTRACT
    assert dataset['temporalCoverage']==EXTRACT and dataset['identifier']==ROOT+'campus-rooms.json'
    assert {dd['contentUrl'] for dd in dataset['distribution']}=={ROOT+'campus-rooms.'+ext for ext in ('csv','json')}
    for p,o in zip(LIST,dataset['spatialCoverage'],strict=True):
        assert p['source']==o['url'] and o['name']==p['place']+' · '+p['site']
        assert (p['lat'],p['lng'])==(o['geo']['latitude'],o['geo']['longitude'])
    assert {urljoin(base,x['href'])for x in tags['a']if 'download'in x}=={dd['contentUrl'] for dd in dataset['distribution']}
    sources=set()
    links=0
    for q in tags['a']+tags['link']+tags['script']:
        href=q.get('href',q.get('src'))
        if href is None:continue
        url=urljoin(base,href)
        assert url.startswith('https://')
        links+=1
        if url.startswith(SITE):
            ref=file(url)
            target,fragment=urldefrag(url)
            if fragment:
                assert fragment in (parsed.ids if target==base else Parsed(ref.read_text()).ids),url
        elif url.startswith(HOST+'/'):
            if 'data-source'in q:continue
            assert url==HOST+('/'+k if k!='zh'else '')+'/guides/rent-comparison',url
        else:sources.add(url)
    assert sources==official,(sources-official,official-sources)
    visits=0
    for p in LIST:
        block=text.split('<details id="'+p['id']+'"',1)[1].split('</details>',1)[0]
        assert ASK[p['id']] in unescape(block) and ('lang="'+NATIVES[p['cc']]+'"')in block
        expected=list(by[p['site']].values())
        cells=[unescape(x)for x in re.findall('<td>([^<>]+)</td>',block)]
        seen=[]
        for field in ('ads','pins_4dp','most_ads_per_pin','median_eur','median_of_pin_medians_eur'):
            for c in expected:
                seen.append((money if field.endswith('eur')else integer)(k,c[field]))
        for cap in LIMITS:
            for c in expected:
                seen.append(integer(k,c['ads_le_'+str(cap)])+' / '+integer(k,c['pins_le_'+str(cap)]))
        assert seen==cells,(p['site'],seen,cells)
        for a,(city,minimum) in zip([el for el in Parsed('<details'+block+'</details>').tags['a']if 'data-source'in el],p['search'],strict=True):
            u=urlsplit(a['href'])
            assert u.path==('/explore'if city=='milan'else '/cities/'+city)
            q=parse_qs(u.query)
            assert q.pop('lang')==[host_lang(k)] and q.pop('term')==['long'] and q.pop('types')==['room']
            assert q==({'max':['700']}if 0<minimum<=700 else {})
            assert int(a['data-from'])==minimum
            visits+=1
    return dict(links=links,cityButtons=visits,tableCells=len(tags['td']),sha=hashlib.sha256(img).hexdigest())

def narrative():
    from .compare import compare
    with (OUT/'campus-rooms.csv').open(encoding='utf-8',newline='')as f:
        table=compare(f)
    assert table['by_ad']=={'lower':8,'higher':5,'equal':1}
    assert table['by_pin']=={'lower':7,'higher':6,'equal':1}
    assert table['shift']==['UB · Edifici Històric','Técnico · Alameda','FCUP · DCC Campo Alegre']
    diffs=table['differences']
    assert [(float(diffs[p['site']]['ad_eur']),float(diffs[p['site']]['pin_eur']))
        for p in LIST if p['id'] in ('science','lyon','poggi','roma')]==[(-5,6.75),(-80,-62.5),(80,50),(-210,-55)]
    markup=(OUT.parents[1]/'campus_rooms'/'README.md').read_text()
    for p in LIST:
        if p['id'] not in ('science','lyon','poggi','roma'):continue
        a,b=p['rings'].values()
        vals=[str(x['ads'])+' / '+str(x['points']) for x in (a,b)]
        fmt=lambda n:'€'+(str(int(n))if int(n)==n else f'{n:.2f}')
        vals.extend(fmt(a[col])+' → '+fmt(b[col])for col in ('median','pointMedian'))
        assert '| '+' | '.join(vals)+' |'in markup
    for t in LANG.values():
        case=t['sensitivity'].replace(',','.')
        assert '504.75'in case and '511.50'in case and 'FCUP'in case
    return {'ad':table['by_ad'],'pin':table['by_pin'],'unchanged':table['pairs']-len(table['shift'])}

def main():
    by,gaps=downloads()
    sources={s for p in LIST for s in (p['source'],p.get('coordinate',p['source']))}
    records={k:study(k,by,sources)for k in LANG}
    assert len(set(d['sha']for d in records.values()))==7
    return dict(editions=len(records),rows=33,fields=30,sites=len(by),countries=len({p['cc']for p in LIST}),
        gaps=gaps,weighting=narrative(),sources=len(sources),feeds=checkfeeds(),links=sum(d['links']for d in records.values()),
        cityButtons=sum(d['cityButtons']for d in records.values()),tableCells=sum(d['tableCells']for d in records.values()),
        cards={k:d['sha']for k,d in records.items()})

if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2))
