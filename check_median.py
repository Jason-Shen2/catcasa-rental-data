"""Delete one ad at a time using only cumulative counts from the CatCasa public tables."""
from collections import Counter
from pathlib import Path
import argparse
import csv

HERE = Path(__file__).resolve().parent
DATE = "2026-12-17"
OUT = "milan-median-check.csv"
COLUMNS = (
    "date_utc", "area", "unit", "monthly_cap_eur", "ads", "at_or_below", "above",
    "original_median_eur", "remaining_ads", "middle_rank", "cases_median_at_or_below",
    "cases_median_above", "result"
)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def outcomes(n, k):
    """For an even n, the median after deleting one observation has rank n // 2."""
    if n < 6 or n % 2 or not 0 <= k <= n:
        raise ValueError("Expected an even sample of at least six and 0 <= k <= n.")
    rank = n // 2
    under = (k if k - 1 >= rank else 0) + (n - k if k >= rank else 0)
    label = "always_at_or_below" if under == n else "always_above" if not under else "depends"
    return n - 1, rank, under, n - under, label


def rows(data):
    rents, caps = read(data / "asking-rents.csv"), read(data / "budget-counts.csv")
    def key(item):
        return item["area"], item["unit"]
    medians = {key(a): a for a in rents if a["scope"] == "campus" and a["date_utc"] == DATE}
    items = []
    for a in caps:
        if a["scope"] != "campus" or a["date_utc"] != DATE:
            continue
        n = int(a["ads"])
        if n < 6 or n % 2:
            continue
        r = medians[key(a)]
        assert r["ads"] == a["ads"] and r["currency"] == a["currency"] == "EUR"
        assert r["median"] and r["provider"] == "Spacest"
        cap, k = int(a["monthly_ceiling"]), int(a["at_or_below"])
        # Verify the order statistic by removing each tag from a binary vector.
        # False marks rent <= cap, True marks rent > cap. These are not prices.
        tags = [False] * k + [True] * (n - k)
        result = outcomes(n, k)
        check = sum(not (tags[:i] + tags[i+1:])[(n-1)//2] for i in range(n))
        assert result[2] == check
        items.append((DATE, *key(a), cap, n, k, n-k, r["median"], *result))
    assert len({i[1:4] for i in items}) == len(items) == 139
    assert len({i[1:3] for i in items}) == 15 and len({i[1] for i in items}) == 9
    assert len({i[1:3] for i in items if i[-1] == "depends"}) == 5
    assert sum(i[-1] == "depends" for i in items) == 6
    target = {(i[3], i[5], i[7]) for i in items if i[1:3] == ("IED - Sciesa","room") and i[-1] == "depends"}
    assert target == {(800,4,"835"), (850,4,"835")}
    assert medians["NABA Milan","room"]["median"] == "850"
    return sorted(items)


def export(path, items):
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(items)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    base = HERE if (HERE / "asking-rents.csv").exists() else HERE / "docs" / "data"
    parser.add_argument("--data", type=Path, default=base, help="Folder containing both source tables")
    parser.add_argument("--write", type=Path, help="Write a new CSV to this file instead of comparing")
    args = parser.parse_args()
    records = rows(args.data)
    if args.write:
        export(args.write, records)
    else:
        reference = HERE / OUT if (HERE / OUT).exists() else HERE / "docs" / "sciesa" / OUT
        assert read(reference) == [dict(zip(COLUMNS, map(str, rec))) for rec in records]
    print(len(records), "rows.", sum(i[4] for i in records), "one-ad omissions verified.")
    print(dict(Counter(r[-1] for r in records)))
