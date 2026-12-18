"""Reproduce the campus/metro unions from previously released CatCasa aggregates."""
from collections import Counter
from csv import DictReader, writer
import hashlib
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit,parse_qs

D=Path(__file__).resolve().parent/'docs'
HERE=D/'milan-cross'
NEW='milan-campus-after-metro-2026-12-17.csv'
PRICES='milan-campus-metro-2026-12-17.csv'
METRO='milan-metro-overlap-2026-12-17.csv'
LINES=['M'+str(i) for i in range(1,6)]
CAMPUS={
 'bicocca':'Milano-Bicocca','bocconi':'Bocconi','brera-academy':'Brera · Palazzo',
 'cattolica':'Cattolica · Milano','civica-jazz':'Civica · Jazz e CEM','civica-simonetta':'Civica · Villa Simonetta',
 'conservatorio-verdi':'Conservatorio Verdi','ied-sciesa':'IED · Sciesa','marangoni-design':'Marangoni · Design',
 'naba':'NABA','polimi-bovisa':'Polimi · Bovisa','polimi-leonardo':'Polimi · Leonardo','statale':'Statale · Centrale'}
HEADER='date_utc campus_filter campus_name line city_room_ads campus_ads metro_ads both add_campus_after_line add_line_after_campus either neither'.split()
DATE='2026-12-17'
CAPS='all 500 550 600 650 675 700 750 800 850 900'.split()


def read(path):
    with path.open(newline='',encoding='utf-8') as f:
        return list(DictReader(f))


def verify(emit=False):
    groups=read(D/'metro/milan-filters.csv')
    samples={parse_qs(urlsplit(r['area_url']).query).get('location',[r['name']])[0]:r for r in groups}
    matrix={r['campus_filter']:r for r in read(D/'data/campus-and-line.csv')}
    totals=read(D/'data/campus-coverage.csv')
    assert totals[0]['ceiling_eur']=='all'
    MAX=int(totals[0]['city_room_ads'])
    assert MAX==56 and sum(int(v['distinct_room_ads']) for v in matrix.values())==int(totals[0]['filter_hits'])==82
    assert int(totals[0]['in_any'])==40
    assert matrix.keys()==CAMPUS.keys() and samples.keys()==(matrix.keys()|set(LINES))
    assert matrix=={r['campus_filter']:r for r in read(D/'metro/campus-and-line.csv')}
    cases={}
    for code,name in CAMPUS.items():
        n=int(matrix[code]['distinct_room_ads'])
        assert n==int(samples[code]['rooms_explicit_milan'])
        for line in LINES:
            m=int(samples[line]['rooms_explicit_milan'])
            common=int(matrix[code][line])
            newC=n-common
            newM=m-common
            union=newM+n
            assert 0<=common<=min(n,m) and union<=MAX and union==m+newC
            cases[(code,line)]=[DATE,code,name,line,MAX,n,m,common,newC,newM,union,MAX-union]
    assert len(cases)==65
    if emit:
        with (HERE/NEW).open("w",encoding='utf-8',newline='')as f:
            w=writer(f,lineterminator='\n')
            w.writerow(HEADER)
            w.writerows(cases.values())
    published=read(HERE/NEW)
    assert len(published)==65
    assert all(list(row.values())==list(map(str,calc))for row,calc in zip(published,cases.values()))
    outcome=Counter("none" if not c[8]else "all" if c[8]==c[5]else "some" for c in cases.values())
    assert outcome=={'none':15,'all':23,'some':27}
    for row in published:
        get=lambda k:int(row[k])
        assert get('both')+get('add_line_after_campus')==get('metro_ads')
        assert get('both')+get('add_campus_after_line')==get('campus_ads')
        assert sum(get(k) for k in ['both','add_line_after_campus','add_campus_after_line','neither'])==get('city_room_ads')
    assert cases[('bocconi','M2')][5:]==[9,16,7,2,9,18,38]
    assert cases[('bicocca','M5')][8:10]==[0,13]
    assert cases[('ied-sciesa','M2')][8:10]==[8,16]
    prices=read(HERE/PRICES)
    source={(r['scope'],r['area'],r['unit']):r for r in read(D/'data/asking-rents.csv')if r['scope'] in ('campus','metro')}
    assert len(prices)==len(source)==52
    seen=set()
    fields={'room':'rooms_explicit_milan','studio':'studios_explicit_milan','apartment':'apartments_explicit_milan'}
    for row in prices:
        key=(row['scope'],row['area'],row['listing_type'])
        q=parse_qs(urlsplit(row['live_search']).query)
        ref=(q.get('lines') or q.get('location'))[0]
        n=int(row['ads'])
        assert n==int(samples[ref][fields[row['listing_type']]]) and n>=3
        assert bool(row['median_ask'])==(n>=5) and row['observed_utc']==DATE
        alt=source[key]
        assert [row[x] for x in ['currency','provider','ads','min_ask','median_ask','max_ask']]==[alt[x]for x in ['currency','provider','ads','minimum','median','maximum']]
        seen.add((ref,row['listing_type']))
    omitted={(ref,kind,int(r[slot]))for ref,r in samples.items()for kind,slot in fields.items()if (ref,kind)not in seen}
    assert omitted=={('brera-academy','room',1),('bicocca','studio',2)}
    metro=read(HERE/METRO)
    counts={(r['ceiling_eur'],r['lines']):r for r in read(D/'metro/line-groups.csv')}
    assert len(metro)==110
    assert {(r['ceiling_eur'],r['line_a'],r['line_b'])for r in metro}=={(cap,a,b)for cap in CAPS for a,b in combinations(LINES,2)}
    for row in metro:
        cap,a,b=(row[k]for k in ['ceiling_eur','line_a','line_b'])
        city,x,y,j,u,left,right,neither=(int(row[n])for n in list(row)[4:])
        assert row['date_utc']==DATE and x+y-j==u and left+j==x and right+j==y and u+neither==city
        for key,value in [(a,x),(b,y),(a+'+'+b,u)]:
            assert value==int(counts[(cap,key)]['distinct_ids']) and city==int(counts[(cap,key)]['city_room_ads'])
        assert min(left,right,j,neither)>=0
    print('Recomputed 65 ordered comparisons, 52 asking-rent rows and 110 metro-pair rows. Two small groups have no price rows.')
    return samples,cases,prices,metro


if __name__=='__main__':
    verify()
    for name in [NEW,PRICES,METRO]:
        print(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),name)
