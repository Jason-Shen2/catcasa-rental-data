"""Expand the frozen, non-overlapping price intervals to inclusive ceilings."""
from pathlib import Path
from urllib.parse import urlencode
import csv,hashlib,io,json,re
from itertools import accumulate
from collections import Counter
from library.model import DOCS,HOST,SITE,PROJECT,PUBLISHER,EDITIONS,path,language
HERE=Path(__file__).resolve().parent
slug='budget-steps'
out=DOCS/slug
base=SITE+slug+'/'
day='2027-01-01'
observed=day+'T11:53:53Z'
stamp='2027-01-01T12:43:00Z'
tags=('en','zh','ja','it','es','de','fr','pt','nl','ko','zh-hant','id')
name={tag:EDITIONS[tag][1] for tag in tags}
# Area key and two inclusive monthly caps. The initial question is about a private room.
features={
 'en':('porto',700,800),'zh':('tokyo',60000,70000),'ja':('tokyo',70000,80000),
 'de':('stuttgart',800,900),'it':('milan',900,1000),'es':('madrid',700,800),
 'pt':('porto',700,800),'fr':('paris',900,1000),'nl':('bruxelles',1200,1300),
 'ko':('osaka',50000,60000),'zh-hant':('berlin',700,800),'id':('lisbon',500,600)}
def text(t):return json.loads((HERE/'locales'/(t+'.json')).read_bytes())
def origin(t):return base+path(t)
def prefix(t):return './'if t=='en'else'../'
def sound(t):return out/path(t)/'index.html'
def caps(cc):return list(range(30000,130001,10000)if cc=='JP'else range(300,2001,100))
def kinds(cc):return ('room','furnished','shared-room')if cc=='JP'else('room','studio','apartment')
def currency(cc):return 'JPY'if cc=='JP'else'EUR'
def asset(t):return 'example-'+t+'.png'
def data():
    raw=(HERE/'bins.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='ec9c1871045f7e96a3fde029db5bd6481606bde73094dda5ed6b300fb85b1114'
    d=json.loads(raw)
    result={}
    for k,v in d.items():
        assert re.fullmatch('[a-z0-9-]+',k)and set(v)=={'cc','bins'}
        c=v['cc']
        q=caps(c)
        z=len(q)
        series={}
        assert set(v['bins'])<=set(kinds(c))
        for p in kinds(c):
            raw=v['bins'].get(p,[0]*(z+1))
            assert len(raw)==z+1 and all(type(i)is int and i>=0 for i in raw)
            series[p]=list(accumulate(raw))
        series['all']=[sum(row)for row in zip(*series.values(),strict=True)]
        assert series['all'][-1]>=30
        result[k]=dict(cc=c,values=series)
    assert len(result)==110 and set(features)==set(tags)
    assert Counter(a['cc']for a in result.values()).keys()=={'AT','BE','DE','ES','FR','IT','JP','PT'}
    assert sum(x['values']['all'][-1] for x in result.values())==32890
    return result
places=data()
def measure(k,low,high,g='room'):
    a=places[k]
    v=a['values']
    q=caps(a['cc'])
    i,j=q.index(low),q.index(high)
    assert i<j and g in v
    deltas={t:r[j]-r[i] for t,r in v.items()}
    nxt=next((m for m in range(j+1,len(q))if v[g][m]>v[g][j]),None)
    return dict(k=k,cc=a['cc'],lo=low,hi=high,kind=g,delta=deltas,
                first=v[g][i],second=v[g][j],old=v['all'][i],new=v['all'][j],
                next=None if nxt is None else q[nxt],gain=0 if nxt is None else v[g][nxt]-v[g][j],
                total=v['all'][-1],categoryTotal=v[g][-1],tail=v[g][-1]-v[g][-2])
def search(k,cap,g,t):
    a=places[k]
    c=a['cc']
    assert cap in caps(c) and g in a['values'] and t in tags
    p=dict(term='long',max=cap)
    if g!='all':
        if c=='JP':p['query']={'furnished':'furnished apartment','room':'個室','shared-room':'相部屋'}[g]
        else:p['types']='one-bedroom,multi-bedroom'if g=='apartment'else g
    p['lang']=EDITIONS[t][-1]
    return HOST+{'milan':'/explore','paris':'/paris'}.get(k,'/cities/'+k)+'?'+urlencode(p)
def default(k):
    return (60000,70000)if places[k]['cc']=='JP'else (700,800)
def steps():
    f=io.StringIO(newline='')
    writer=csv.writer(f,lineterminator='\r\n')
    writer.writerow(['observed_utc','area_id','country','currency','monthly_ceiling_inclusive','all','room','studio','apartment','furnished','shared_room','all_at_any_price'])
    for k,a in places.items():
        c=a['cc']
        v=a['values']
        for i,m in enumerate(caps(c)):
            writer.writerow([observed,k,c,currency(c),m]+[v[p][i] if p in v else '' for p in ['all','room','studio','apartment','furnished','shared-room']]+[v['all'][-1]])
    return f.getvalue().encode()
def summary():
    s={}
    for key in ('EUR','JPY'):
        sub=[(k,a)for k,a in places.items()if currency(a['cc'])==key]
        stats=Counter(areas=len(sub),ads=sum(a['values']['all'][-1]for k,a in sub))
        for k,a in sub:
            q=caps(a['cc'])
            eligible=a['values']['room'][-1]>0
            stats['areasWithRooms']+=int(eligible)
            for x,y in zip(q,q[1:]):
                r=measure(k,x,y)
                stats['pairs']+=1
                if r['new']==r['old']:continue
                stats['more']+=1
                stats['sameRooms']+=int(r['first']==r['second'])
                if eligible:
                    stats['moreWithRooms']+=1
                    stats['sameWithRooms']+=int(r['first']==r['second'])
        s[key]=dict(stats)
    return s
if __name__=='__main__':
    print(json.dumps(summary(),sort_keys=True))
    print(len(steps()),len(steps().splitlines())-1)
