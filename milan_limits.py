"""Count unique room ads when two Milan campus searches use different rent limits."""
import csv
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parent
DOC = ROOT / "docs"
DATA = DOC / "data"
SLUG, FOLDER = "milan-campus-budgets", "milan-limits"
FILE = "milan-room-limits.csv"
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
STAMP = "2026-12-18"
LIMITS = [500, 550, 600, 650, 675, 700, 750, 800, 850, 900]
SCHOOLS = [
    "https://www.naba.it/it/faq/proposta-accademica/campus-naba-sedi",
    "https://www.ied.it/milano"
]
CITATIONS = [BASE + f for f in ("data/campus-pairs.csv", "data/asking-rents.csv",
                                  "data/budget-counts.csv", "methods.html#campus-pairs")] + SCHOOLS


def read(name):
    with (DATA / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def model():
    pins = json.loads((DATA / "milan-campus-rooms.geojson").read_text(encoding="utf8"))
    campuses = {}
    for pin in pins["features"]:
        p = pin["properties"]
        assert p["date_utc"] == "2026-12-17" and p["radius_metres"] == 2000
        if p["room_ads"] >= 5:
            campuses[p["campus"]] = dict(name=p["name"], area=p["area"], size=p["room_ads"], hits=[])
    assert len(campuses) == 10
    budgets = {(r["area"], int(r["monthly_ceiling"])): int(r["at_or_below"])
               for r in read("budget-counts.csv") if r["scope"] == "campus" and r["unit"] == "room"}
    for c in campuses.values():
        c["hits"] = [budgets[c["area"], limit] for limit in LIMITS]
        assert 0 <= min(c["hits"]) and c["hits"] == sorted(c["hits"]) and max(c["hits"]) <= c["size"]
    common = defaultdict(dict)
    for r in read("campus-pairs.csv"):
        if r["ceiling_eur"] == "all":
            continue
        a, b, cap = r["campus_a"], r["campus_b"], int(r["ceiling_eur"])
        x, y, z, n = (int(r[k]) for k in ("hits_a", "hits_b", "both", "distinct_ids"))
        assert a < b and cap not in common[a,b]
        assert x == budgets[campuses[a]["area"],cap] and y == budgets[campuses[b]["area"],cap]
        assert 0 <= z <= min(x,y) and n == x + y - z
        common[a,b][cap] = z
    assert set(common) == set(combinations(sorted(campuses), 2))
    overlaps = {}
    for pair, values in common.items():
        assert sorted(values) == LIMITS
        z = [values[c] for c in LIMITS]
        assert z == sorted(z)
        overlaps["|".join(pair)] = z
    return dict(campuses=campuses, overlaps=overlaps, limits=LIMITS)


def counts(m, a, b, i, j):
    # One ad ID carried one asking rent across the snapshot. Both filters must pass.
    x, y = m["campuses"][a]["hits"][i], m["campuses"][b]["hits"][j]
    z = m["overlaps"]["|".join(sorted((a, b)))][min(i, j)]
    return (x, y, x - z, y - z, z, x + y - z)


def export(m):
    out = DOC / FOLDER / FILE
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("campus_a campus_b cap_a_eur cap_b_eur hits_a hits_b only_a only_b both distinct_ids".split())
        for a, b in combinations(sorted(m["campuses"]), 2):
            for i, j in product(range(len(LIMITS)), repeat=2):
                r = counts(m, a, b, i, j)
                assert r[5] == counts(m, b, a, j, i)[5] and min(r) >= 0
                w.writerow([a, b, LIMITS[i], LIMITS[j], *r])
    return out


def homes():
    areas = ("NABA Milan", "IED - Sciesa")
    values = {(r["area"],r["unit"]): (int(r["ads"]), int(r["median"])) for r in read("asking-rents.csv")
              if r["area"] in areas and r["scope"] == "campus" and r["unit"] in ("room","studio","apartment")}
    return [[values[area, kind] for area in areas] for kind in ("room","studio","apartment")]


if __name__ == "__main__":
    print(export(model()))

COPY = json.loads((ROOT / "milan_limits_copy.json").read_text(encoding="utf8"))
NOTE = dict(COPY["zh"], slug=SLUG, updated="2026-12-18T22:48:00Z")


def view(k, t, m):
    a, b, i, j = "naba", "ied-sciesa", 8, 7
    x, y, left, right, z, u = counts(m, a, b, i, j)
    def text(key):
        return escape(t[key])
    def price(p):
        return f"€{p:,}" if k != "it" else f"{p:,} €".replace(",", ".")
    def select(field, options, current):
        items = ''.join(f'<option value="{v}"{" selected" if v == current else ""}>{escape(label)}</option>'
                        for v, label in options)
        return f'<label>{text(field)}<select data-key="{field}" disabled>{items}</select></label>'
    camps = [(key, p["name"]) for key,p in m["campuses"].items()]
    money = [(idx, price(p)) for idx,p in enumerate(LIMITS)]
    selectors = select("collegeA", camps, a) + select("ceilingA", money, i)
    selectors += select("collegeB", camps, b) + select("ceilingB", money, j)
    stats = ''.join(f'<div><dt>{label}</dt><dd data-count="{code}">{n}</dd></div>'
                    for label,code,n in zip(t["aside"], ["left","shared","right"], [left,z,right]))
    heading = "".join(f'<th scope="col">{p}</th>' for p in LIMITS)
    cells = []
    maximum = counts(m,a,b,9,9)[5]
    for row,p in enumerate(LIMITS):
        cols = []
        for col,q in enumerate(LIMITS):
            number = counts(m,a,b,row,col)[5]
            selected = row == i and col == j
            tip = text("cell").format(p=p,q=q,u=number)
            tint = (number * 5 + maximum - 1) // maximum
            cols.append(f'<td><button type="button" disabled class="ml-t{tint}" data-a="{row}" data-b="{col}" '
                        f'aria-pressed="{str(selected).lower()}" tabindex="{0 if selected else -1}" aria-label="{tip}">{number}</button></td>')
        cells.append(f'<tr><th scope="row">{p}</th>{"".join(cols)}</tr>')
    rows = ""
    for unit,vals in zip(t["units"],homes()):
        metrics = ''.join(f'<td><b>{price(median)}</b><small>{t["cellCount"].format(n=n)}</small></td>' for n, median in vals)
        rows += f'<tr><th scope="row">{unit}</th>{metrics}</tr>'
    refs = ''.join(f'<li><a href="{url}">{label}</a></li>' for url,label in zip(CITATIONS,t["refs"]))
    sample = text("sample").format(sa=m["campuses"][a]["size"],sb=m["campuses"][b]["size"])
    summary = text("sum").format(x=x,y=y,z=z,u=u)
    swapped = text("swap").format(v=counts(m,a,b,j,i)[5])
    return f"""<article class="ml" id="{k}" lang="{text('lang')}">
<header><div><p class="ml-by">{text("chapter")}</p><h1>{text("title")}</h1></div>
<div><p>{text("intro")}</p><p class="ml-fine">{text("limit")}</p></div></header>
<section class="ml-calc" id="pick-{k}"><div class="ml-fields">
<h2>{text("pick")}</h2><p>{text("info")}</p>
<noscript><p>{text("nojs")}</p></noscript>
<div class="ml-selectors">{selectors}</div>
<div class="ml-controls"><button type="button" data-swap disabled>{text('switch')}</button>
<button type="button" data-reset disabled>{text('reset')}</button>
<a data-link href="#{k}/naba/850/ied-sciesa/800">{text('link')}</a></div>
<div class="ml-box"><div class="ml-number"><strong data-total>{u}</strong><span>{text('total')}</span></div>
<div class="ml-bar" aria-hidden="true"><i style="width:50%"></i><i style="width:0%"></i><i style="width:50%"></i></div>
<dl>{stats}</dl><div role="status" aria-atomic="true"><p data-sum>{summary}</p><p data-alt>{swapped}</p></div></div>
<p data-note class="ml-fine">{sample}</p></div>
<figure class="ml-plot"><h2>{text("grid")}</h2><figcaption>{text('caption')}</figcaption>
<p class="ml-names"><span data-name="a">A · NABA Milano</span><span data-name="b">B · IED Sciesa</span></p>
<table aria-label="{text('axis')}"><thead><tr><th scope="col">€</th>{heading}</tr></thead>
<tbody>{''.join(cells)}</tbody></table></figure></section>
<section class="ml-example"><div><p class="ml-by">NABA　/　IED Sciesa</p>
<h2>{text('compare')}</h2><p>{text('compIntro')}</p>
<table><caption>{text('table')}</caption><thead><tr><th scope="col">{text('kind')}</th><th scope="col">NABA</th><th scope="col">IED Sciesa</th></tr></thead><tbody>{rows}</tbody></table>
<p>{text('takeaway')}</p></div>
<div><p class="ml-by">Bocconi　/　NABA</p><h2>{text('same')}</h2><p>{text('sameText')}</p>
<a class="ml-try" href="#{k}/bocconi/800/naba/850" data-try>{text('sameLink')} ↑</a>
<h2>{text('commute')}</h2><p>{text('plan')}</p><p>{text('plan2')}</p></div></section>
<section class="ml-method"><div><p class="ml-by">{text('by')} · {text("date")}</p><h2>{text('method')}</h2>
<p>{text('methodText')}</p><p>{text('math')}</p></div>
<div><a class="primary" href="{FOLDER}/{FILE}" download>{text("download")} ↓</a>
<p><a href="https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/milan_limits.py">{text('source')}</a></p>
<ul>{refs}</ul><p><a href="milan-campus-map.html">{t['related'][0]}</a> · <a href="milan-room-comparison-calculator.html#{k}">{t['related'][1]}</a></p>
<p>{t['related'][2]} · <a href="https://catcasa.io/{k}/milan/near-naba">NABA</a> · <a href="https://catcasa.io/{k}/milan/near-ied-sciesa">IED Sciesa</a></p>
<a href="#pick-{k}" data-back>{text('back')} ↑</a></div></section></article>"""


def publish(page, as_json, org):
    m = model()
    export(m)
    tabs = ''.join(f'<a href="#{k}" lang="{t["lang"]}" data-lang="{k}">{t["name"]}</a>' for k,t in COPY.items())
    body = f'<div class="ml-langs" role="group" aria-label="语言 / Lingua / Language" translate="no">{tabs}</div>'
    for k,t in COPY.items():
        assert set(t) == set(COPY["zh"]) and len(t["refs"]) == len(CITATIONS)
        body += view(k,t,m)
    m["copy"] = {k:{key:t[key] for key in "lang title cell sum swap alone sample".split()} for k,t in COPY.items()}
    body += f'<script id="ml-data" type="application/json">{as_json(m)}</script><script defer src="{FOLDER}/limits.js"></script>'
    schema = {"@type":"Article","headline":NOTE["title"],"datePublished":STAMP,"dateModified":STAMP,"author":org,
              "citation":CITATIONS,"inLanguage":[t["lang"] for t in COPY.values()],
              "about":{"@type":"City","name":"Milano","containedInPlace":{"@type":"Country","name":"Italia"}},
              "hasPart":{"@type":"DigitalDocument","name":"Milan room ads at two different campus rent ceilings",
                         "encodingFormat":"text/csv","url":BASE + FOLDER + "/" + FILE}}
    page(SLUG+".html", NOTE["title"], NOTE["intro"], body, NOTE["lang"], schema)
