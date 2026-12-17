"""Describe the aggregate CSV files using the Tabular Data Package v1 format."""
import csv
import hashlib
import json
from pathlib import Path

KEYS = {
    "asking-rents": ["date_utc", "scope", "area", "unit"],
    "budget-counts": ["date_utc", "scope", "area", "unit", "monthly_ceiling"],
    "campus-and-line": ["campus_filter"],
    "campus-coverage": ["ceiling_eur"],
    "campus-distances": ["campus_a", "campus_b"],
    "campus-pairs": ["campus_a", "campus_b", "ceiling_eur"],
    "common-ads": ["line"],
    "line-sets": ["exact_line_set"],
    "milan-line-pairs": ["line_a", "line_b", "ceiling_eur"],
}
FIELDS = {
    "date_utc": ("date", "Day of observation in UTC."),
    "scope": ("string", "City, campus or metro view. Only city rows are additive across areas."),
    "area": ("string", "City name or filter label. Campus and metro views apply to Milan."),
    "unit": ("string", "Housing type as classified in the catalogue. A shared-room differs from a private room."),
    "currency": ("string", "ISO 4217 code for the listed monthly amount."),
    "ads": ("integer", "Number of distinct ad IDs in the complete group before filtering by rent."),
    "minimum": ("number", "Lowest advertised monthly rent in the group, in the row currency."),
    "maximum": ("number", "Highest advertised monthly rent in the group, in the row currency."),
    "median": ("number", "Middle asking rent, or mean of the two middle values. Blank for fewer than five ads."),
    "provider": ("string", "Source catalogue for this sample."),
    "monthly_ceiling": ("integer", "Inclusive monthly rent ceiling in the row currency."),
    "at_or_below": ("integer", "Distinct IDs at or below this monthly ceiling."),
    "line": ("string", "Milan metro line filter. The diagonal gives its full count."),
    "line_a": ("string", "First metro filter in an unordered pair."),
    "line_b": ("string", "Second metro filter in an unordered pair."),
    "exact_line_set": ("string", "Complete set of matching lines for each group of IDs. Plus signs join filters."),
    "campus_a": ("string", "First campus key in an unordered pair. See data/milan-campus-rooms.geojson."),
    "campus_b": ("string", "Second campus key in an unordered pair. See data/milan-campus-rooms.geojson."),
    "campus_filter": ("string", "Campus identifier for the two-kilometre search."),
    "ceiling_eur": ("string", "Inclusive monthly rent limit in EUR. The value all means no upper limit."),
    "hits_a": ("integer", "IDs in search A under the stated limit, including IDs shared with B."),
    "hits_b": ("integer", "IDs in search B under the stated limit, including IDs shared with A."),
    "both": ("integer", "IDs returned by both searches at this limit."),
    "distinct_ids": ("integer", "IDs returned by either search. Equals hits_a plus hits_b minus both."),
    "distinct_room_ads": ("integer", "Distinct room ad IDs in the row group."),
    "city_room_ads": ("integer", "Distinct Milan room ad IDs under the stated limit."),
    "filter_hits": ("integer", "Appearances across 13 campus filters. An ID may contribute several times."),
    "in_any": ("integer", "Distinct IDs in at least one campus area."),
    "one_campus": ("integer", "IDs inside exactly one area."),
    "multiple_campuses": ("integer", "IDs inside two or more areas, counted once."),
    "outside_all": ("integer", "Milan room IDs at this rent ceiling that fell outside all 13 searches."),
    "centre_distance_m": ("integer", "Great-circle distance between reference points, rounded to metres."),
    "circles_meet": ("integer", "1 if the unrounded distance is at most 4000 metres, otherwise 0."),
    "shared_ads_all": ("integer", "IDs in both campus areas with no rent ceiling."),
    "shared_ads_650_eur": ("integer", "Shared IDs asking at most EUR 650 per month. Blank for insufficient data."),
    "shared_ads_750_eur": ("integer", "Shared IDs asking at most EUR 750 per month. Blank for insufficient data."),
}
for i in range(1, 6):
    FIELDS[f"M{i}"] = ("integer", f"Distinct IDs shared between this row and the M{i} metro search.")


def resource(docs, key, title, desc):
    path = docs / "data" / (key + ".csv")
    raw = path.read_bytes()
    with path.open(encoding="utf-8", newline="") as f:
        parsed = csv.DictReader(f)
        names = parsed.fieldnames
        rows = list(parsed)
    pk = KEYS[key]
    assert len(rows) == len({tuple(r[k] for k in pk) for r in rows})
    fields = []
    for col in names:
        kind, text = FIELDS[col]
        if key == "milan-line-pairs" and col == "ceiling_eur":
            kind, text = "integer", "Inclusive monthly rent limit in EUR."
        required = col not in ("median", "shared_ads_650_eur", "shared_ads_750_eur")
        constraints = {"required": required}
        if kind in ("integer", "number"):
            constraints["minimum"] = 0
        if col == "circles_meet":
            constraints["maximum"] = 1
        if required:
            assert all(r[col] for r in rows)
        fields.append({"name": col, "type": kind, "description": text, "constraints": constraints})
    return {
        "profile": "tabular-data-resource", "name": key, "title": title,
        "description": desc, "path": path.relative_to(docs).as_posix(),
        "mediatype": "text/csv", "format": "csv", "encoding": "utf-8", "bytes": len(raw),
        "hash": "sha256:" + hashlib.sha256(raw).hexdigest(), "rowCount": len(rows),
        "schema": {"fields": fields, "primaryKey": pk, "missingValues": [""]},
    }


def publish(docs, files, base, title, description):
    assert set(files) == set(KEYS)
    payload = {
        "profile": "tabular-data-package", "name": "catcasa-asking-rents-2026-12-17",
        "title": title, "homepage": base, "description": description,
        "version": "2026.12.17",
        "contributors": [{"title": "CatCasa", "path": "https://catcasa.io/", "role": "author"}],
        "sources": [
            {"title": "CatCasa public rental catalogue. Spacest and XROSS HOUSE ads, 17 December 2026 UTC.",
             "path": base + "methods.html"},
            {"title": "Campus coordinates and derived distances only. © OpenStreetMap contributors, ODbL 1.0.",
             "path": "https://www.openstreetmap.org/copyright"},
        ],
        "resources": [resource(docs, k, *v) for k, v in files.items()],
    }
    assert sum(r["rowCount"] for r in payload["resources"]) == 1626
    (docs / "datapackage.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
