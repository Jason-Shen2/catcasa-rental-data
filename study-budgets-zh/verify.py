"""Rebuild two tables with Python 3.9+ using only the published aggregates."""
import argparse
import csv
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"


def read(name):
    with (DOCS / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def milan():
    names = ("NABA Milan", "IED - Sciesa")
    raw = read("data/asking-rents.csv")
    limits = read("data/budget-counts.csv")
    pairs = read("data/campus-pairs.csv")
    matches = [r for r in pairs if (r["campus_a"], r["campus_b"]) == ("ied-sciesa", "naba")]
    assert len(matches) == len(set(r["ceiling_eur"] for r in matches)) == 11

    def for_rooms(r):
        return (r["date_utc"], r["scope"], r["unit"], r["currency"]) == (
            "2026-12-17", "campus", "room", "EUR"
        ) and r["area"] in names

    rooms = [r for r in raw if for_rooms(r)]
    assert len(rooms) == 2
    sizes = {r["area"]: int(r["ads"]) for r in rooms}
    medians = {r["area"]: int(r["median"]) for r in rooms}
    assert sizes == dict(zip(names, [7, 8]))
    assert medians == dict(zip(names, [850, 835]))
    counts = {}
    for r in filter(for_rooms, limits):
        assert int(r["ads"]) == sizes[r["area"]]
        key = r["area"], r["monthly_ceiling"]
        assert key not in counts
        counts[key] = int(r["at_or_below"])

    data = []
    for pair in matches:
        cap = pair["ceiling_eur"]
        n, i = (int(pair[c]) for c in ("hits_b", "hits_a"))
        both, unique = (int(pair[c]) for c in ("both", "distinct_ids"))
        assert (n, i) == tuple(sizes[x] if cap == "all" else counts[x, cap] for x in names)
        assert 0 <= both <= min(n, i) and n + i - both == unique
        data.append([cap, n, i, both, unique, *[sizes[x] for x in names], *[medians[x] for x in names]])
    assert {r[0]: r[1:5] for r in data if r[0] in ("750", "800", "850")} == {
        "750": [3, 2, 0, 5], "800": [3, 4, 0, 7], "850": [4, 4, 0, 8]
    }
    header = ["monthly_rent_cap_eur", "naba_hits", "ied_sciesa_hits", "both_ids", "unique_ids",
              "naba_ads", "ied_sciesa_ads", "naba_full_median_eur", "ied_sciesa_full_median_eur"]
    return [header, *data]


def tokyo():
    groups = [r for r in read("tokyo-stay/price-groups.csv") if r["option"] == "apartment"]
    bands = {"up_to_5": 5, "from_6_to_10": 10, "from_11_to_15": 15}
    total = sum(int(r["quotes"]) for r in groups)
    assert total == 983
    assert sum(int(r["quotes"]) for r in groups if r["walk_band"] == "unknown") == 2
    assert {r["walk_band"] for r in groups} == set(bands) | {"above_15", "unknown"}
    fees = {(int(r["standard_initial_jpy"]), int(r["exit_incl_tax_jpy"])) for r in groups}
    assert fees == {(50000, 55000)}
    initial, exit_fee = fees.pop()
    assert all(0 < int(r["monthly_low_jpy"]) <= int(r["monthly_high_jpy"]) for r in groups)
    header = ["months", "monthly_budget_jpy", "max_walk_min", "move_in_jpy",
              "exit_incl_tax_jpy", "monthly_charge_cap_jpy", "fits_low_end",
              "fits_high_end", "differs_by_price_endpoint", "total_quotes"]
    rows = []
    checks = []
    published = {(r["months"], r["monthly_budget_jpy"], r["max_walk_min"]):
                 (int(r["with_both_low"]), int(r["with_both_high"]))
                 for r in read("tokyo-stay/term-budgets.csv") if r["option"] == "apartment"}
    for months in (4, 5, 6, 7, 8, 9, 10, 11, 12):
        for budget in range(75000, 105001, 5000):
            cap = (months * budget - initial - exit_fee) // months
            for walk in (5, 10, 15):
                subset = [r for r in groups if bands.get(r["walk_band"], 99) <= walk]
                low, high = (sum(int(r["quotes"]) for r in subset if int(r[key]) <= cap)
                             for key in ("monthly_low_jpy", "monthly_high_jpy"))
                assert 0 <= high <= low <= total
                assert (low, high) == published[str(months), str(budget), str(walk)]
                rows.append([months, budget, walk, initial, exit_fee, cap, low, high, low - high, total])
                if months == 5 and budget in (85000, 90000) and walk in (10, 15):
                    assert low == high
                    checks.append(low)
    assert checks == [23, 57, 49, 130]
    a, b, c, d = checks
    assert (b - a, c - a, d - b - c + a) == (34, 26, 47)
    assert len(rows) == 189
    return [header, *rows]


def options(counts):
    # Within either price convention the only intersection of the two
    # one-change searches is the original set, so subtraction is sufficient.
    values = {(r[0], r[1], r[2]): r[6:8] for r in counts[1:]}
    header = ["months", "base_monthly_jpy", "higher_monthly_jpy", "endpoint", "base",
              "walk_only", "budget_only", "requires_both", "new_total"]
    result = []
    for (months, budget, walk), before in values.items():
        if walk != 10 or (months, budget + 5000, 15) not in values:
            continue
        for idx, endpoint in enumerate(("low", "high")):
            a = before[idx]
            b = values[months, budget, 15][idx]
            c = values[months, budget + 5000, 10][idx]
            d = values[months, budget + 5000, 15][idx]
            walk_only, budget_only, both = b - a, c - a, d - b - c + a
            assert min(walk_only, budget_only, both) >= 0
            assert a + walk_only + budget_only + both == d
            result.append([months, budget, budget + 5000, endpoint, a,
                           walk_only, budget_only, both, d])
    assert len(result) == 108
    return [header, *result]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Replace both derived tables.")
    args = parser.parse_args()
    counts = tokyo()
    for name, rows in (("milan.csv", milan()), ("tokyo.csv", counts),
                       ("tokyo-options.csv", options(counts))):
        output = io.StringIO(newline="")
        csv.writer(output, lineterminator="\n").writerows(rows)
        payload = output.getvalue().encode("utf-8")
        path = HERE / name
        if args.write:
            path.write_bytes(payload)
        if path.read_bytes() != payload:
            raise SystemExit("Mismatch in " + name)
        print(f"{name} {len(rows)-1} rows OK")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python without -O to keep the validation checks enabled.")
    main()
