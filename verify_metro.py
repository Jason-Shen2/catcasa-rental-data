"""Check every Milan metro line combination against the other published tables.
Run with Python 3.9+ and pass the folder with the six CSVs as the first argument.
"""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from csv import DictReader
import sys


def verify(folder):
    def read(name):
        with (folder / name).open(encoding="utf8", newline="") as file:
            return list(DictReader(file))

    lines = tuple('M' + str(i) for i in range(1, 6))
    universe = frozenset(lines)
    sets = [frozenset(x) for k in range(1,6) for x in combinations(lines,k)]
    thresholds = '500 550 600 650 675 700 750 800 850 900 all'.split()
    groups = defaultdict(dict)
    for row in read('line-groups.csv'):
        k = row['ceiling_eur']
        picked = frozenset(row['lines'].split('+'))
        assert k in thresholds and picked in sets
        assert picked not in groups[k] and int(row['line_count']) == len(picked)
        assert row['lines'] == '+'.join(sorted(picked))
        groups[k][picked] = {key:int(row[key]) for key in
            ('city_room_ads','matches','distinct_ids','repeat_matches','outside_group')}
    assert sum(map(len,groups.values())) == 341
    pairs = {(r['ceiling_eur'], frozenset((r['line_a'],r['line_b']))):r for r in read('line-pairs.csv')}
    assert len(pairs) == 100
    matrix = {r['line']:r for r in read('common-ads.csv')}
    exact = {frozenset(r['exact_line_set'].split('+')):int(r['distinct_room_ads']) for r in read('line-sets.csv')}
    previous = {}
    for cap in thresholds:
        g = groups[cap]
        maximum = g[universe]['distinct_ids']
        assert set(g) == set(sets) and g[universe]['outside_group'] == 0
        # All ads have a line in this sample. Taking the complement of the opposite
        # union gives the count assigned only to subsets of a chosen group.
        only = {}
        for picked in sets:
            covered = g[universe-picked]['distinct_ids'] if universe-picked else 0
            exact_n = maximum - covered - sum(n for s,n in only.items() if s < picked)
            assert exact_n >= previous.get(picked,0)
            only[picked] = exact_n
            if cap == 'all':
                assert exact_n == exact.get(picked,0)
        assert sum(only.values()) == maximum
        previous = only
        for picked,r in g.items():
            n = sum(n for s,n in only.items() if s & picked)
            hits = sum(n*len(s & picked) for s,n in only.items())
            assert r['city_room_ads'] == maximum and n == r['distinct_ids']
            assert hits == r['matches'] and hits - n == r['repeat_matches']
            assert maximum - n == r['outside_group']
            if len(picked) == 2:
                a,b = sorted(picked)
                count_a,count_b = [g[frozenset([i])]['distinct_ids'] for i in [a,b]]
                if cap == 'all':
                    assert [int(matrix[i][i]) for i in (a,b)] == [count_a,count_b]
                    assert int(matrix[a][b]) == int(matrix[b][a]) == hits - n
                else:
                    pair = pairs[(cap,picked)]
                    assert [int(pair[key]) for key in ('hits_a','hits_b','both','distinct_ids')] == [count_a,count_b,hits-n,n]
    areas = read('milan-filters.csv')
    assert len(areas) == 18
    for x in areas:
        assert int(x['term_all']) >= int(x['long_eur'])
        assert int(x['long_eur']) == int(x['long_without_city']) + int(x['long_explicit_milan'])
        n = int(x['rooms_explicit_milan'])
        assert int(x['long_explicit_milan']) == n + int(x['studios_explicit_milan']) + int(x['apartments_explicit_milan'])
        assert int(x['rooms_in_filter']) >= n
        assert bool(x['room_median_eur']) == (n >= 5)
        assert bool(x['room_min_eur']) == bool(x['room_max_eur']) == (n >= 3)
        if x['filter']=='lines':
            assert int(matrix[x['name']][x['name']]) == n
    campuses = read('campus-and-line.csv')
    assert len(campuses)==13 and len({x['campus_filter'] for x in campuses})==13
    for x in campuses:
        assert all(0<=int(x[k])<=min(int(x['distinct_room_ads']),int(matrix[k][k])) for k in lines)
    return True


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit("Run with assertions enabled.")
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent / "docs" / "metro")
    print("Checked 341 search combinations, 100 budget pairs, all five lines and 18 area counts.")
