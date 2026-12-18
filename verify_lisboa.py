"""Check the published Lisbon aggregates, transfer rules and map with the Python standard library."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations, product
from math import asin, cos, radians, sin, sqrt
import csv
import json
import sys

FILES = ['campus', 'stations', 'sequences', 'distances', 'campus-counts', 'two-sites', 'station-choices']
BUDGETS = {'550': 8, '600': 13, '650': 14, '750': 17, 'any': 20}
RADII = (500, 650, 800, 1000)
LIMITS = (0, 4, 8, 17)


def read(base, name):
    with (base / (name + '.csv')).open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def distance(a, b):
    y, x, v, u = map(radians, (a[1], a[0], b[1], b[0]))
    return 12742000 * asin(sqrt(sin((y-v)/2)**2 + cos(y)*cos(v)*sin((x-u)/2)**2))


def verify(base):
    if not __debug__:
        raise RuntimeError('Run Python without -O to enable checking.')
    def coords(r):
        return float(r['longitude']), float(r['latitude'])
    tables = [read(base, f) for f in FILES]
    assert list(map(len, tables)) == [10, 50, 56, 33, 800, 3600, 1904]
    campuses, stations, trips, distances, counts, two, choices = tables
    sites = {r['site']: coords(r) for r in campuses}
    stops = {r['station']: coords(r) for r in stations}
    assert len(sites) == 10 and len(stops) == 50
    assert all(-10 < x < -9 and 38 < y < 39 for x, y in [*sites.values(), *stops.values()])
    assert all(r['source'].startswith('https://') for r in campuses)
    all_lines = defaultdict(list)
    for r in trips:
        assert r['station'] in stops and int(r['stop_number']) == len(all_lines[r['route']]) + 1
        all_lines[r['route']].append(r['station'])
    assert {code:len(seq) for code,seq in all_lines.items()} == {'A':18, 'B':13, 'C':13, 'D':12}
    for station in stations:
        assert station['lines'].split('+') == sorted(k for k,v in all_lines.items() if station['station'] in v)
    assert Counter(len(s['lines'].split('+')) for s in stations) == {1:44, 2:6}
    gaps = {(s,t): distance(y,x) for s,y in sites.items() for t,x in stops.items()}
    assert {(r['site'],r['station']) for r in distances} == {k for k,n in gaps.items() if n <= 1000}
    for r in distances:
        n = gaps[r['site'],r['station']]
        assert abs(float(r['metres']) - n) <= 0.051
        assert all(int(r['radius_' + str(m)]) == (n <= m) for m in RADII)
    def near(k,m):
        return {s for s in stops if gaps[k,s] <= m}
    def numbers(row, labels):
        return tuple(int(row[n]) for n in labels.split())
    indexed = {}
    for r in counts:
        k, b = r['site'], r['max_eur']
        m, h, size, endpoints, direct, ride, both, n, p, fresh, fp = numbers(r,
            'metres max_stops sample stations direct ride both unique_ads unique_points without_older points_without_older')
        assert size == BUDGETS[b] and endpoints == len(near(k,m))
        assert 0 <= both <= min(direct, ride) and n == direct + ride - both <= size
        assert 0 <= fp <= min(p, fresh) and p <= min(n,8) and fresh <= n
        assert n - fresh <= 3 and p - fp <= n - fresh
        assert h or not ride
        assert endpoints or not ride
        indexed[k,b,m,h] = (direct, ride, n, p, fresh, fp)
    assert set(indexed) == set(product(sites, BUDGETS, RADII, LIMITS))
    for values in (BUDGETS, RADII, LIMITS):
        i = 1 if values is BUDGETS else 2 if values is RADII else 3
        for k, row in indexed.items():
            j = list(values).index(k[i])
            if j:
                prev = indexed[k[:i]+(list(values)[j-1],)+k[i+1:]]
                assert all(a <= b for a,b in zip(prev,row))
                if i == 3:
                    assert row[0] == prev[0]
    pairs = {}
    for r in two:
        a, b, cap = r['first'], r['second'], r['max_eur']
        m,h,x,y,both,union,p,fresh = numbers(r,
            'metres max_stops ads_first ads_second shared either shared_points shared_without_older')
        ax, ay = indexed[a,cap,m,h], indexed[b,cap,m,h]
        assert x == ax[2] and y == ay[2]
        assert 0 <= both <= min(x,y) and x + y - both == union <= BUDGETS[cap]
        assert 0 <= p <= min(ax[3],ay[3],both) and 0 <= fresh <= min(ax[4],ay[4],both)
        pairs[a,b,cap,m,h] = (both,union,p,fresh)
    assert set(pairs) == {(a,b,c,m,h) for a,b in combinations(sites,2)
                          for c,m,h in product(BUDGETS,RADII,LIMITS)}
    groups = defaultdict(dict)
    for r in choices:
        k, cap, t = r['site'], r['max_eur'], r['exit_station']
        a,b,n,ride,p,unique,fresh,direct,combined = numbers(r,
            'home_m campus_m stations ride unique_points only_here ride_without_older direct combined')
        assert n == len(near(k,b))
        assert direct == indexed[k,cap,min(a,b),0][0]
        assert max(direct,ride) <= combined <= min(direct+ride, BUDGETS[cap])
        assert 0 <= max(unique,p,fresh) <= ride and 0 <= min(unique,p,fresh)
        if a == b and t == 'any':
            assert (ride,combined) == indexed[k,cap,a,8][1:3]
        groups[k,cap,a,b][t] = (ride,p,unique,fresh,direct,combined)
    assert len(groups) == 10 * 4 * 4 * 4
    for (k, cap, a, b), group in groups.items():
        exits = near(k,b)
        assert set(group) == exits | {'any'}
        n = group['any'][0]
        assert sum(group[t][2] for t in exits) <= n <= sum(group[t][0] for t in exits)
        assert all(group[t][0] <= n for t in exits)
        if len(exits) == 2:
            assert sum(group[t][0]+group[t][2] for t in exits) == 2*n
    assert indexed['nova','650',650,8] == (0,10,10,3,8,3)
    assert pairs['nova','ucp','650',650,8] == (5,10,2,5)
    assert groups['nova','650',500,500]['any'][0] == 4
    assert groups['nova','650',500,650]['SS'][2] == 6
    assert groups['nova','650',500,650]['any'][0] == 10
    geo = json.loads((base / 'lisboa.umap').read_text(encoding='utf-8'))
    layers = geo['layers']
    assert list(map(lambda l:len(l['features']), layers)) == [1,1,1,1,1,1,50,10]
    for src, group in [(stops, layers[6]), (sites, layers[7])]:
        assert set(src.values()) == {tuple(f['geometry']['coordinates']) for f in group['features']}
    for item, path in zip(layers[2:6], all_lines.values()):
        assert item['features'][0]['geometry']['coordinates'] == [list(stops[x]) for x in path]
    for layer, radius in zip(layers, (650,500)):
        line = layer['features'][0]['geometry']['coordinates'][0]
        assert line[0] == line[-1] and len(line) == 145
        assert all(abs(distance(pt, sites['nova'])-radius)<.01 for pt in line)
    return tables


if __name__ == '__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent / 'docs' / 'lisboa')
    print('Verified 10 sites, 50 stations, 4 lines, 800 filters, 3,600 comparisons and 1,904 station rows.')
