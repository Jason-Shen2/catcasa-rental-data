"""Compare public station walks and aggregated room counts at seven Milan civic addresses."""
from html import escape as e
from pathlib import Path
import json

from verify_classrooms import check, CAPS, WALKS, KEYS, FOLDER

COPY = json.loads((Path(__file__).parent / "classrooms_copy.json").read_text(encoding="utf-8"))
NOTES = list(COPY.values())
FILES = [n["slug"] + ".html" for n in NOTES]
REFS = {
    "bo": "https://catcasa.io/en/milan/near-bocconi",
    "bi": "https://catcasa.io/it/milan/near-bicocca",
    "bocdirections": "https://www.unibocconi.it/en/campus/buildings-and-classrooms/how-reach-bocconi-campus",
    "bocrooms": "https://www.unibocconi.it/en/campus/buildings-and-classrooms/buildings",
    "bicdirections": "https://www.unimib.it/dove-siamo/come-raggiungerci",
    "bicrooms": "https://en.unimib.it/reach-us/campus-milan",
    "tibaldi": "https://www.rfi.it/it/stazioni/milano-tibaldi-universit--bocconi.html",
    "greco": "https://www.rfi.it/it/stazioni/milano-greco-pirelli.html",
    "ds634": "https://dati.comune.milano.it/dataset/ds634-numeri-civici-coordinate"
}
META = "https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/docs/milan-classrooms"
CSV = ["addresses", "station-points", "station-walks", "room-scope", "room-walks", "room-pairs", "room-margin"]
WHEN = "2026-12-18"
HEAD = {"u1": "U1", "u16a": "U16 · 5", "u16b": "U16 · 7", "u7": "U7",
        "sarfatti": "Sarfatti", "roentgen": "Roentgen", "sraffa": "Sraffa"}
STATIONS = {"bocconi": {"tibaldi": "S9 Tibaldi", "porta-romana": "M3 Porta Romana", "crocetta": "M3 Crocetta"},
            "bicocca": {"greco": "Greco Pirelli", "bicocca": "M5 Bicocca", "ponale": "M5 Ponale"}}


def mmss(x):
    seconds = (x + 50) // 100
    return f"{seconds // 60}:{seconds % 60:02d}"


def select(key, label, options, default):
    items = "".join(f'<option value="{code}"{" selected" if code == default else ""}>{e(text)}</option>'
                    for code, text in options)
    return f'<label for="cw-{key}">{e(label)}<select id="cw-{key}" name="{key}">{items}</select></label>'


def table(header, lines, caption):
    columns = "".join(f'<th scope="col">{e(v)}</th>' for v in header)
    cells = "".join('<tr><th scope="row">' + e(row[0]) + '</th>' +
                    "".join(f"<td>{e(v)}</td>" for v in row[1:]) + "</tr>" for row in lines)
    return f'<table><caption>{e(caption)}</caption><thead><tr>{columns}</tr></thead><tbody>{cells}</tbody></table>'


def link(url, title):
    return f'<a href="{e(url)}">{e(title)}</a>'


def build_data(campus):
    doors, nodes, seconds, single, pairs, tests = check()
    keys, stations = KEYS[campus], STATIONS[campus]
    labels = {k: doors[k]["label"] + "  /  " + doors[k]["address"] for k in keys}
    short = {k: HEAD[k] for k in keys}
    legs, arrival = {}, []
    for code, label in stations.items():
        ns = [n for n, r in nodes.items() if r["station"] == code]
        assert 4 <= len(ns) <= 10
        row = [label + " (" + str(len(ns)) + ")"]
        # Keep point identity across days and directions. Never combine the best legs from different points.
        legs[label] = []
        for n in ns:
            legs[label].append({k: seconds[k, n, "go"] + seconds[k, n, "back"] for k in keys})
        for k in keys:
            sec = [seconds[k, n, "go"] for n in ns]
            row.append(mmss(min(sec)) + "–" + mmss(max(sec)))
        arrival.append(row)
    chosen = {}
    for (a, b, cap, t), row in pairs.items():
        if a not in keys or keys.index(a) > keys.index(b):
            continue
        # Room data contains aggregate counts only. No individual identifiers or locations.
        x, _, y, pts = tests[a, b, cap, t]
        chosen[f"{a}/{b}/{cap}/{t}"] = [single[a, cap, t][0], *row, x, y, pts]
    data = {"keys": keys, "short": short, "pairs": chosen, "stations": legs}
    return labels, arrival, data


def render(c, page, as_json, org):
    campus = "bicocca" if c["lang"] == "it" else "bocconi"
    it = campus == "bicocca"
    other = COPY["bocconi" if it else "bicocca"]
    ref = "bic" if it else "boc"
    cap, t = ("700", 15) if it else ("800", 25)
    labels, arrival, data = build_data(campus)
    keys, vals = data["keys"], data["pairs"]
    a, b = keys[:2]
    short = data["short"]
    defaults = {"a": a, "b": b, "cap": cap, "min": str(t), "days": "3"}
    data["initial"] = defaults
    choices = list(labels.items())
    prices = [(k, c["nobudget"] if k == "all" else (k + " €" if it else "€" + k)) for k in CAPS]
    controls = "".join([select("a", c["address1"], choices, a), select("b", c["address2"], choices, b),
                        select("cap", c["prices"], prices, cap),
                        select("min", c["minutes"], [(str(x), str(x) + " min") for x in WALKS], str(t))])
    days = select("days", c["weekday"], [(str(i), str(i)) for i in range(6)], "3")
    simple = []
    for m in WALKS:
        _, left, right, common, *_ = vals[f"{a}/{b}/{cap}/{m}"]
        simple.append([str(m) + " min", str(left), str(right), str(common)])
    intro_table = table([c["labeltime"], short[a], short[b], c["alls"]], simple, c["static"])
    # Split the arrival table into narrow, address-first groups for small screens.
    groups = []
    for i in range(0, len(keys), 2):
        cols = keys[i:i + 2]
        groups.append(table([c["at"]] + [short[k] for k in cols],
                            [[r[0], *r[i + 1:i + 1 + len(cols)]] for r in arrival],
                            " · ".join(labels[k] for k in cols)))
    refs = [(REFS[ref + "rooms"], c["rooms"]), (REFS[ref + "directions"], c["directions"]),
            (REFS["greco" if it else "tibaldi"], c["station"]),
            (REFS["ds634"], "Comune di Milano · DS634"), ("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0"),
            ("https://www.openstreetmap.org/copyright", "© OpenStreetMap contributors"),
            ("https://opendatacommons.org/licenses/odbl/1-0/", "ODbL 1.0")]
    related = [(REFS[ref[:2]], c["live"]), (("bicocca-linee" if it else "bocconi-budget") + ".html", c["past"]),
               (other["slug"] + ".html", c["cross"])]
    downloads = "".join(f'<li><a download href="milan-classrooms/{code}.csv">{e(s)} ↓ CSV</a></li>'
                        for code, s in zip(CSV, c["data"]))
    link_list = lambda rows: "".join("<li>" + link(*r) + "</li>" for r in rows)
    stats = "".join(f'<div><dt>{e(c[s])}</dt><dd id="cw-{k}"></dd></div>' for k, s in (
        ("n", "count"), ("l", "one"), ("r", "two"), ("any", "either"), ("points", "pins"), ("total", "city")))
    label = e(c["label"])
    body = f"""<article id="walk-class">
<header class="cw-intro">
<div><div class="kicker"><strong>{label}</strong><time datetime="{WHEN}">{c['date']}</time></div>
<h1>{e(c["title"])}</h1><p class="lede">{e(c["intro"])}</p>
<p class="cw-jump"><a href="#compare" hidden data-tool>{c["click"]} ↓</a><a href="#data">{c["source"]} ↓</a></p></div>
<figure class="cw-summary">{intro_table}<figcaption>{c['limitshort']}</figcaption></figure>
</header>
<section class="cw-read"><h2>{c["guide"]}</h2>
<div><p>{e(c["main"][0])}</p><p>{e(c["main"][1])}</p><p class="cw-tip">{e(c["take"])}</p></div></section>
<section id="compare" hidden data-tool>
<h2>{c["click"]}</h2><p>{e(c["method"])}</p>
<div class="cw-controls">{controls}</div>
<div class="cw-output" aria-live="polite" aria-atomic="true">
<h3 id="cw-selection"></h3><dl class="cw-stats">{stats}</dl>
<div class="cw-margin"><div><strong>{c['example']}</strong><p>{e(c['small'])}</p></div>
<div id="cw-test"></div></div></div>
<div class="cw-line"><a id="cw-share" href="#compare">{c["share"]}</a>
<button type="button" id="cw-reset">{c["clear"]}</button></div>
</section>
<section class="cw-read"><h2>{c['walktitle']}</h2><div><p>{e(c['rail'][0])}</p><p>{e(c['rail'][1])}</p></div></section>
<figure id="cw-arrivals">{''.join(groups)}<figcaption>{c["walking"]}</figcaption></figure>
<section class="cw-read cw-insight"><h2>{c["weekfacts"]}</h2><p>{e(c["detail"])}</p></section>
<section id="cw-split" hidden data-tool>
<div><h2>{c["week"]}</h2><p>{e(c["dayline"])}</p>{days}</div>
<figure aria-live="polite" aria-atomic="true"><h3 id="cw-schedule"></h3><div id="cw-bars"></div>
<figcaption>{e(c["weeklabel"])}</figcaption></figure>
</section>
<section class="cw-read"><h2>{c['related']}</h2><ul>{link_list(related)}</ul></section>
<section id="data" class="cw-read"><div><h2>{c["ref"]}</h2><ul>{downloads}
<li>{link(META, c['evidence'])}</li></ul></div>
<div><p>{e(c['provenance'])}</p><p>{e(c["season"])}</p><p>{e(c["method2"])}</p>
<p>{e(c['alert'])}</p><ul>{link_list(refs)}</ul></div></section>
</article>
<script id="cw-data" type="application/json">{as_json(data)}</script>
<script defer src="milan-classrooms/compare.js"></script>"""
    schema = {"@type": "Article", "headline": c["title"], "author": org, "datePublished": WHEN,
              "dateModified": WHEN, "citation": [url for url, _ in refs[:4]] + [META],
              "about": {"@type": "CollegeOrUniversity", "name": c["label"], "url": REFS[ref + "rooms"]}}
    page(c["slug"] + ".html", c["title"], c["intro"], body, c["lang"], schema)
