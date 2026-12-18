"""Offline reconciliation of public tables. The UI uses reported rent lines, never a fitted daily rate."""
from pathlib import Path
from datetime import date, timedelta
from itertools import combinations
from collections import Counter
import csv

BASE = Path(__file__).resolve().parent / 'docs' / 'valencia-dates'
DAYS = [1, 8, 14, 15, 16, 17, 23, 30]
KINDS = ['apartment', 'studio']
PRICES = {'apartment': 1860, 'studio': 1400}


def read(name):
    with (BASE / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def check():
    sources = read('minimum')
    assert len(sources) == len({s['source'] for s in sources}) == 7
    assert Counter(r['type'] for r in sources) == {'apartment': 4, 'studio': 3}
    assert Counter(r['minimum_months'] for r in sources) == {'1': 2, '2': 1, '3': 4}
    assert all(s['maximum_months'] == '11' for s in sources)
    base = {s['type']: s for s in sources if s['minimum_months'] == '1'}
    assert set(base) == set(KINDS)
    assert [s['source'].split('/')[-1] for s in sources if s['catcasa_eur'] != s['spacest_eur']] == ['127512']
    assert base['apartment']['catcasa_eur'] == '1850'
    assert [base[k]['check_in'] for k in KINDS] == ['fortnightly', 'daily']
    assert all(base[k]['check_out'] == 'daily' for k in KINDS)
    assert all(int(base[k]['spacest_eur']) == PRICES[k] for k in KINDS)
    payments = read('rent')
    assert len(payments) == 18
    totals = {k: {} for k in KINDS}
    may_only = {}
    for r in payments:
        k = r['type']
        start, end, billed, header = [date.fromisoformat(r[c]) for c in
                                      ('selected_start', 'selected_end', 'first_billed', 'summary_end')]
        assert header == end + timedelta(days=1)
        assert (start.year, start.month) == (2027, 5)
        assert end in (date(2027, 5, 31), date(2027, 6, 30))
        assert r['protection_fee'] == 'not_quoted'
        assert int(r['advance_eur']) == PRICES[k]
        assert int(r['deposit_eur']) == {'apartment': 700, 'studio': 900}[k]
        first = start.day if k == 'studio' else (1 if start.day < 16 else 16)
        assert billed == date(2027, 5, first)
        may, june, total = int(r['may_eur']), int(r['june_eur'] or 0), int(r['rent_eur'])
        assert total == may + june
        if end.month == 5:
            assert not r['june_eur'] and start.day == 1
            may_only[k] = total
        else:
            assert june == PRICES[k]
            totals[k][start.day] = {'first': first, 'may': may, 'june': june, 'rent': total}
    assert may_only == PRICES
    for k, expected in zip(KINDS, ([1860]*4 + [960]*4, [1400, 1084, 813, 768, 723, 678, 407, 91])):
        assert sorted(totals[k]) == DAYS
        assert [totals[k][d]['may'] for d in DAYS] == expected
    changes = read('moves')
    seen = set()
    for row in changes:
        k = row['type']
        x, y = int(row['earlier_may_day']), int(row['later_may_day'])
        seen.add((k, x, y))
        t, u = totals[k][x]['rent'], totals[k][y]['rent']
        assert [int(row[key]) for key in ('earlier_eur', 'later_eur', 'difference_eur')] == [t, u, t-u]
        nights = int(row['nights'])
        assert nights == y-x and t >= u
        limit = int(row['nightly_limit_cents'])
        assert u*100 + nights*limit <= t*100 < u*100 + nights*(limit+1)
        assert int(row['net_eur_at_80_per_night']) + u + 80*nights == t
    assert len(changes) == 56
    assert seen == {(k, a, b) for k in KINDS for a, b in combinations(DAYS, 2)}
    return totals


if __name__ == '__main__':
    check()
    print('Checked seven ads, 18 schedules and 56 pairs of dates.')
