"""Offline release tests, Python standard library only. Run after render.py."""
import hashlib
from .model import *
from .build import page,lines,listings,img
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urljoin,urlsplit
from html.parser import HTMLParser
from zoneinfo import ZoneInfo
from revisions.sitemap import fingerprint
from .cards import alt

class Read(HTMLParser):
    def __init__(self,source):
        super().__init__()
        self.tags=[]
        self.ids=set()
        self.feed(source)
        self.close()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id']and a['id']not in self.ids,a['id']
            self.ids.add(a['id'])
        assert not any(k.startswith('on')for k in a)
        self.tags.append((tag,a))
    def pick(self,tag,**attrs):
        return [a for k,a in self.tags if k==tag and all(a.get(f)==v for f,v in attrs.items())]

estimates={
    'sodai-n':(62000,70000,6500,254500,286500),
    'sodai-s':(71000,71000,6500,290500,290500),
    'hoshien-3':(91800,94800,16800,384000,396000),
    'hoshien-5':(75100,89100,16800,317200,373200),
    'nishi-r':(83000,83000,23143,355143,355143),
    'nishi-l':(98000,98000,28643,420643,420643)}
def check_prices():
    rows=list(csv.DictReader((out/'waseda-example.csv').read_text().splitlines()))
    assert len(rows)==6 and list(estimates)==list(keys)
    assert csvdata()==(out/'waseda-example.csv').read_text()
    assert [category([1,2],i) for i in (0,1,2)]==['over','partial','under']
    for i,k in enumerate(keys):
        e=estimates[k]
        n=numbers(k)
        assert n['monthly']+[n['other']]+n['four']==list(e)
        row=rows[i]
        assert row['room_group']==k and row['currency']=='JPY'and row['observed']==checked
        assert row['details']==sites[1+i//2] and row['method']==base+'#method'
        assert tuple(map(int,list(row.values())[5:10]))==e
        for electricity in (0,1,1500,3000,4000,19000,99999):
            m=[n+(electricity-power if i==2 else 0)for n in e[:2]]
            for boundary in (*m,1,999999):
                for limit in {boundary,max(boundary-1,1),min(boundary+1,999999)}:
                    n=numbers(k,electricity,limit)
                    assert n['monthly']==m and n['four']==[x*4+e[2]for x in m]
                    assert n['category']==('under'if limit>=m[1]else 'over'if limit<m[0]else 'partial')
        assert not any(str(s).startswith(('=','+','-','@'))for s in row.values())
    assert prices['sodai-s']['rent'][0]//30*5==10500
    assert estimates['hoshien-5'][0]-estimates['sodai-n'][0]==13100
    assert prices['hoshien-5']['rent'][0]-prices['sodai-n']['rent'][0]==-2000
    assert [max(estimates[k][1]for k in keys[i:i+2])for i in (0,2,4)]==[71000,94800,98000]
    return len(rows)
def calendar(t):
    raw=(sound(t).parent/'application.ics').read_bytes()
    assert raw==ics(t,text(t)).encode() and raw.endswith(b'\r\n')
    assert all(len(ln)<=75 and b'\n'not in ln for ln in raw.split(b'\r\n'))
    c=raw.decode().replace('\r\n ','')
    assert c.count('BEGIN:VEVENT')==c.count('END:VEVENT')==2
    assert not re.search(r'(?:ORGANIZER|ATTENDEE|RRULE|METHOD|TRIGGER|VALARM|REQUEST|ATTACH)',c)
    assert re.findall('DTSTART:(\\S+)',c)==list(dates)
    assert c.count('URL:'+sites[8])==2
    for when,jst,ny in zip(dates,['2027-01-25 10','2027-02-05 10'],['2027-01-24 20','2027-02-04 20']):
        z=datetime.strptime(when,'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
        for city,local in [('Asia/Tokyo',jst),('America/New_York',ny),('Europe/Paris',jst[:-2]+'02'),('Europe/Rome',jst[:-2]+'02')]:
            assert z.astimezone(ZoneInfo(city)).strftime('%Y-%m-%d %H')==local
    return hashlib.sha256(raw).hexdigest()
def verify():
    assert __debug__
    count=check_prices()
    html=(DOCS/'index.html').read_text()
    sm=ET.fromstring((DOCS/'sitemap.xml').read_bytes())
    urls=[r.findtext('{*}loc')for r in sm]
    assert len(urls)==len(set(urls))
    result={}
    for t in tags:
        w=text(t)
        body=sound(t).read_text()
        assert body==page(t) and len(w['intro'])<230
        assert 'undefined'not in body and 'NaN' not in body
        d=Read(body)
        assert len(d.pick('h1'))==1 and len(d.pick('h4'))==6 and len(d.pick('details'))==6
        assert d.pick('html')==[{'lang':language(t)}]
        assert d.pick('link',rel='canonical')==[{'href':origin(t),'rel':'canonical'}]
        assert {r['hreflang']:r['href']for r in d.pick('link',rel='alternate') if 'hreflang'in r}=={**{language(k):origin(k)for k in tags},'x-default':base}
        assert {a['href']for a in d.pick('a') if 'hreflang'in a}=={origin(k)for k in tags}
        assert d.pick('meta',name='description')[0]['content']==w['intro']
        assert d.pick('meta',property='og:image:alt')[0]['content']==alt(t)
        assert d.pick('meta',property='og:image')[0]['content']==img(t)
        png=(out/('waseda-'+t+'.png')).read_bytes()
        assert png[:8]==b'\x89PNG\r\n\x1a\n'and int.from_bytes(png[16:20],'big')==1200 and int.from_bytes(png[20:24],'big')==630
        assert d.pick('div',**{'class':'inputs','hidden':None}) and not d.pick('form')
        assert len(d.pick('a',download=None))>=2
        assert len([a for a in d.pick('a')if 'download'in a])==2
        a=json.loads(re.search(r'<script type="application/ld\+json">(.+?)</script>',body)[1])
        assert a['url']==origin(t)and a['citation']==links(t)and a['author']['name']=='CatCasa'
        assert a['datePublished']==stamp and a['inLanguage']==language(t)
        assert origin(t)in urls and 'waseda-exchange/'+path(t)+'"'in html
        hrefs={a['href']for a in d.pick('a')}
        assert {listings(t),market(t)+'#waseda-application',lines(t),*links(t)}<=hrefs
        assert all(x in d.ids for x in ('dates','method','fees','budget','august'))
        assert all(a[1:]in d.ids for a in hrefs if a.startswith('#'))
        for href in hrefs:
            url=urljoin(origin(t),href)
            assert url.startswith((SITE,directory,PROJECT,HOST+'/'))
            if url.startswith(SITE):
                p=urlsplit(url[len(SITE):])
                local=DOCS/p.path
                if local.is_dir():local=local/'index.html'
                assert local.is_file()
                if p.fragment:assert 'id="'+p.fragment+'"' in local.read_text()
        for file in [DOCS/'studies.xml',DOCS/'feeds'/(t+'.xml')]:
            items=ET.fromstring(file.read_bytes()).findall('{*}entry')
            matching=[e for e in items if e.findtext('{*}id')==origin(t)]
            assert len(matching)==1
            assert matching[0].findtext('{*}title')==w['title']+' | CatCasa'
            assert matching[0].findtext('{*}summary')==w['intro']
        part=origin(t).removeprefix(SITE)
        fp,files=fingerprint(part)
        assert len(files)==4 and part+'application.ics'in files
        result[t]={'calendar':calendar(t),'fingerprint':fp,'links':len(hrefs)}
    assert len({x['calendar']for x in result.values()})==len(tags)
    return dict(rows=count,pages=result,sitemap=len(urls))
if __name__=='__main__':print(json.dumps(verify(),indent=2))
