"""Check every graphic's values against the public tables and worked examples."""
import csv
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs"
charts = json.loads((ROOT / "charts.json").read_text(encoding="utf-8"))
seen = set()
count = 0


@lru_cache(None)
def rows(name):
    with (DOCS / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def one(file, **filters):
    hits = [r for r in rows(file) if all(r[k] == str(v) for k, v in filters.items())]
    assert len(hits) == 1, (file, filters, len(hits))
    return hits[0]


def check(key, *numbers, unit=""):
    global count
    data = charts[key]
    values = [x[1:] for x in data["rows"]]
    expected = [list(x) if isinstance(x, tuple) else [x] for x in numbers]
    assert values == expected, (key, values, expected)
    assert data["unit"] == unit
    assert all(len(r) == 1 or 0 <= r[0] <= r[1] for r in values)
    assert key not in seen and (DOCS / (key + ".html")).is_file()
    seen.add(key)
    count += sum(map(len, values))


def budget(area, limit, unit="room"):
    r = one("data/budget-counts", area=area, unit=unit, monthly_ceiling=limit)
    return int(r["at_or_below"]), int(r["ads"])


def entry(area, field="ads", unit="room"):
    return int(one("data/asking-rents", area=area, unit=unit)[field])


def pair(a, b, limit):
    return one("data/campus-pairs", campus_a=a, campus_b=b, ceiling_eur=limit)


def multi(a, b):
    return int(one("milan-limits/milan-room-limits", campus_a="ied-sciesa", campus_b="naba",
                   cap_a_eur=a, cap_b_eur=b)["distinct_ids"])


def rise(area):
    return budget(area, 850)[0] - budget(area, 800)[0]


def fields(row, *names):
    return tuple(int(row[n]) for n in names)


def search_set(names):
    return one("metro/line-groups", lines=names, ceiling_eur="all")


def verify():
    # Catalogues use counts of ad IDs, not the number of people who can book.
    city = [r for r in rows("data/asking-rents") if r["scope"] == "city"]
    assert sum(int(r["ads"]) for r in city) == 870 and len(set(r["area"] for r in city)) == 36
    check("index", budget("Milan", 650), budget("Rome", 650))
    check("explore", *(budget(k, 650) for k in ("Lisbon", "Milan", "Madrid")))
    check("methods", *fields(search_set("M1+M2+M3+M4+M5"), "matches", "distinct_ids"))
    check("berlin-warmmiete", *(budget("Berlin", b, "studio") for b in (1200, 1100)))
    check("madrid-roma", budget("Madrid", 750-75), budget("Rome", 750-75))
    check("porto-lisboa", budget("Porto", 600), budget("Lisbon", 600))
    p, total = budget("Porto", 900, "studio")
    assert entry("Porto", "median", "studio") == 910
    check("porto-studio", (p, total), (total-p, total))
    check("florence-padua-rome", *(budget(a, 800)[0] - budget(a, 750)[0]
                                  for a in ("Florence", "Padua", "Rome")))
    check("italy-flatmates", *(budget(a, 750*2, "apartment") for a in ("Turin", "Bologna", "Florence")))
    check("valencia-habitaciones", *(budget("Valencia", a) for a in (500, 550, 600)))
    check("tokyo-room-budget", *(budget("Tokyo", a) for a in (45000, 50000)))
    sample = [budget(r["area"], 650) for r in city if r["unit"] == "room"
              and r["currency"] == "EUR" and int(r["ads"]) >= 10]
    n, size = sum(x for x, _ in sample), sum(y for _, y in sample)
    assert (len(sample), n, size) == (7, 82, 173)
    check("city-weights", round(100*n/size, 1), round(100*sum(x/y for x,y in sample)/len(sample), 1), unit="%")
    assert entry("Paris", unit="studio") == 4
    check("paris-petit-echantillon", *(entry("Paris", k, "studio") for k in ("minimum", "maximum")), unit="€")

    # Campus and line overlaps. At most one count per ID in any union.
    def overlap(campus, line):
        return int(one("data/campus-and-line", campus_filter=campus)[line])
    check("bicocca-linee", entry("M5"), entry("Milano-Bicocca"), overlap("bicocca","M5"))
    check("bocconi-budget", budget("Milan",750), budget("Bocconi",750))
    check("bocconi-naba", *fields(pair("bocconi","naba",800), "distinct_ids","both"))
    check("milan-campus-map", *fields(pair("bocconi","naba",750), "hits_a","hits_b","both"))
    check("bovisa-villa-simonetta", *(int(pair("civica-simonetta","polimi-bovisa",b)["both"]) for b in (650,700)))
    check("polimi-bovisa-leonardo", budget("Polimi - Bovisa",650), budget("Polimi - Leonardo",650))
    check("milan-campus-after-metro", entry("M2"), entry("Bocconi"), overlap("bocconi","M2"))
    check("milan-campus-budgets", multi(800,800), multi(800,850), multi(850,800))
    coverage = one("data/campus-coverage",ceiling_eur=650)
    x,y,z = fields(coverage,"in_any","outside_all","city_room_ads")
    assert x+y == z
    check("milan-campus-coverage", (x,z),(y,z))
    schools = ("NABA Milan","IED - Sciesa","Marangoni - Design","Conservatorio Giuseppe Verdi")
    check("milan-design-rooms", *map(rise, schools))
    check("milan-naba-ied-sciesa", *(entry(s,"median") for s in schools[:2]), unit="€")
    assert budget(schools[1],800) == budget(schools[1],850) == (4,8)
    # Verdi's entire sample appears in both of the other filters.
    assert int(pair("conservatorio-verdi","ied-sciesa","all")["both"]) == entry(schools[3])
    assert int(pair("conservatorio-verdi","marangoni-design","all")["both"]) == entry(schools[3])
    check("milan-trois-ecoles", sum(map(entry,schools[1:])),
          int(pair("ied-sciesa","marangoni-design","all")["distinct_ids"]), entry(schools[3]))
    top = sorted((int(r["distinct_ids"]),r["lines"]) for r in rows("metro/line-groups")
                 if r["ceiling_eur"]=="all" and r["line_count"]=="2")[-2:][::-1]
    assert [t[1] for t in top] == ["M1+M3","M3+M5"]
    check("milan-line-coverage", *((v,entry("Milan")) for v,_ in top))
    overlap_row = one("data/milan-line-pairs",line_a="M1",line_b="M5",ceiling_eur=600)
    check("milan-metro-overlap", *fields(overlap_row,"hits_a","hits_b","both"))
    def extra(second):
        a,b=fields(one("data/milan-line-pairs",line_a="M1",line_b=second,ceiling_eur=650),"hits_b","both")
        return a-b
    for path in ("metro/index","metro/it","metro/zh"):
        check(path, *map(extra,("M3","M5","M2","M4")))

    # Address-based walking models and the Lisbon station comparison.
    b = one("milan-classrooms/room-margin",address_a="u1",address_b="u16a",ceiling_eur=700,limit_min=15)
    check("bicocca-stanza-u1-u16", *fields(b,"both","looser"))
    b = one("milan-classrooms/room-pairs",address_a="roentgen",address_b="sarfatti",ceiling_eur=800,limit_min=25)
    check("bocconi-room-walking-time", *fields(b,"fits_b","fits_both"))
    for path in ("polimi-walk/index","polimi-walk/it","polimi-walk/zh"):
        check(path, *(fields(one("polimi-walk/gate-counts",gate=g,rent_cap_eur="all",minutes_each_way=20),
                             "campus_within_limit","campus_ads") for g in ("durando","lamasa")))
    g = one("lisboa/two-sites",first="nova",second="ucp",max_eur=650,metres=650,max_stops=8)
    total = budget("Lisbon",650)[0]
    for path in ("lisboa/index","lisboa/it","lisboa/en","lisboa/zh"):
        check(path, (int(g["either"]),total), (int(g["shared"]),total))

    private = one("tokyo/monthly-budgets",option="private",ceiling_jpy=65000,max_walk_min="any")
    for path in ("tokyo/index","tokyo/ja","tokyo/zh"):
        check(path, *((int(private[k]),int(private["ads"])) for k in ("rent_from","listed_from","listed_through")))
    flat = one("tokyo-stay/term-budgets",option="apartment",max_walk_min="any",months=5,monthly_budget_jpy=80000)
    assert int(flat["quotes"]) == 983
    for path in ("tokyo-stay/index","tokyo-stay/ja","tokyo-stay/it","tokyo-stay/zh"):
        check(path, *fields(flat,"recurring_low","with_initial_low","with_both_low"))

    # Worked examples use the terms printed on each page.
    check("milan-room-comparison-calculator",650+75+30+200+1300, 700*3+40+20+50+700,unit="€")
    check("workbook", (650+75+30)*5+200, (700+40+20)*5+50,unit="€")
    ex = next(r for r in rows("montesilvano/dec24-26") if r["returns_after_last"]=="2" and r["extra_per_return_eur"]=="24")
    check("montesilvano-pescara-ultima-v1", *fields(ex,"initial_saving_eur","additional_cost_eur"),unit="€")
    family = [r for r in rows("ostuni-famiglie/scenari") if r["beach_days"]=="5" and r["planned_second_outings"]=="5" and r["round_trips"]=="10"]
    check("ostuni-appartamenti-famiglie", *sorted(int(r["total_a_eur"]) for r in family),unit="€")
    cap = next(int(r["cap_cents"]) for r in rows("ostuni-linea-1/esempi") if int(r["tickets"])==16)
    check("ostuni-villanova-autobus-famiglie",16*cap/100,16*(cap+1)/100,unit="€")
    paris = one("paris-budget/scenarios",rent_a=1220,rent_b=1180,fixed_a=80,fixed_b=60,bills_a=30,bills_b=70,
                deposit_b=1180,cash_limit=2000,extra_a=0,extra_b=0)
    check("paris-studio-cinq-mois", *fields(paris,"first_a","first_b"),unit="€")
    assert int(paris["net_a"])-int(paris["net_b"])==100
    metro = one("vimodrone/monthly-passes",standard_months=0,both_reduced_months=0,city_reduced_months=5)
    check("vimodrone-milano-m2", *(x/100 for x in fields(metro,"milan_total_cents","vimodrone_total_cents")),unit="€")
    for code in ("index","it"):
        check("rent-decisions/"+code,4*520+80+14*60,5*600,4*520+850,unit="€")
    check("rent-decisions/pt",1490//2,690,1490-810,unit="€")
    check("rent-decisions/ja",30000+55000,50000+55000,unit="円")
    def room_totals(limit):
        points = [row for row in rows("data/budget-counts") if row["scope"]=="city" and
                  row["unit"]=="room" and row["currency"]=="EUR" and int(row["ads"])>=8 and
                  int(row["monthly_ceiling"])==limit]
        assert len(points)==8
        return sum(int(row["at_or_below"]) for row in points), sum(int(row["ads"]) for row in points)
    check("rent-decisions/zh",*(room_totals(k) for k in (800,750,700)))
    assert seen == set(charts), set(charts)-seen
    print(f"Checked {len(seen)} chart tables with {count} values including denominators.")


if __name__ == "__main__":
    verify()
