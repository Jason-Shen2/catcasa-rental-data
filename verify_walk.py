"""Check the Polimi walking data using only Python's standard library."""
import csv, json, math, sys
from pathlib import Path
from itertools import combinations

def read(d, name):
    with (d / (name + '.csv')).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def distance(a,b):
    x,y=map(math.radians,a)
    X,Y=map(math.radians,b)
    h=math.sin((y-Y)/2)**2+math.cos(y)*math.cos(Y)*math.sin((x-X)/2)**2
    return 12742017.6*math.asin(math.sqrt(h))

def verify(d):
    doors={r['gate']:r for r in read(d,'addresses')}
    assert list(doors)==['durando','lamasa','lambruschini','leonardo']
    metrics=read(d,'station-metrics')
    by_id={(r['gate'],r['osm_node']):r for r in metrics}
    assert len(by_id)==len(metrics)==56 and len({r['osm_node'] for r in metrics})==26
    public=json.loads((d/'station-walks.geojson').read_text(encoding='utf-8'))
    assert public['type']=='FeatureCollection' and len(public['features'])==112
    todo=set((g,n,way) for g,n in by_id for way in ('to_gate','to_station'))
    for item in public['features']:
        prop=item['properties']
        g,n,way=prop['gate'],prop['osm_node'],prop['direction']
        todo.remove((g,n,way))
        row=by_id[g,n]
        assert row['station']==prop['station']
        assert item['geometry']['type']=='LineString'
        path=item['geometry']['coordinates']
        assert len(path)>=2 and all(9.14<x<9.25 and 45.47<y<45.52 for x,y in path)
        a=(float(row['station_lon']),float(row['station_lat']))
        b=(float(doors[g]['longitude']),float(doors[g]['latitude']))
        assert abs(distance(a,b)-int(row['straight_metres']))<1
        if way=='to_station':a,b=b,a
        threshold=float(row['max_snap_metres'])+.5
        assert threshold<9 and max(distance(a,path[0]),distance(b,path[-1]))<threshold
        length=sum(distance(p,q) for p,q in zip(path,path[1:]))
        key='to_gate_' if way=='to_gate' else 'return_'
        assert prop['metres']==int(row[key+'metres']) and prop['seconds']==int(row[key+'seconds'])
        assert abs(length-prop['metres'])<max(5,.01*length)
        assert 0<prop['seconds']<3600
    assert not todo
    counts=read(d,'gate-counts')
    pairs=read(d,'gate-pairs')
    assert (len(counts),len(pairs))==(120,90)
    grouped={(r['gate'],r['rent_cap_eur'],int(r['minutes_each_way'])):r for r in counts}
    paired={(r['gate_a'],r['gate_b'],r['rent_cap_eur'],int(r['minutes_each_way'])):r for r in pairs}
    floors={'600':19,'650':27,'700':38,'750':43,'800':47,'all':56}
    for t in (10,15,20,25,30):
        for cap,total in floors.items():
            for g in doors:
                r=grouped[g,cap,t]
                assert int(r['city_ads'])==int(r['city_routed'])==total
                n=int(r['city_within_limit'])
                assert 0<=n<=total and 0<=int(r['city_near_limit'])<=total
                if r['campus_ads']:
                    local=int(r['campus_ads'])
                    assert 5<=local<=total and int(r['campus_routed'])==local
                    assert 0<=int(r['campus_near_limit'])<=local
                    assert 0<=int(r['campus_within_limit'])<=min(n,local)
                    assert n==int(r['campus_within_limit'])+int(r['city_matches_outside_campus'])
                else:
                    assert cap=='600' or (g,cap)==('leonardo','650')
                    assert all(r[k]=='' for k in list(r)[7:])
                if t>10:assert n>=int(grouped[g,cap,t-5]['city_within_limit'])
                for c,smaller in floors.items():
                    if smaller<total:assert n>=int(grouped[g,c,t]['city_within_limit'])
            for i,j in combinations(list(doors)[:3],2):
                p=paired[i,j,cap,t]
                a,b=(int(grouped[k,cap,t]['city_within_limit']) for k in (i,j))
                inside,either=int(p['within_both']),int(p['within_either'])
                assert int(p['city_ads'])==int(p['city_routed'])==total
                assert 0<=inside<=min(a,b) and a+b-inside==either<=total
    assert [int(grouped[k,'all',20]['city_within_limit']) for k in doors]==[1,4,4,5]
    assert [int(grouped[k,'700',20]['city_within_limit']) for k in doors]==[1,4,4,5]
    assert all(grouped[k,'all',20]['city_near_limit']=='0' for k in doors)
    assert paired['durando','lamasa','700',20]['within_both']=='1'
    assert [int(grouped['lambruschini','all',30][k]) for k in ('city_within_limit','campus_within_limit','city_near_limit')]==[6,5,4]
    print('Checked 26 map points, 4 street addresses, 112 station routes, 120 room comparisons and 90 address pairs.')

if __name__=='__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'docs'/'polimi-walk')
