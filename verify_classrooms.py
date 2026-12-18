"""Offline integrity checks for the Bocconi and Bicocca observations. Python 3.9+."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import csv
import math

FOLDER = Path(__file__).resolve().parent / "docs" / "milan-classrooms"
CAPS = ("600", "650", "700", "750", "800", "850", "900", "950", "all")
WALKS = (10, 15, 20, 25, 30)
STATIONS = {"tibaldi": 10, "crocetta": 4, "porta-romana": 6, "greco": 4, "bicocca": 6, "ponale": 6}
KEYS = {"bocconi": ["sarfatti", "roentgen", "sraffa"], "bicocca": ["u1", "u16a", "u16b", "u7"]}


def read(name, count):
    with (FOLDER / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == count and all(None not in r and None not in r.values() for r in rows)
    return rows


def spherical(p, q):
    a, b = (math.radians(float(k["lat"])) for k in [p, q])
    lon = math.radians(float(p["lon"]) - float(q["lon"]))
    s = math.sin((a - b) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(lon / 2) ** 2
    return 12742017.6 * math.asin(math.sqrt(s))


def check():
    doors = {r["address_key"]: r for r in read("addresses", 7)}
    assert len({r["idmaster"] for r in doors.values()}) == 7
    assert {k: d["campus"] for k, d in doors.items()} == {k: c for c in KEYS for k in KEYS[c]}
    points = {r["osm_node"]: r for r in read("station-points", 36)}
    assert Counter(r["station"] for r in points.values()) == STATIONS
    assert sum(int(r["elevator"]) for r in points.values()) == 8
    times = {}
    for r in read("station-walks", 248):
        key, node, direction = r["address_key"], r["osm_node"], r["direction"]
        assert r["station"] == points[node]["station"]
        assert points[node]["campus"] == doors[key]["campus"]
        meters, duration, direct, a, b = (float(r[f]) for f in
                                         ("walk_m", "duration_s", "direct_m", "snap_from_m", "snap_to_m"))
        assert abs(spherical(points[node], doors[key]) - direct) <= 0.011
        assert 0 <= min(a, b) <= max(a, b) <= 14.74
        assert meters > 0 and duration > 0 and meters + a + b + 5 >= direct
        times[key, node, direction] = round(duration * 100)
    assert set(times) == {(k, n, w) for k, n, w in product(doors, points, ("go", "back"))
                          if doors[k]["campus"] == points[n]["campus"]}
    scopes = {r["scope"]: r for r in read("room-scope", 3)}
    assert {s: int(t["ads"]) for s, t in scopes.items()} == {"bocconi": 9, "bicocca": 4, "milan": 56}
    assert scopes["bicocca"]["median_eur"] == ""
    assert float(scopes["milan"]["median_eur"]) == 663.5 and float(scopes["bocconi"]["median_eur"]) == 800
    singles = {}
    totals = defaultdict(set)
    for r in read("room-walks", 315):
        key, school, cap, t = r["address_key"], r["campus"], r["ceiling_eur"], int(r["limit_min"])
        assert school == doors[key]["campus"]
        total, fit, near, sub = (int(r[f]) for f in ("milan_ads", "fits", "within_120s", "campus_ads"))
        assert 0 <= fit <= total <= 56 and 0 <= near <= total and 0 <= sub <= total
        totals["milan", cap].add(total)
        totals[school, cap].add(sub)
        assert (r["fits_in_campus"] == "") == (sub < 5)
        if sub >= 5:
            assert max(0, fit + sub - total) <= int(r["fits_in_campus"]) <= min(sub, fit)
        singles[key, cap, t] = [total, fit, near]
    assert set(singles) == set(product(doors, CAPS, WALKS))
    for s in scopes:
        for cap in CAPS:
            assert len(totals[s, cap]) == 1
            if cap in ("700", "800", "900", "all"):
                col = "ads" if cap == "all" else "at_" + cap
                assert totals[s, cap] == {int(scopes[s][col])}
        limits = [min(totals[s, cap]) for cap in CAPS]
        assert limits == sorted(limits)
    pairs = {}
    for r in read("room-pairs", 405):
        a, b, cap, t = r["address_a"], r["address_b"], r["ceiling_eur"], int(r["limit_min"])
        assert a != b and doors[a]["campus"] == doors[b]["campus"]
        total, left, right, common, unique = (int(r[f]) for f in
                                            ("milan_ads", "fits_a", "fits_b", "fits_both", "fits_either"))
        assert [total, left] == singles[a, cap, t][:2] and [total, right] == singles[b, cap, t][:2]
        assert left + right - common == unique <= total
        assert 0 <= common <= min(left, right)
        pairs[a, b, cap, t] = [left, right, common, unique]
        pairs[b, a, cap, t] = [right, left, common, unique]
    for keys in KEYS.values():
        for a, b in combinations(keys, 2):
            for i, cap in enumerate(CAPS):
                for j, t in enumerate(WALKS):
                    row = pairs[a, b, cap, t]
                    above = pairs[a, b, CAPS[min(i + 1, len(CAPS) - 1)], t]
                    longer = pairs[a, b, cap, WALKS[min(j + 1, len(WALKS) - 1)]]
                    assert all(x <= y and x <= z for x, y, z in zip(row, above, longer))
    assert pairs["u1", "u16a", "700", 15] == [1, 3, 0, 4]
    assert pairs["u1", "u16a", "700", 20] == [4, 4, 4, 4]
    assert pairs["sarfatti", "roentgen", "800", 20] == [1, 1, 1, 1]
    assert pairs["sarfatti", "roentgen", "800", 25] == [5, 3, 3, 5]
    tests = {}
    for r in read("room-margin", 405):
        a, b, cap, t = r["address_a"], r["address_b"], r["ceiling_eur"], int(r["limit_min"])
        fewer, count, more, pts = (int(r[k]) for k in ("tighter", "both", "looser", "map_points"))
        assert pairs[a, b, cap, t][2] == count
        assert 0 <= fewer <= count <= more <= singles[a, cap, t][0]
        assert 0 <= pts <= min(37, count) and bool(pts) == bool(count)
        assert more - fewer <= singles[a, cap, t][2] + singles[b, cap, t][2]
        tests[a, b, cap, t] = tests[b, a, cap, t] = [fewer, count, more, pts]
    assert tests.keys() == pairs.keys()
    for a, b, cap, t in tests:
        if t < max(WALKS):
            assert tests[a, b, cap, t][2] <= tests[a, b, cap, t + 5][0]
            assert tests[a, b, cap, t][3] <= tests[a, b, cap, t + 5][3]
    assert tests["u1", "u16a", "700", 15] == [0, 0, 4, 0]
    assert tests["u1", "u16a", "700", 20] == [4, 4, 4, 2]
    assert tests["sarfatti", "roentgen", "800", 25] == [2, 3, 3, 3]
    return doors, points, times, singles, pairs, tests


if __name__ == "__main__":
    d, p, t, f, g, m = check()
    print(len(d), "addresses,", len(p), "station points,", len(t), "directions,", len(f),
          "single and", len(g) // 2, "paired filters,", len(m) // 2, "margin checks.")
