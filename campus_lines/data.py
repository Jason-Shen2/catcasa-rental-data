"""Independent checks for every public row and both choices of first line."""
import csv, json, hashlib, re
from pathlib import Path
from collections import Counter
from urllib.parse import urlencode

HERE=Path(__file__).resolve().parent
DOCS=HERE.parent/'docs'
SITE='https://jason-shen2.github.io/catcasa-rental-data/'
ROOT=SITE+'campus-lines/'
OUT=DOCS/'campus-lines'
DAY='2026-12-29'
STAMP='2026-12-29T08:39:42Z'
CITY_URL={'milan':'explore','paris':'paris'}
PLANNERS={'milan':'https://www.atm.it/it/AltriServizi/Trasporto/Pagine/Mappe.aspx','paris':'https://www.iledefrance-mobilites.fr/le-reseau/plans'}
SERVICE={'milan':'ATM Milano','paris':'Île-de-France Mobilités'}
LAYOUT={'room':'room','studio':'studio','apartment':'one-bedroom,multi-bedroom'}
LIMITS={"room":[650,750,850,1000,1200,0],"studio":[1000,1250,1500,1750,2000,0],"apartment":[1500,1800,2200,2800,3500,0]}
EDITION={
 'en':('en','English','bocconi/room/850/M2/M4'),
 'it':('it','Italiano','polimi-leonardo/room/850/M3/M4'),
 'fr':('fr','Français','duperre-paris/studio/1750/M2/M14'),
 'zh':('zh-Hans','中文','marangoni-design/room/850/M3/M5'),
 'es':('es','Español','naba/room/850/M3/M1'),
 'de':('de','Deutsch','sorbonne-jussieu/studio/1750/M6/RER A'),
 'pt':('pt-PT','Português','bicocca/room/850/M1/M5'),
 'ja':('ja','日本語','brera-academy/room/850/M4/M5'),
 'nl':('nl','Nederlands','cnsmd-paris/room/1200/M3/RER E'),
}
HASHES={
 'campuses.json':'ef5ffca75c639709c3f1ae9e8efe53053c18a5abea5cce07120c56f98ee3241b',
 'samples.csv':'5639b478cfbe77eaf67aff3221ca4a80fbffe569ab01646946e5dd6b8c7b2552',
 'routes.csv':'7e99d3a07201ded9da11d1724d7819dadfe88aacf6236fe5972f0c80c550f38f',
 'pairs.csv':'27f96892b9906f62c1ee51e5f75e67a35df8909d0e7a86da5f4c1ebcb064247c'
}
def path(lang):return '' if lang=='en'else lang+'/'
def url(lang):return ROOT+path(lang)
def guide(lang):return lang if lang in ('en','fr','it','zh')else 'en'
def choices(lang):
    campus,unit,limit,a,b=EDITION[lang][2].split('/')
    return campus,unit,int(limit),a,b
def get_rows(filename):
    with (HERE/filename).open(encoding='utf8',newline='')as f:
        for item in csv.DictReader(f):
            assert item.pop('observed_utc')==DAY and None not in item
            city=item.pop('city')
            campus,layout,cap=item.pop('campus'),item.pop('home_type'),item.pop('max_eur')
            assert layout in LAYOUT and cap!='0' and int(cap or 0)in LIMITS[layout]
            yield (city,campus,layout,int(cap or 0)),item
def build_data():
    for k,h in HASHES.items():assert hashlib.sha256((HERE/k).read_bytes()).hexdigest()==h,k
    centres=json.loads((HERE/'campuses.json').read_text('utf8'))
    assert Counter(x['city'] for x in centres.values())=={'milan':13,'paris':6}
    for k,c in centres.items():
        assert re.fullmatch(r'[a-z-]+',k) and c['source'].startswith('https://') and c['place'] and c['name']
    samples={}
    for key,row in get_rows('samples.csv'):
        city,campus,layout,cap=key
        assert centres[campus]['city']==city and key not in samples
        n=int(row['campus_ads'])
        assert n>=10
        samples[key]={'total':n,'lines':{},'pairs':{}}
    for key,row in get_rows('routes.csv'):
        group=samples[key]
        lines=group['lines']
        code=row['line']
        count=int(row['ads'])
        assert code not in lines and re.fullmatch(r'M[1-9][0-4]?(?:bis)?|RER [A-E]',code)
        assert 10<=count<=group['total']and (group['total']==count or group['total']-count>=10)
        lines[code]=count
    for key,row in get_rows('pairs.csv'):
        group=samples[key]
        a,b=row.pop('line_a'),row.pop('line_b')
        assert a<b and (a,b)not in group['pairs']
        m={k:int(v)for k,v in row.items()}
        first,second,both=group['lines'][a],group['lines'][b],m['both']
        assert [first,second,group['total']]==[m['a_ads'],m['b_ads'],m['campus_ads']]
        assert first+second-both==m['either']<=group['total']
        assert m['a_only']==first-both and m['b_only']==second-both and m['neither']==group['total']-m['either']
        assert all(v==0 or v>=10 for v in m.values())
        assert sum(m[k]for k in ('a_only','b_only','both','neither'))==group['total']
        group['pairs'][a,b]=both
    assert (len(samples),sum(len(s['lines'])for s in samples.values()),sum(len(s['pairs'])for s in samples.values()))==(281,1237,2332)
    assert sum(bool(s['pairs'])for s in samples.values())==241
    for (city,school,t,cap),s in samples.items():
        for (other,where,k,d),larger in samples.items():
            if (city,school,t)!=(other,where,k)or(cap or 1e9)>=(d or 1e9):continue
            assert s['total']<=larger['total']
            for key in s['lines'].keys()&larger['lines'].keys():
                assert s['lines'][key]<=larger['lines'][key]
            for pair in s['pairs'].keys()&larger['pairs'].keys():
                assert s['pairs'][pair]<=larger['pairs'][pair]
    assert {key[1]for key,v in samples.items()if v['pairs']}==set(centres)
    return centres,samples
def options(s):
    combo=[]
    for (city,school,t,n),g in s.items():
        if not g['pairs']:continue
        lines=sorted(set(x for pair in g['pairs']for x in pair))
        combo.append([school,t,n,g['total'],[g['lines'][x]for x in lines],lines,
                      [[lines.index(a),lines.index(b),v]for (a,b),v in g['pairs'].items()]])
    return combo
def find(samples,city,school,t,limit,a,b):
    row=samples[city,school,t,limit]
    x,y=row['lines'][a],row['lines'][b]
    shared=row['pairs'][tuple(sorted((a,b)))]
    return dict(city=city,school=school,t=t,limit=limit,a=a,b=b,total=row['total'],first=x,second=y,
                both=shared,either=x+y-shared,extra=y-shared,one=x-shared,other=row['total']-x-y+shared)
def link(v,lang,mode='pair'):
    q={'location':v['school'],'term':'long','types':LAYOUT[v['t']]}
    if v['limit']:q['max']=v['limit']
    if mode=='first':q['lines']=v['a']
    if mode=='pair':q['lines']=','.join(sorted([v['a'],v['b']]))
    q['lang']=guide(lang)
    return 'https://catcasa.io/'+CITY_URL[v['city']]+'?'+urlencode(q)
def token(v):return '/'.join([v['school'],v['t'],str(v['limit']),v['a'].replace(' ','-'),v['b'].replace(' ','-')])
def examples(s):
    result=[]
    for _,key in sorted({(k[0],k[1])for k in s}):
        options_=[]
        for (city,school,unit,cap),r in s.items():
            if school!=key or not cap:continue
            for a,b in r['pairs']:
                v=find(s,city,school,unit,cap,a,b)
                options_.append(v)
        if not options_:continue
        def priority(x):
            target={'room':850,'studio':1750,'apartment':2800}[x['t']]
            return (-(x['extra']>0 and x['both']>0),-int(x['extra']>0),list(LAYOUT).index(x['t']),abs(x['limit']-target),-x['extra'],x['a'],x['b'])
        result.append(min(options_,key=priority))
    assert len(result)==19
    return result
