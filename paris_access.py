"""Paris station access, observed 2026-12-18 UTC. No external dependencies."""
from csv import DictReader
from hashlib import sha256
from html import escape
from itertools import combinations, product
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import json

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "docs" / "paris"
TABLE = DATA / "paris-line-pairs.csv"


def unique_keys(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate Paris translation key")
    return data


COPY = json.loads((ROOT / "paris_access_copy.json").read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
LINES = ["M1", "M2", "M3", "M3bis", "M4", "M5", "M6", "M7", "M7bis", "M8", "M9", "M10", "M11", "M12", "M13", "M14", "RER A", "RER B", "RER C", "RER D", "RER E"]
PAIRS = list(combinations(LINES, 2))
PRICES = ["1000", "1500", "1800", "2000", "2500", "all"]
TIMES = ["5", "10", "15", "20", "25", "all"]


def verify():
    """Validate totals, intersections, monotonicity and live-source audit counts."""
    assert sha256(TABLE.read_bytes()).hexdigest() == "5a26255c1fcf38047f29968623a1e19de092ab39a917e624c334966aeaf17b82"
    stats, budgets, previous = {}, {}, {}
    assert set(COPY) == {"fr", "en", "zh"}
    assert all(c.keys() == COPY["fr"].keys() and all(c.values()) for c in COPY.values())
    with TABLE.open(encoding="utf-8", newline="") as src:
        rows = DictReader(src)
        for price, walk in product(PRICES, TIMES):
            # Keep only aggregate counts. Each count fits in a single digit for these eight ads.
            marginal, shared, union = {}, [], []
            for a, b in PAIRS:
                r = next(rows)
                assert (r["date_utc"], r["sample_ads"]) == ("2026-12-18", "8")
                assert (r["ceiling_eur"], r["walk_limit_min"], r["line_a"], r["line_b"]) == (price, walk, a, b)
                size, x, y, span, unique = (int(r[k]) for k in ("within_budget", "hits_a", "hits_b", "both", "distinct_ids"))
                assert 0 <= span <= min(x, y) <= max(x, y) <= unique == x + y - span <= size <= 8
                assert budgets.setdefault(price, size) == size
                assert marginal.setdefault(a, x) == x and marginal.setdefault(b, y) == y
                shared.append(span)
                union.append(unique)
            counts = [marginal[k] for k in LINES]
            current = counts + shared + union
            for axis, value in [("time", price), ("price", walk)]:
                other = previous.get((axis, value))
                if other:
                    assert all(m <= n for m, n in zip(other, current))
                previous[axis, value] = current
            stats[price + "-" + walk] = {"n": budgets[price], "hits": counts, "both": shared}
        assert next(rows, None) is None
    assert list(budgets.values()) == [0, 2, 3, 5, 6, 8]
    assert sum(stats["all-all"]["hits"]) == 89

    def pair(price, walk, a, b):
        point = stats[price + "-" + walk]
        x, y = [point["hits"][LINES.index(name)] for name in (a, b)]
        span = point["both"][PAIRS.index((a, b))]
        return x, y, span, x + y - span

    assert pair("all", "all", "M7", "M7bis") == (6, 7, 6, 7)
    assert pair("all", "10", "M7", "M7bis") == (4, 4, 3, 5)
    assert pair("2000", "10", "M7", "M7bis") == (2, 2, 1, 3)
    assert pair("2000", "15", "M7", "M7bis") == (2, 3, 2, 3)
    assert pair("2000", "20", "M7", "M7bis") == (4, 4, 3, 5)
    assert pair("all", "all", "M7", "M10") == (6, 0, 0, 6)
    with (DATA / "sources.csv").open(encoding="utf-8", newline="") as src:
        checks = list(DictReader(src))
    assert len({r["public_source"] for r in checks}) == len(checks) == 37
    for item in checks:
        assert item["id_set_and_nearest_line_times"] == "matched" and item["checked_utc"].startswith("2026-12-18T")
        u = urlsplit(item["public_source"])
        assert u.scheme == "https" and u.hostname == "catcasa.io"
        query = parse_qs(u.query)
        price = query.get("max", ["all"])[0]
        group = query.get("lines", [""])[0]
        if "/metro-" in u.path:
            group = next(name for name in LINES if name.lower().replace(" ", "-") == u.path.split("/metro-")[-1])
        if "," in group:
            count = pair(price, "all", *group.split(","))[3]
        elif group:
            count = stats[price + "-all"]["hits"][LINES.index(group)]
        else:
            count = 8
        assert int(item["ads"]) == count
    return stats


def data_object(base, url, org):
    return {
        "@type": "Dataset",
        "name": "Paris · Annonces en location et marche vers les stations de métro et de RER",
        "description": "Comparaison de 210 paires de lignes, six plafonds de loyer et six durées de marche pour huit annonces à Paris.",
        "url": url + "#metro", "creator": org, "datePublished": "2026-12-18", "temporalCoverage": "2026-12-18",
        "spatialCoverage": {"@type": "City", "name": "Paris", "containedInPlace": {"@type": "Country", "name": "France"}},
        "isBasedOn": "https://catcasa.io/fr/paris", "isAccessibleForFree": True,
        "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv",
                          "contentUrl": base + "paris/paris-line-pairs.csv"}]
    }


def display(name):
    return name.replace("bis", " bis")


def label(key):
    return f'<span data-copy="{key}">{escape(COPY["fr"][key])}</span>'


def field(name, key, choices, initial):
    options = "".join(f'<option value="{k}"{" selected" if k == initial else ""}>{escape(v)}</option>' for k, v in choices)
    return f'<label>{label(key)}<select id="pa-{name}">{options}</select></label>'


def section(as_json, repo):
    stats = verify()
    data = as_json({"lines": LINES, "settings": stats, "copy": COPY})
    options = [(v, display(v)) for v in LINES]
    first = field("first", "first", options, "M7")
    second = field("second", "second", options, "M7bis")
    price = field("price", "cap", [(n, n + " €") if n != "all" else (n, COPY["fr"]["anyRent"]) for n in PRICES], "2000")
    time = field("walk", "time", [(n, n + " min") if n != "all" else (n, COPY["fr"]["anyTime"]) for n in TIMES], "10")
    language = "".join(f'<option value="{k}" lang="{k}">{v["language"]}</option>' for k, v in COPY.items())
    strips = "".join(f'<b class="pa-{c}"></b>' for c in ["one", "overlap", "two"] + ["out"] * 5)
    a = stats["2000-10"]["hits"]
    recaps = "".join(f'<li><span>{display(line)}</span><span class="pa-track" aria-hidden="true">'
                      f'<i style="width:{n/8*100}%"></i></span><b>{n}</b></li>' for line, n in zip(LINES, a))
    return f"""
<section id="metro" class="pa" aria-labelledby="pa-title" lang="fr">
<span class="pa-pin" id="metro-en"></span><span class="pa-pin" id="metro-zh"></span>
<header>
<div class="pa-top"><p class="kicker"><strong>CatCasa · Paris</strong><time datetime="2026-12-18">{label("date")}</time></p>
<select id="pa-language" aria-label="Langue / Language / 语言" hidden>{language}</select></div>
<h2 id="pa-title">{label("title")}</h2>
<p class="lede">{label("blurb")}</p>
</header>
<div id="pa-controls" hidden>{first}{second}{price}{time}</div>
<noscript><p>Exemple à 2 000 € maximum et dix minutes à pied, lignes 7 et 7 bis. Le CSV contient tous les seuils.</p></noscript>
<div class="pa-grid">
<figure class="pa-panel">
<div id="pa-live" role="status" aria-atomic="true">
<p class="pa-head"><span id="pa-count">3</span>{label("count")}</p>
<p class="pa-total" id="pa-total">2 (M7) + 2 (M7 bis) − 1 = 3</p>
<p id="pa-more">Une annonce en plus avec M7 bis</p></div>
<div id="pa-strip" aria-hidden="true">{strips}</div>
<dl>
<div><dt><i class="pa-one"></i><span id="pa-one">M7</span> {label("only")}</dt><dd id="pa-a">1</dd></div>
<div><dt><i class="pa-overlap"></i>{label("both")}</dt><dd id="pa-common">1</dd></div>
<div><dt><i class="pa-two"></i><span id="pa-two">M7 bis</span> {label("only")}</dt><dd id="pa-b">1</dd></div>
<div><dt><i class="pa-out"></i>{label("neither")}</dt><dd id="pa-out">5</dd></div>
</dl>
<figcaption>{label("within")} <b id="pa-size">5 / 8</b> · {label("sample")} <b>8</b></figcaption>
<div class="pa-buttons" hidden>
<button type="button" id="pa-save">{label("download")} ↓</button>
<button type="button" id="pa-reset">{label("reset")}</button></div>
</figure>
<div class="pa-route">
<p class="label">{label("guide")}</p>
<h3>{label("h31")}</h3>
<p>{label("quote")}</p>
<div class="pa-path" aria-hidden="true">
<span>Danube</span><i><b>7 bis</b></i><span>Louis Blanc</span><i><b>7</b></i><span>Jussieu</span></div>
<h3>{label("h32")}</h3><p>{label("meaning")}</p>
<h3>{label("h33")}</h3><p>{label("last")}</p>
</div></div>
<details id="pa-all"><summary>{label("press")} <span id="pa-context">2 000 € · 10 min</span></summary>
<ul id="pa-recap">{recaps}</ul></details>
<details><summary>{label("how")}</summary><p>{label("context")}</p></details>
<p class="pa-note">{label("caution")}</p>
<div class="pa-sources"><strong>{label("source")}</strong>
<a href="paris/catcasa-paris-jussieu-fr.pdf" type="application/pdf" hreflang="fr" download>{label("handout")}</a>
<a href="paris/paris-line-pairs.csv" download>{label("csv")} (CSV)</a>
<a href="{repo}/tree/main/docs/paris" hreflang="fr">{label("checks")}</a>
<a href="https://data.iledefrance-mobilites.fr/explore/dataset/emplacement-des-gares-idf/">Île-de-France Mobilités · {label("lines")}</a>
<a href="https://www.math.sorbonne-universite.fr/localisation/">Sorbonne Université · {label("place")}</a>
<a href="https://catcasa.io/fr/paris" id="pa-browse">CatCasa · {label("browse")}</a>
</div>
</section>
<script type="application/json" id="pa-input">{data}</script>
<script defer src="paris/access.js"></script>"""


if __name__ == "__main__":
    verify()
    print("Verified 37 source counts and 7,560 line comparisons across 36 budget and walk settings.")
