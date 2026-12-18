"""Check the public CatCasa release and dated examples. No rental requests."""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parent
ENDPOINT = "https://catcasa.io/api/agent/v1/mcp"
REGISTRY = "https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0"
PROTECTED = "https://catcasa.io/.well-known/oauth-protected-resource/api/agent/v1/mcp"
OPENAPI = "https://catcasa.io/api/agent/v1/openapi.json"
TOOLS = {"resolve_place", "search_listings", "get_listing", "check_availability",
         "compare_listings", "find_best_stays"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fetch(url):
    # Read only these fixed public URLs. Never send credentials or execute tool calls.
    request = Request(url, headers={"Accept": "application/json"})
    with urlopen(request, timeout=20) as response:
        require(response.status == 200 and response.url == url, "Check the public URL")
        data = response.read(2_000_001)
        require(len(data) <= 2_000_000, "Unexpected document size")
        return json.loads(data)


def check_server(record):
    require(record["name"] == "io.catcasa/rentals", "Publisher mismatch")
    require(record["version"] == "1.1.0", "Version mismatch")
    require(record["websiteUrl"] == "https://catcasa.io/ai?lang=en", "Website mismatch")
    require(record["remotes"] == [{"type": "streamable-http", "url": ENDPOINT}],
            "Connection details changed")


def check_public(saved, release, discovery, schema):
    record = release["server"]
    check_server(record)
    require(record == saved, "Registry data differs from this copy")
    status = release["_meta"]["io.modelcontextprotocol.registry/official"]
    require(status["status"] == "active", "Registry release no longer active")
    require(discovery["resource"] == ENDPOINT, "OAuth resource differs")
    require(discovery["authorization_servers"] == ["https://catcasa.io"],
            "Check the current authorization server")
    require(discovery["scopes_supported"] == ["rentals:read"], "Scope changed")
    require(schema["info"]["version"] == saved["version"], "API version changed")
    paths = {path for path, methods in schema["paths"].items() if "post" in methods}
    require(paths == {"/api/agent/v1/" + tool for tool in TOOLS}, "Tool set changed")
    return status["isLatest"]


def example_checks(directory):
    def table(name):
        with (directory / name).open(encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))

    reports = table("asking-rents.csv")

    def row(scope, area, unit):
        match, = [x for x in reports if (x["scope"], x["area"], x["unit"]) == (scope, area, unit)]
        require(match["date_utc"] == "2026-12-17" and match["currency"] == "EUR",
                "Wrong observation or currency")
        return tuple(match[k] for k in ("ads", "minimum", "median", "maximum"))

    require(row("city", "Milan", "room") == ("56", "450", "663.5", "1100"), "Milan")
    require(row("city", "Paris", "studio") == ("4", "1200", "", "2000"), "Paris")
    require(row("campus", "NABA Milan", "room") == ("7", "700", "850", "950"), "NABA")
    require(row("campus", "IED - Sciesa", "room") == ("8", "450", "835", "1100"), "IED")
    pair, = [p for p in table("milan-line-pairs.csv")
             if (p["line_a"], p["line_b"], p["ceiling_eur"]) == ("M1", "M5", "650")]
    a, b, both, count = [int(pair[k]) for k in ("hits_a", "hits_b", "both", "distinct_ids")]
    require((a, b, both, count) == (15, 10, 7, 18) and count == a + b - both, "Line overlap")
    def hits(a, b, cap):
        item, = [x for x in table("campus-pairs.csv")
                 if (x["campus_a"], x["campus_b"], x["ceiling_eur"]) == (a, b, cap)]
        return tuple(int(item[key]) for key in ("hits_a", "hits_b", "both", "distinct_ids"))

    require(hits("ied-sciesa", "naba", "all") == (8, 7, 0, 15), "Two campuses")
    require(hits("ied-sciesa", "naba", "800") == (4, 3, 0, 7), "Two campuses at €800")
    distance, = [x for x in table("campus-distances.csv")
                 if (x["campus_a"], x["campus_b"]) == ("ied-sciesa", "naba")]
    require(distance["centre_distance_m"] == "3257" and distance["circles_meet"] == "1",
            "Campus search circles")
    require((3 * 20 + 2 * 32, 3 * 27 + 2 * 24) == (124, 129), "Hypothetical minutes")
    pair, = [p for p in table("milan-line-pairs.csv")
             if (p["line_a"], p["line_b"], p["ceiling_eur"]) == ("M1", "M5", "700")]
    a, b, both, count = [int(pair[k]) for k in ("hits_a", "hits_b", "both", "distinct_ids")]
    require((a, b, both, count) == (23, 15, 11, 27) and count == a + b - both, "Line overlap")
    require((7000 - 180) / 5 == 1364, "Total budget after fees")
    # Two explicitly hypothetical Paris quotes. Deposits are kept separate.
    require((5 * (1250 + 120) + 180, 5 * 1390) == (7030, 6950), "Example totals")
    require((1250 + 120 + 180 + 1250, 1390 + 2000) == (2800, 3390), "Example cash")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="also read three public JSON documents")
    args = parser.parse_args()
    record = json.loads((BASE / "server.json").read_text(encoding="utf-8"))
    check_server(record)
    example_checks(BASE.parent / "docs" / "data")
    print("Saved server record and rental examples match.")
    if args.live:
        latest = check_public(record, fetch(REGISTRY), fetch(PROTECTED), fetch(OPENAPI))
        print(datetime.now(timezone.utc).isoformat(timespec="seconds"))
        print(record["name"], record["version"], "active, isLatest =", latest)
        print("Public OAuth metadata and six documented API paths match.")
        print("No sign-in, rental tool call or availability check was made.")


if __name__ == "__main__":
    main()
