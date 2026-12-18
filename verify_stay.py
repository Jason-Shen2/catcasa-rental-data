"""Recompute every Tokyo study-period table from the anonymous monthly quotes."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import median
from itertools import product
from bisect import bisect_right
import csv
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE if (HERE / 'price-groups.csv').exists() else HERE / 'docs' / 'tokyo-stay'
TYPES = ('apartment', 'private', 'dorm', 'semi')
WALK = ('5', '10', '15', 'any')
BANDS = {'up_to_5': 5, 'from_6_to_10': 10, 'from_11_to_15': 15, 'above_15': 16, 'unknown': None}
FEES = {'apartment': (50000, 50000, 55000), **{k: (30000, 15000, 16500) for k in TYPES[1:]}}
CEILINGS = [str(v) for v in range(40000, 150001, 5000)] + ['any']
MONTHS = list(range(1, 13))
FILES = ('price-groups', 'term-budgets', 'term-medians')


def read(base, name):
    with (base / (name + '.csv')).open(encoding='utf-8', newline='') as fp:
        rows = list(csv.reader(fp))
    assert len(set(rows[0])) == len(rows[0]) and all(len(x) == len(rows[0]) for x in rows)
    return rows[1:]


def verify(base=BASE):
    if not __debug__:
        raise ValueError('Run without -O to enable checks')
    prices, counts, middle = [read(base, name) for name in FILES]
    assert [len(prices), len(counts), len(middle)] == [238, 4608, 192]
    assert len({tuple(x[:-1]) for x in prices}) == len(prices)
    totals, missing = Counter(), Counter()
    indexed = defaultdict(list)
    for kind, band, *figures in prices:
        low, high, start, before, end, n = map(int, figures)
        assert 0 < low <= high and n > 0
        assert FEES[kind] == (start, before, end)
        minutes = BANDS[band]
        totals[kind] += n
        if minutes is None:
            missing[kind] += n
        for w in WALK:
            if w == 'any' or (minutes is not None and minutes <= int(w)):
                indexed[kind, w].extend([(low, high)] * n)
    assert totals == {'apartment': 983, 'private': 88, 'dorm': 15, 'semi': 7}
    assert sum(totals.values()) == 1093 and missing == {'apartment': 2}

    def summary(kind, walk):
        rows = indexed[kind, walk]
        return tuple(sorted(part) for part in zip(*rows))
    quotes = {key: summary(*key) for key in product(TYPES, WALK)}
    medians, results = {}, {}
    for kind, walk, term, *values in middle:
        months = int(term)
        size, lo, hi, start, end, full_lo, full_hi = map(int, values)
        assert FEES[kind][::2] == (start, end)
        left, right = quotes[kind, walk]
        assert size == len(left)
        assert lo == median(left) and hi == median(right)
        assert (full_lo, full_hi) == (lo * months + start + end, hi * months + start + end)
        medians[kind, walk, months] = (size, lo, hi, start, end, full_lo, full_hi)
    assert set(medians) == set(product(TYPES, WALK, MONTHS))
    for kind, walk, term, budget, *values in counts:
        months = int(term)
        left, right = quotes[kind, walk]
        size, first, last, after, upper, both, full = map(int, values)
        start, _, end = FEES[kind]
        assert 0 <= full <= both <= after <= first <= size == len(left)
        assert full <= upper <= after and upper <= last <= first
        if budget == 'any':
            assert set(map(int, values)) == {size}
        else:
            amount = int(budget) * months
            # Each monthly table is sorted. Count with integer division, even at exact ceilings.
            want = [bisect_right(vals, (amount - once) // months)
                    for once in (0, start, start + end) for vals in (left, right)]
            assert want == [first, last, after, upper, both, full]
        results[kind, walk, months, budget] = tuple(map(int, values))
    assert set(results) == set(product(TYPES, WALK, MONTHS, CEILINGS))
    for (k, w, m, b), row in results.items():
        if m < 12:
            nxt = results[k, w, m + 1, b]
            assert row[:3] == nxt[:3] and all(a <= c for a, c in zip(row, nxt))
    assert results['apartment', 'any', 5, '80000'] == (983, 526, 525, 160, 160, 6, 6)
    assert results['apartment', '10', 5, '80000'][-2:] == (2, 2)
    assert results['private', 'any', 5, '80000'] == (88, 86, 80, 76, 68, 66, 61)
    assert medians['private', 'any', 5][-2:] == (369000, 374000)
    assert medians['apartment', 'any', 5][-2:] == (502500, 502500)
    return prices, results, medians


if __name__ == '__main__':
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE)
    print('Verified 238 price groups, 4,608 budget scenarios and 192 median rows.')
