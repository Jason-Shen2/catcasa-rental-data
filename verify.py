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


def verify_campuses(totals, caps):
    from math import sin, cos, asin, sqrt, radians
    from json import loads
    from xml.etree import ElementTree
    source = loads((DATA / "milan-campus-rooms.geojson").read_text(encoding="utf-8"))
    pins = {v["properties"]["campus"]: v for v in source["features"]}
    names = {k: v["properties"]["area"] for k, v in pins.items()}
    points = {k: v["geometry"]["coordinates"] for k, v in pins.items()}
    markers = ElementTree.parse(DATA / "milan-campus-rooms.kml").findall(".//{*}Placemark")
    kml = {m.find("{*}name").text: list(map(float, m.find("{*}Point/{*}coordinates").text.split(",")[:2])) for m in markers}
    rows = {r["campus_filter"]: r for r in read("campus-and-line")}
    assert len(set(names.values())) == len(pins) == len(rows) == len(kml) == len(markers) == 13
    sizes = {k: int(v["distinct_room_ads"]) for k, v in rows.items()}
    for key, value in pins.items():
        p = value["properties"]
        assert kml[p["name"]] == points[key]
        assert p["radius_metres"] == 2000 and p["date_utc"] == "2026-12-17"
        assert p["room_ads"] == sizes[key] and value["geometry"]["type"] == "Point"
        assert all(p[line+"_shared_ads"] == int(rows[key][line]) for line in ["M1", "M2", "M3", "M4", "M5"])
        k = ("campus", names[key], "room")
        for col in ("minimum", "median", "maximum"):
            price = totals.get(k, {}).get(col)
            assert (float(price) if price else None) == p[col + "_eur"]
        assert caps.get(k, {}).get(750) == p["up_to_750_eur"]
        assert (k in totals) == (sizes[key] >= 3)
        if k in totals:
            assert sizes[key] == int(totals[k]["ads"])
    def metres(a, b):
        x, y = map(radians, points[a])
        u, v = map(radians, points[b])
        h = sin((v-y) / 2)**2 + cos(y)*cos(v)*sin((u-x) / 2)**2
        return 12742000 * asin(sqrt(h))
    budget = caps["city", "Milan", "room"]
    lookup = {}
    for row in read("campus-pairs"):
        a, b, n = row["campus_a"], row["campus_b"], row["ceiling_eur"]
        left, right, both, union = map(int, (row["hits_a"], row["hits_b"], row["both"], row["distinct_ids"]))
        assert a < b and (a, b, n) not in lookup
        lookup[a, b, n] = both
        expected = [sizes[i] if n == "all" else caps["campus", names[i], "room"][int(n)] for i in (a, b)]
        assert [left, right] == expected
        assert 0 <= both <= min(left, right) and union == left + right - both
        assert union <= (56 if n == "all" else budget[int(n)])
        if both:
            assert metres(a, b) <= 4002
    all_pairs = list(combinations(sorted(pins), 2))
    for a, b in all_pairs:
        if min(sizes[a], sizes[b]) < 5:
            assert [n for i, j, n in lookup if (i, j) == (a, b)] == ["all"]
        else:
            ns = [lookup[a, b, str(n)] for n in sorted(budget)] + [lookup[a, b, "all"]]
            assert sorted(ns) == ns
    assert len(lookup) == 528 and len(all_pairs) == 78
    distances = read("campus-distances")
    assert [(row["campus_a"], row["campus_b"]) for row in distances] == all_pairs
    for row in distances:
        a, b = row["campus_a"], row["campus_b"]
        d = metres(a, b)
        assert round(d) == int(row["centre_distance_m"])
        assert abs(d - 4000) > 19 and int(row["circles_meet"]) == int(d <= 4000)
        assert int(row["shared_ads_all"]) == lookup[a, b, "all"]
        for n in ("650", "750"):
            assert row["shared_ads_" + n + "_eur"] == str(lookup.get((a, b, n), ""))
    assert sum(int(r["circles_meet"]) for r in distances) == 44
    assert sum(int(r["shared_ads_all"]) > 0 for r in distances) == 25
    coverage = read("campus-coverage")
    assert [row["ceiling_eur"] for row in coverage] == ["all"] + [str(n) for n in sorted(budget)]
    for row in coverage:
        n = row["ceiling_eur"]
        city, hits, covered, one, many, outside = (int(row[col]) for col in
            ("city_room_ads", "filter_hits", "in_any", "one_campus", "multiple_campuses", "outside_all"))
        assert city == (56 if n == "all" else budget[int(n)])
        assert one + many == covered and covered + outside == city and hits >= one + 2*many
        assert 0 <= outside <= city and 0 <= one <= covered and 0 <= many <= covered
        if n == "all":
            assert hits == sum(sizes.values())
        else:
            qualified = sum(caps["campus", names[k], "room"][int(n)] for k in pins if sizes[k] >= 5)
            assert qualified <= hits <= qualified + sum(s for s in sizes.values() if s < 5)
    print(f"Verified {len(lookup)} campus pairs and ceilings, {len(coverage)} coverage rows and {len(pins)} map markers.")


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
    verify_campuses(totals, caps)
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
