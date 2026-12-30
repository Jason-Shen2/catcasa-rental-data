#!/usr/bin/env python3
"""Extract the approved aggregates, build the static page, or verify the release."""

import argparse
import csv
import io
import json
import re
from decimal import Decimal
from html import escape
from math import ceil
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT.parent / "docs" / "studio-or-room"
SOURCE = ROOT / "source.json"
ATLAS = "https://catcasa.io/en/rent-atlas"
MINIMUM = 30
DEFAULT = "porto"
FIELDS = ("n", "p25", "median", "p75")
COUNTRIES = {"DE": "Germany", "ES": "Spain", "FR": "France", "IT": "Italy", "PT": "Portugal"}
KINDS = ("room", "studio")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)


def json_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2, default=float) + "\n"


def extract(snapshot):
    markets = {row["id"]: row for row in snapshot["markets"]}
    eligible = {}
    for row in snapshot["groups"]:
        if row["type"] in KINDS and row["currency"] == "EUR" and row["n"] >= MINIMUM:
            side = eligible.setdefault(row["id"], {})
            require(row["type"] not in side, f"Duplicate group for {row['id']}")
            require(markets[row["id"]]["countryCode"] == row["countryCode"], "Country mismatch")
            side[row["type"]] = {name: row[name] for name in FIELDS}
    areas = []
    for key, groups in eligible.items():
        if len(groups) != len(KINDS):
            continue
        market = markets[key]
        areas.append({
            "id": key,
            "name": {"lisbon": "Lisbon", "milan": "Milan"}.get(key, market["localName"]),
            "country": market["countryCode"],
            "browse_path": market["browsePath"],
            **groups,
        })
    areas.sort(key=lambda row: row["name"].casefold())
    return {
        "observed_utc": snapshot["at"], "term": "long", "currency": "EUR",
        "minimum_ads_per_type": MINIMUM, "source": ATLAS, "areas": areas,
    }


def analyze(source):
    require(source["observed_utc"] == "2026-12-26T14:03:51.896Z", "Wrong snapshot")
    require((source["term"], source["currency"], source["minimum_ads_per_type"], source["source"])
            == ("long", "EUR", MINIMUM, ATLAS), "Wrong sample criteria")
    areas = source["areas"]
    require(len(areas) == 11 and len({row["id"] for row in areas}) == 11, "Expected 11 unique areas")
    for area in areas:
        require(area["country"] in COUNTRIES, "Unknown country")
        require(re.fullmatch(r"[a-z0-9-]+", area["id"]), "Invalid area ID")
        require(area["browse_path"] in ("/explore", "/paris", "/cities/" + area["id"]), "Invalid browse path")
        for kind in KINDS:
            group = area[kind]
            require(type(group["n"]) is int and group["n"] >= MINIMUM, "Group too small")
            prices = [Decimal(group[key]) for key in FIELDS[1:]]
            require(0 < prices[0] <= prices[1] <= prices[2], "Invalid quartiles")
            require(all(price == price.quantize(Decimal("0.01")) for price in prices), "More than two decimals")
    return [{
        **row,
        "median_gap": row["studio"]["median"] - row["room"]["median"],
        "quartile_gap": row["studio"]["p25"] - row["room"]["p75"],
    } for row in areas]


def euro(value):
    precision = 0 if value == int(value) else 2
    return f"€{value:,.{precision}f}"


def delta(value):
    return ("+" if value > 0 else "−" if value < 0 else "") + euro(abs(value))


def axis(area):
    return ceil(Decimal(max(area[kind]["p75"] for kind in KINDS)) / 250) * 250


def search_url(area, kind):
    query = urlencode({
        "term": "long", "types": kind, "lang": "en",
        "utm_source": "catcasa_editorial", "utm_medium": "referral",
    })
    return f"https://catcasa.io{area['browse_path']}?{query}"


def render_row(row):
    data = " ".join(
        f'data-{kind}="' + ",".join(str(row[kind][key]) for key in FIELDS) + '"'
        for kind in KINDS
    )
    bands = []
    for kind in KINDS:
        g = row[kind]
        bands.append(f'<td><strong>{euro(g["median"])}</strong>'
                     f'<small>{euro(g["p25"])}–{euro(g["p75"])}</small><small>{g["n"]:,} ads</small></td>')
    return (
        f'<tr data-area="{row["id"]}" data-browse="{row["browse_path"]}" {data}>'
        f'<th scope="row">{escape(row["name"])}<small>{COUNTRIES[row["country"]]}</small></th>'
        + "".join(bands)
        + f'<td>{delta(row["median_gap"])}</td><td>{delta(row["quartile_gap"])}</td></tr>'
    )


def render(data):
    areas = data["areas"]
    area = next(row for row in areas if row["id"] == DEFAULT)
    limit = axis(area)
    slots = {
        "OPTIONS": "\n".join(
            f'<option value="{row["id"]}"' + (" selected" if row["id"] == DEFAULT else "")
            + f'>{escape(row["name"])}</option>' for row in areas
        ),
        "TABLE": "\n".join(render_row(row) for row in areas),
        "AREA_ID": escape(area["id"]), "AREA": escape(area["name"]), "AXIS_MID": euro(limit / 2), "AXIS_MAX": euro(limit),
        "MEDIAN_GAP": delta(area["median_gap"]), "QUARTILE_GAP": delta(area["quartile_gap"]),
        "TOTAL_GAP": euro(area["median_gap"] * 5),
    }
    for kind in KINDS:
        g = area[kind]
        slots.update({
            f"{kind.upper()}_N": f'{g["n"]:,} ads',
            f"{kind.upper()}_MEDIAN": euro(g["median"]),
            f"{kind.upper()}_RANGE": f'{euro(g["p25"])}–{euro(g["p75"])}',
            f"{kind.upper()}_INPUT": str(g["median"]),
            f"{kind.upper()}_TOTAL": euro(g["median"] * 5),
            f"{kind.upper()}_BROWSE": escape(search_url(area, kind)),
            f"{kind.upper()}_PLOT": ";".join(
                f"--{key}:{Decimal(g[key]) * 100 / limit:.4f}%" for key in FIELDS[1:]
            ),
        })
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: slots[m[1]],
                  (ROOT / "page.html").read_text(encoding="utf-8"))


def files(source, rows):
    data = {**source, "areas": rows}
    flat = [{
        "observed_utc": data["observed_utc"], "currency": data["currency"], "area_id": row["id"],
        "area_name": row["name"], "country_code": row["country"],
        **{f"{kind}_{key}": row[kind][key] for kind in KINDS for key in FIELDS},
        "median_gap": row["median_gap"], "quartile_gap": row["quartile_gap"],
    } for row in rows]
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(flat[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(flat)
    return {"index.html": render(data), "studio-room.json": json_text(data), "studio-room.csv": out.getvalue()}


def check_table(path, source):
    """Reconcile the complete eligible set with the public rent atlas CSV."""
    groups = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for item in csv.DictReader(handle):
            require(item["observed_utc"] == source["observed_utc"] and item["source"] == ATLAS, "Mixed sources")
            kind, n = item["listing_type"], int(item["listing_count"])
            if item["currency"] != "EUR" or kind not in KINDS or n < MINIMUM:
                continue
            scope = (item["country_code"], item["area_id"])
            row = groups.setdefault(scope, {})
            require(kind not in row, "Duplicate area and type")
            row[kind] = {"n": n, **{k: Decimal(item["monthly_" + k]) for k in FIELDS[1:]}}
    pairs = {key: row for key, row in groups.items() if all(k in row for k in KINDS)}
    published = {(a["country"], a["id"]): {k: a[k] for k in KINDS} for a in source["areas"]}
    require(pairs == published, "The qualifying area set or the underlying figures differ")


def publish():
    source = read(SOURCE)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for name, content in files(source, analyze(source)).items():
        (PUBLIC / name).write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", type=Path, help="Replace source.json with the aggregates from this snapshot")
    parser.add_argument("--snapshot", type=Path, help="Also verify that the source matches all eligible snapshot groups")
    parser.add_argument("--write", action="store_true", help="Regenerate the static page, CSV and JSON")
    parser.add_argument("--atlas", type=Path, help="Check the published rent atlas CSV against the complete selection")
    args = parser.parse_args()
    if args.extract:
        extracted = extract(read(args.extract))
        analyze(extracted)
        SOURCE.write_text(json_text(extracted), encoding="utf-8")
    source = read(SOURCE)
    if args.snapshot:
        require(source == extract(read(args.snapshot)), "Local source differs from the supplied snapshot")
    if args.atlas:
        check_table(args.atlas, source)
    rows = analyze(source)
    for name, content in files(source, rows).items():
        target = PUBLIC / name
        if args.write:
            target.write_text(content, encoding="utf-8")
        else:
            require(target.read_text(encoding="utf-8") == content, f"Stale output: {name}")
    for row in rows:
        print(f'{row["name"]:18s} {delta(row["median_gap"]):>10s} {delta(row["quartile_gap"]):>10s}')
    print("Verified 11 long-term EUR room and studio pairs of aggregates.")


if __name__ == "__main__":
    main()
