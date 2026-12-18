"""Cross-check the four Tokyo tables offline. Python 3.9+, standard library only."""
from itertools import product
from pathlib import Path
import csv
import sys

CEILINGS = [str(n) for n in range(40000, 150001, 5000)] + ["all"]
WALKS = ["5", "10", "15", "any"]
MEASURES = ["ads", "rent_from", "rent_through", "listed_from", "listed_through"]
KINDS = ["private", "dorm", "semi", "apartment"]
SPLIT = ["private_primary", "private_other"]
PAIRS = [("private", "dorm"), ("private", "semi"), ("semi", "dorm")]
FILES = ["monthly-budgets", "area-budgets", "monthly-medians", "option-overlap"]


def rows(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def unique(table, fields):
    index = {tuple(r[k] for k in fields): r for r in table}
    assert len(index) == len(table)
    return index


def counts(row):
    return tuple(int(row[k]) for k in MEASURES)


def check_ranges(v, limit):
    n, rent, top_rent, total, top_total = counts(v)
    assert 0 <= top_total <= total <= rent <= n
    assert top_total <= top_rent <= rent
    if limit == "all":
        assert len(set(counts(v))) == 1


def ordered(series, fixed_size=False):
    for a, b in zip(series, series[1:]):
        if fixed_size:
            assert a[0] == b[0]
        assert all(x <= y for x, y in zip(a, b))


def verify(folder):
    raw = [rows(folder, f) for f in FILES]
    assert [len(x) for x in raw] == [672, 504, 27, 72]
    city = unique(raw[0], ["option", "ceiling_jpy", "max_walk_min"])
    areas = unique(raw[1], ["area", "ceiling_jpy"])
    medians = unique(raw[2], ["option", "area"])
    pairs = unique(raw[3], ["first", "second", "ceiling_jpy"])
    options = KINDS + SPLIT + ["all"]
    assert set(city) == set(product(options, CEILINGS, WALKS))
    assert set(pairs) == {(a, b, limit) for a, b in PAIRS for limit in CEILINGS}
    totals = {k: counts(city[k, "all", "any"])[0] for k in options}
    assert totals == dict(private=88, dorm=15, semi=7, apartment=984,
                          private_primary=73, private_other=15, all=1078)
    assert sum(totals[k] for k in KINDS) == 1094
    for k in options:
        for limit in CEILINGS:
            for walk in WALKS:
                check_ranges(city[k, limit, walk], limit)
            ordered([counts(city[k, limit, w]) for w in WALKS])
        for w in WALKS:
            ordered([counts(city[k, c, w]) for c in CEILINGS], fixed_size=True)
    for cap, w in product(CEILINGS, WALKS):
        # The 73 primary and 15 secondary private options form disjoint sets.
        split = zip(*(counts(city[k, cap, w]) for k in SPLIT))
        assert tuple(map(sum, split)) == counts(city["private", cap, w])
        for i, n in enumerate(counts(city["all", cap, w])):
            parts = [counts(city[k, cap, w])[i] for k in KINDS]
            assert max(parts[:3]) + parts[3] <= n <= sum(parts)
            assert sum(parts) - n <= 16
    for cap in CEILINGS:
        common = 0
        for a, b in PAIRS:
            row = pairs[a, b, cap]
            x, y, both, either = (int(row[f]) for f in
                                  ["first_ads", "second_ads", "both", "either"])
            assert x == int(city[a, cap, "any"]["listed_from"])
            assert y == int(city[b, cap, "any"]["listed_from"])
            assert 0 <= both <= min(x, y) and x + y - both == either
            common += both
        # No ad has three choices, and apartments don't share an ID with a room.
        total = sum(int(city[k, cap, "any"]["listed_from"]) for k in KINDS)
        assert total - common == int(city["all", cap, "any"]["listed_from"])
    for a, b in PAIRS:
        ordered([tuple(int(pairs[a, b, cap][f]) for f in ("both", "either"))
                 for cap in CEILINGS])
    geo = sorted(zone for k, zone in medians if zone != "tokyo")
    assert len(set(geo)) == len(geo) == 21
    assert set(areas) == set(product(geo, CEILINGS))
    for (k, area), r in medians.items():
        n, walk_n = int(r["ads"]), int(r["ads_with_walk"])
        assert n >= 7 and 0 <= n - walk_n <= 1
        assert 0 <= int(r["rent_ranges"]) <= n
        assert 0 < float(r["median_walk_min"]) <= 30
        lower = int(r["median_rent_from_jpy"])
        listed = int(r["median_listed_from_jpy"])
        upper = int(r["median_listed_through_jpy"])
        assert 0 < lower <= listed <= upper
        if k != "apartment":
            assert listed - lower == 16500
        if area == "tokyo":
            assert totals[k] == n
            get = lambda cap: city[k, cap, "any"]
        else:
            assert k == "apartment" and n >= 10
            get = lambda cap: areas[area, cap]
            series = []
            for cap in CEILINGS:
                t = get(cap)
                assert int(t["ads"]) == n and t["option"] == k
                check_ranges(t, cap)
                assert 0 <= int(t["listed_from_walk10"]) <= min(walk_n, int(t["listed_from"]))
                series.append((*counts(t), int(t["listed_from_walk10"])))
            ordered(series, fixed_size=True)
        for cap in CEILINGS[:-1]:
            for col, middle in [("rent_from", lower), ("listed_from", listed),
                                ("listed_through", upper)]:
                hits = int(get(cap)[col])
                if int(cap) >= middle:
                    assert 2 * hits >= n
                else:
                    assert 2 * hits <= n
    assert sum(int(medians["apartment", z]["ads"]) for z in geo) == 915
    for c in CEILINGS:
        grouped = list(zip(*(counts(areas[z, c]) for z in geo)))
        city_counts = counts(city["apartment", c, "any"])
        assert all(0 <= total - sum(v) <= 69 for total, v in zip(city_counts, grouped))
        near = sum(int(areas[z, c]["listed_from_walk10"]) for z in geo)
        assert 0 <= int(city["apartment", c, "10"]["listed_from"]) - near <= 69
    assert counts(city["private", "50000", "any"]) == (88, 57, 50, 4, 2)
    assert counts(city["private", "65000", "any"]) == (88, 86, 84, 48, 41)
    assert counts(city["private", "65000", "10"]) == (69, 67, 66, 37, 30)
    assert counts(city["apartment", "80000", "any"]) == (984, 630, 629, 526, 525)
    for zone, n in [("nakano", 59), ("setagaya", 43), ("nerima", 35)]:
        data = areas[zone, "80000"]
        assert int(data["listed_from"]) == 61 and int(data["listed_from_walk10"]) == n
    print("Verified 672 budget rows, 504 area rows, 27 summaries and 72 overlaps.")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "docs/tokyo"
    verify(folder)
