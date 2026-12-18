"""Verify a single 2027 price calendar and its contiguous sums. Python 3.9+."""
import csv
from pathlib import Path


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as src:
        return list(csv.reader(src))


def verify(folder=Path(__file__).parent / "docs" / "gaeta"):
    header, *rates = read_rows(folder / "monthly.csv")
    assert header == "checked_utc month headline_eur rent_eur source".split()
    assert len(rates) == 12
    amounts = []
    for month, (checked, ym, reference, value, source) in enumerate(rates, 1):
        assert checked == "2026-12-18" and ym == f"2027-{month:02d}"
        assert reference == "1200" and int(value) > 0
        assert source == "https://spacest.com/rent-listing/189928"
        assert int(value) == {6: 2800, 7: 4800, 8: 6800}.get(month, 1200)
        amounts.append(int(value))
    header, *periods = read_rows(folder / "periods.csv")
    assert header == "first_month last_month full_months flat_eur calendar_eur difference_eur".split()
    assert len(periods) == 78
    values = {}
    for first, last, *stated in periods:
        assert (first, last) not in values
        values[first, last] = tuple(map(int, stated))
    larger = spring_summer = 0
    for i in range(12):
        total = 0
        for j in range(i, 12):
            total += amounts[j]
            length = j - i + 1
            flat = length * 1200
            assert values[rates[i][1], rates[j][1]] == (length, flat, total, total - flat)
            larger += total > flat
            spring_summer += 2 <= i <= j <= 7 and total > flat
    assert (larger, spring_summer) == (53, 15)
    assert values["2027-05", "2027-07"] == (3, 3600, 8800, 5200)
    assert values["2027-06", "2027-08"] == (3, 3600, 14400, 10800)
    assert sum(amounts) == 25200
    return amounts


if __name__ == "__main__":
    verify()
    print("12 monthly amounts and 78 contiguous sums verified against the archived example.")
