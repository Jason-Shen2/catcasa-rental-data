"""Compare two saved sets of city-level room counts, without a network connection."""
from csv import DictReader
from pathlib import Path

base = Path(__file__).resolve().parent


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def city_room(row):
    return (row["scope"] == "city" and row["unit"] == "room" and row["currency"] == "EUR"
            and row["date_utc"] == "2026-12-17" and int(row["ads"]) >= 8)


source = base.parent / "docs" / "data"
prior = {r["area"]: r for r in read(source / "asking-rents.csv") if city_room(r)}
counts = {(r["area"], int(r["monthly_ceiling"])): int(r["at_or_below"])
          for r in read(source / "budget-counts.csv") if city_room(r)}
current = read(base / "room-thresholds.csv")
assert len(current) == len(prior) == 8
assert {r["city"] for r in current} == set(prior)

bands = []
for row in current:
    city = row["city"]
    assert row["checked_utc"].startswith("2026-12-19T08:34:")
    n = int(row["eligible_ads"])
    assert n == int(row["raw_room_records"]) - int(row["missing_city"]) == int(prior[city]["ads"])
    assert float(row["median_eur"]) == float(prior[city]["median"])
    x, y, z = (int(row["at_most_" + str(v)]) for v in [700, 750, 800])
    assert (x, y, z) == tuple(counts[city, v] for v in [700, 750, 800])
    assert 0 <= x <= y <= z <= n
    assert (y - x, z - y, n - z) == tuple(int(row[k]) for k in
                                         ["over_700_to_750", "over_750_to_800", "over_800"])
    bands.append((x, y - x, z - y, n - z))

assert sum(int(r["missing_city"]) for r in current) == 7
assert sum(int(r["raw_room_records"]) for r in current) == 188
totals = [sum(col) for col in zip(*bands)]
assert totals == [113, 15, 26, 27] and sum(totals) == 181
assert sum(int(r["over_750_to_800"]) for r in current if r["city"] in ("Rome", "Florence")) == 19
print("All eight city comparisons agree. Ads in four non-overlapping rent bands", totals)
