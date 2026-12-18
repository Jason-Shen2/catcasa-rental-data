"""Independent, offline checks for the evening comparison. No scraping or live calls."""
from pathlib import Path
from datetime import date
import csv
from itertools import product

ROOT = Path(__file__).resolve().parent / "docs" / "montesilvano"
REGULAR = "https://www.tuabruzzo.it/filovia-la-verde/orari-dal-1-dicembre-2025/126-8.html"
EVE = "https://www.tuabruzzo.it/comunicazioni/bus-urbani-di-pescara-e-pescara-penne-orari-del-24-e-31-dicembre/25-1921.html"
CHRISTMAS = "https://www.tuabruzzo.it/comunicazioni/orari-di-natale-dei-bus-urbani-di-pescara-e-della-linea-pescara-penne/25-1914.html"
# Minutes after 00:00 on the operating day. 24:30 belongs to the previous evening.
TIMES = [("mon_thu", 1245), ("fri", 1470), ("sat", 1470), ("hol", 1320), ("dec25", 1170)]
NIGHTS = [1, 0, 0, 1, 1]


def clock(minutes):
    return f"{minutes // 60 % 24:02d}:{minutes % 60:02d}"


def sources():
    for key, end in TIMES:
        yield [key, clock(end), int(end >= 1440), "Terminal Bus" if key == "dec25" else "Piazza della Repubblica",
               CHRISTMAS if key == "dec25" else REGULAR,
               EVE if key == "mon_thu" else CHRISTMAS if key == "hol" else ""]


def scenarios():
    # 18:00–01:30, including 00:00 of the next civil day. Only a budget stress test.
    for leave, walk, extra in product(range(1080, 1531, 5), (0, 5, 10, 15, 20, 30, 45, 60), (12, 18, 21, 24, 36)):
        gaps = [last - leave - walk for _, last in TIMES]
        missed = sum(n for g, n in zip(gaps, NIGHTS) if g < 0)
        yield [clock(leave), int(leave >= 1440), walk, clock(leave + walk), int(leave + walk >= 1440),
               gaps[0], gaps[4], gaps[3], missed, 42, extra, extra * missed, 42 - extra * missed]


def emit():
    ROOT.mkdir(exist_ok=True)
    for name, rows, header in [
        ("v1", sources(), "service last_departure next_day departure_label primary_notice additional_notice"),
        ("dec24-26", scenarios(), "leave next_day_to_leave access_min at_terminal next_day_at_terminal gap_dec24_min gap_dec25_min gap_dec26_min returns_after_last initial_saving_eur extra_per_return_eur additional_cost_eur net_saving_eur"),
    ]:
        with (ROOT / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header.split())
            w.writerows(rows)


def read(stem):
    with (ROOT / (stem + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check():
    assert [date(2026, 12, d).weekday() for d in (24, 25, 26, 31)] == [3, 4, 5, 3]
    ref = read("v1")
    assert len(ref) == 5
    assert [(e["service"], e["last_departure"], e["next_day"]) for e in ref] == [
        ("mon_thu", "20:45", "0"), ("fri", "00:30", "1"), ("sat", "00:30", "1"),
        ("hol", "22:00", "0"), ("dec25", "19:30", "0")]
    vals = read("dec24-26")
    seen = set()
    counts = {}
    def minute(t, day):
        h, m = map(int, t.split(":"))
        assert 0 <= h < 24 and 0 <= m < 60 and int(day) in [0,1]
        return 60*h + m + 1440 * int(day)
    for r in vals:
        depart = minute(r["leave"], r["next_day_to_leave"])
        a, fee = int(r["access_min"]), int(r["extra_per_return_eur"])
        key = (depart, a, fee)
        assert key not in seen
        seen.add(key)
        stop = minute(r["at_terminal"], r["next_day_at_terminal"])
        assert stop == depart+a
        n = 0
        for d, last in [(24, 20*60+45), (25, 19*60+30), (26, 22*60)]:
            gap = last - stop
            assert int(r[f"gap_dec{d}_min"]) == gap
            n += int(stop>last)
        assert int(r["returns_after_last"]) == n
        assert int(r["additional_cost_eur"]) == fee*n
        assert int(r["initial_saving_eur"]) == 42
        assert int(r["net_saving_eur"]) == 42 - fee*n
        if key == (1240,10,24):
            assert (n,fee*n,42-fee*n)==(2,48,-6)
        counts[n]=counts.get(n,0)+1
    assert seen == set(product(range(1080,1531,5),(0,5,10,15,20,30,45,60),(12,18,21,24,36)))
    assert len(vals)==3640
    return counts


if __name__ == "__main__":
    print("Checked five timetable rules and 3,640 budget scenarios.", check())
