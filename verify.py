"""Offline checks and lookups for CatCasa's 17 December 2026 tables. Python 3.9+."""
from collections import Counter, defaultdict
from csv import DictReader
from itertools import combinations
from pathlib import Path
from sys import argv

DATA = Path(__file__).resolve().parent / "docs" / "data"


def read(filename):
    with (DATA / (filename + ".csv")).open(encoding="utf-8", newline="") as src:
        return list(DictReader(src))


def key(row):
    return row["scope"], row["area"], row["unit"]


def verify():
    rents = read("asking-rents")
    ceilings = read("budget-counts")
    pairs = read("milan-line-pairs")
    totals = {key(r): r for r in rents}
    assert len(rents) == len(totals) == 109
    cities = [r for r in rents if r["scope"] == "city"]
    assert len(cities) == 57
    assert len(set(r["area"] for r in cities)) == 36
    assert sum(int(r["ads"]) for r in cities) == 870
    qualified = {key(r) for r in rents if int(r["ads"]) >= 5}
    assert len(qualified) == 83
    assert sum(int(r["ads"]) for r in cities if key(r) in qualified) == 792
    for r in rents:
        assert r["date_utc"] == "2026-12-17"
        low, high = [float(r[c]) for c in ("minimum", "maximum")]
        assert int(r["ads"]) >= 3 and 0 < low <= high
        assert (r["median"] != "") == (key(r) in qualified)
        if r["median"]:
            assert low <= float(r["median"]) <= high
    caps = defaultdict(dict)
    for row in ceilings:
        k = key(row)
        r = totals[k]
        assert k in qualified
        assert all(row[field] == r[field] for field in ("ads", "currency", "date_utc"))
        amount, hits, size = [int(row[c]) for c in ("monthly_ceiling", "at_or_below", "ads")]
        assert 0 <= hits <= size and amount not in caps[k]
        assert (hits > 0) == (float(r["minimum"]) <= amount)
        assert (hits == size) == (float(r["maximum"]) <= amount)
        if amount < float(r["median"]):
            assert 2 * hits <= size
        else:
            assert 2 * hits >= size
        caps[k][amount] = hits
    assert set(caps) == qualified and len(ceilings) == 769
    for bracket in caps.values():
        assert [bracket[a] for a in sorted(bracket)] == sorted(bracket.values())
    line_sets = read("line-sets")
    matrix = read("common-ads")
    lines = [r["line"] for r in matrix]
    sets = {frozenset(r["exact_line_set"].split("+")): int(r["distinct_room_ads"]) for r in line_sets}
    assert len(sets) == len(line_sets)
    multiplicity = Counter()
    for group, count in sets.items():
        assert group <= set(lines) and count > 0
        multiplicity[len(group)] += count
    assert sum(sets.values()) == 56
    assert sum(n * c for n, c in multiplicity.items()) == 109
    assert sum(c for n, c in multiplicity.items() if n > 1) == 28
    both = {}
    for line in matrix:
        a = line["line"]
        assert int(line[a]) == int(totals["metro", a, "room"]["ads"])
        for b in lines:
            shared = sum(n for group, n in sets.items() if {a, b} <= group)
            assert shared == int(line[b])
            both[a, b] = shared
    for row in read("campus-and-line"):
        for line in lines:
            assert 0 <= int(row[line]) <= min(int(row["distinct_room_ads"]), both[line, line])
    seen = set()
    for row in pairs:
        a, b = row["line_a"], row["line_b"]
        amount, left, right, intersection, union = [int(row[c]) for c in
            ("ceiling_eur", "hits_a", "hits_b", "both", "distinct_ids")]
        assert (a, b, amount) not in seen
        seen.add((a, b, amount))
        assert caps["metro", a, "room"][amount] == left
        assert caps["metro", b, "room"][amount] == right
        assert 0 <= intersection <= min(left, right, both[a, b])
        assert union == left + right - intersection
        assert union <= caps["city", "Milan", "room"][amount]
    assert seen == {(a, b, c) for a, b in combinations(lines, 2) for c in caps["city", "Milan", "room"]}
    print(f"Verified {len(rents)} rent rows, {len(ceilings)} budget rows and {len(pairs)} line-pair rows.")
    return totals, caps


if __name__ == "__main__":
    totals, caps = verify()
    if len(argv) == 4:
        scope, area, unit = argv[1:]
        k = scope, area, unit
        if k not in caps:
            raise SystemExit("No published budget counts for this group. Check the CSV for exact labels.")
        r = totals[k]
        n = int(r["ads"])
        print(area, unit, "· monthly asking rent ·", r["currency"])
        for amount, hits in sorted(caps[k].items()):
            print(f"{amount:>7,}   {hits}/{n}   {hits / n:.1%}")
    elif len(argv) != 1:
        raise SystemExit("Usage: python3 verify.py [scope area unit]")
