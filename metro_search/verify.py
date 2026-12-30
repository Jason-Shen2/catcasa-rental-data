"""Offline validation of the static editions and overlap counts. Run with assertions."""
import hashlib,struct,itertools,json
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse,unquote
from .data import OUT,FILE,DATA,HASH,COPY,COUNTS,CAPS,LINES,BASE,WHEN
from verify_metro import verify
class Tags(HTMLParser):
    def __init__(self,s):
        super().__init__()
        self.elements=[];self.scripts=[];self.buffer=None
        self.feed(s);self.close()
    def handle_starttag(self,name,attrs):
        a=dict(attrs)
        assert len(a)==len(attrs),a
        self.elements.append((name,a))
        if name=='script':self.buffer=(a,[])
    def handle_data(self,v):
        if self.buffer:self.buffer[1].append(v)
    def handle_endtag(self,name):
        if name=='script':
            a,lines=self.buffer
            if 'src' not in a:self.scripts.append((a,json.loads(''.join(lines))))
            self.buffer=None
    def tags(self,match):
        return [a for n,a in self.elements if n==match]
    def one(self,tag):
        a,=self.tags(tag)
        return a
def main():
    if not __debug__:raise ValueError('Enable assertions')
    verify(OUT)
    assert (OUT/FILE).read_bytes()==DATA and hashlib.sha256(DATA).hexdigest()==HASH
    # Invert all 31 non-empty filter unions to 32 mutually exclusive bins.
    labels=[set(g)for i in range(6)for g in itertools.combinations(LINES,i)]
    def label(s):return '+'.join(sorted(s))
    def bins(g):
        a={}
        for k in labels:
            other=label(set(LINES)-k)
            count=g['city']-g.get(other,0)
            exact=count-sum(v for s,v in a.items()if s<k)
            assert exact>=0
            a[frozenset(k)]=exact
        assert sum(a.values())==g['city']
        for k in labels[1:]:
            assert sum(v for s,v in a.items()if s&k)==g[label(k)]
        return list(a.values())
    prev=[0]*32
    for g in COUNTS.values():
        curr=bins(g)
        assert all(a<=b for a,b in zip(prev,curr))
        prev=curr
        assert g['M1+M2']==max(g[label(k)]for k in labels if len(k)==2)
    probe=COUNTS['650']
    assert [probe[k]for k in ('M1','M2','M1+M2','city')]==[392,256,524,651]
    assert [probe['M1+'+k]-392 for k in LINES[1:]]==[132,111,44,76]
    assert 392+256-524==124
    targets={'en':BASE,'it':BASE+'it.html','zh-Hans':BASE+'zh.html','x-default':BASE}
    local=0
    for tag,w in COPY.items():
        lang='zh-Hans'if tag=='zh'else tag
        canonical=targets[lang]
        page=OUT/('index.html' if tag=='en'else tag+'.html')
        s=page.read_text()
        doc=Tags(s)
        assert doc.one('html')['lang']==lang and doc.one('h1') is not None
        assert 'noindex' not in s.lower() and s.count('id="method"')==1
        assert doc.one('title') is not None and w['tab'] in s and w['intro'] in s
        ids=[a['id']for _,a in doc.elements if 'id'in a]
        assert len(ids)==len(set(ids))
        link=doc.tags('link')
        assert [a['href']for a in link if a['rel']=='canonical']==[canonical]
        assert {a['hreflang']:a['href']for a in link if a['rel']=='alternate' and 'hreflang' in a}==targets
        assert len([a for a in link if a['rel']=='alternate']) == len(targets)+2
        assert [a['href'] for a in link if a.get('type')=='application/atom+xml'] == [BASE[:-6]+'feeds/'+tag+'.xml', BASE[:-6]+'studies.xml']
        assert list(a['src']for a in doc.tags('script')if 'src'in a)==['metro.js?v=series30']
        assert 'metro.css?v=series30'in [a['href']for a in link]
        assert (BASE[:-6]+'campus-lines/'+(''if tag=='en'else tag+'/'))in [a['href']for a in doc.tags('a')]
        for n,a in doc.elements:
            if n not in ('a','link','script','img'):continue
            ref=a.get('href',a.get('src',''))
            if not ref:continue
            dest=urljoin(canonical,ref)
            if dest.startswith(BASE[:-6]):
                u=urlparse(dest)
                key=unquote(u.path).removeprefix('/catcasa-rental-data/')
                path=OUT.parent/key
                if path.is_dir():path=path/'index.html'
                assert path.resolve().is_relative_to(OUT.parent.resolve())and path.is_file(),dest
                if path==page and u.fragment:assert u.fragment in ids
                local+=1
        meta={a.get('property',a.get('name')):a['content']for a in doc.tags('meta')if 'content'in a}
        assert meta['og:url']==canonical and meta['og:title']==w['tab']
        assert meta['og:description']==meta['description']==w['desc']
        name='after-m1-'+tag+'.png'
        assert meta['og:image']==meta['twitter:image']==BASE+name
        assert meta['og:image:alt']==meta['twitter:image:alt']==w['alt']
        assert all(str(i)in w['alt']for i in (650,132,111,44,76))
        img=(OUT/name).read_bytes()
        assert img[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',img[16:24])==(1200,630)
        graph={x['@type']:x for a,x in doc.scripts if a['type']=='application/ld+json'}
        assert set(graph)=={'Article','Dataset'}
        art=graph['Article'];ds=graph['Dataset']
        assert art['dateModified']==WHEN and art['url']==canonical and art['image']==BASE+name
        assert art['headline']==w['intro'] and art['description']==w['desc']
        assert ds['@id']==BASE+'#milano-20261230'and ds['inLanguage']==lang and ds['distribution']['sha256']==HASH
        assert ds['distribution']['contentUrl']==BASE+FILE and ds['distribution']['contentSize']==str(len(DATA))+' bytes'
        p,=[x for a,x in doc.scripts if a.get('id')=='sample']
        for cap in CAPS:
            g=COUNTS[cap]
            assert p['groups'][cap]==[[k,n,g['city']]for k,n in g.items()if k!='city']
            pairs=p['prices'][cap]
            assert len(pairs)==10
            for a,b in itertools.combinations(LINES,2):
                assert pairs[a+b]==[g[a],g[b],g[a]+g[b]-g[a+'+'+b]]
        assert w['scope']in s and w['warning']in s
    print(json.dumps(dict(prefix=BASE,files=len(COPY),counts=len(CAPS)*32,monthlyPairs=len(CAPS)*10,relativeReferences=local,sha256=HASH),indent=2))
if __name__=='__main__':main()
