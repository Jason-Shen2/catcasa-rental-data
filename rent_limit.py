"""Progressively enhanced rent calculator for the student workbook."""
import json
from html import escape
from pathlib import Path

COPY = json.loads(Path(__file__).with_name("rent_limit_copy.json").read_text(encoding="utf-8"))
EXAMPLE = {"total": 4000, "entry": 2150, "other": 75, "fees": 125, "months": 5, "advance": 1, "deposit": 2}
STATS = {"termCap": "700", "entryCap": "650", "termSpent": "3,750",
         "cashNeeded": "2,150", "returned": "1,300"}


def markets(rents, caps):
    rows = []
    for key, rent in sorted(rents.items()):
        scope, area, unit = key
        if not (scope == "city" and unit == "room" and rent["currency"] == "EUR" and int(rent["ads"]) >= 10):
            continue
        assert rent["date_utc"] == "2026-12-17" and rent["provider"] == "Spacest"
        rows.append({"city": area, "n": int(rent["ads"]), "low": int(rent["minimum"]),
                     "median": float(rent["median"]), "high": int(rent["maximum"]),
                     "points": sorted(caps[key].items())})
    assert [x["city"] for x in rows] == COPY["en"]["cities"].split("|")
    assert sum(x["n"] for x in rows) == 173
    assert sum(len(x["points"]) for x in rows) == 70
    assert all(row.keys() == COPY["en"].keys() and len(row["cities"].split("|")) == len(rows)
               for row in COPY.values())
    return rows


def span(key):
    return f'<span data-label="{key}">{escape(COPY["en"][key])}</span>'


def field(name, value):
    constraints = {"months": (1, 24, 1), "advance": (1, 24, 1), "deposit": (0, 12, 0.5)}
    minimum, maximum, step = constraints.get(name, (0, 1000000, 0.01))
    mode = "numeric" if step == 1 else "decimal"
    suffix = ' <span class="rl-unit">(€)</span>' if name not in constraints else ""
    return (f'<div class="rl-field rl-field-{name}"><label for="rl-{name}">{span(name)}{suffix}</label>'
            f'<input id="rl-{name}" data-key="{name}" type="number" required inputmode="{mode}" '
            f'min="{minimum}" max="{maximum}" step="{step}" value="{value}" aria-describedby="rl-note-{name}">'
            f'<small hidden id="rl-note-{name}"></small></div>')


def bar(row):
    count = dict(row["points"])[650]
    n = row["n"]
    return (f'<li><span data-city>{escape(row["city"])}</span><span class="rl-track" aria-hidden="true">'
            f'<i style="width:{100*count/n:.4f}%"></i><b style="width:0%"></b></span>'
            f'<span class="rl-ratio">{count} / {n}</span></li>')


def section(rents, caps, as_json):
    cities = markets(rents, caps)
    anchors = "".join(f'<span id="rent-limit-{lang}" class="rl-anchor"></span>' for lang in COPY if lang != "en")
    options = "".join(f'<option value="{k}" lang="{k}">{escape(v["lang"])}</option>' for k, v in COPY.items())
    inputs = "".join(field(k, v) for k, v in EXAMPLE.items())
    stats = "".join(f'<div><dt>{span(k)}</dt><dd data-value="{k}">€{v}</dd></div>' for k, v in STATS.items())
    bars = "".join(bar(row) for row in cities)
    data = as_json({"copy": COPY, "cities": cities})
    return f"""
<section id="rent-limit" class="rl" aria-labelledby="rl-heading" lang="en">
{anchors}
<div class="rl-top">
<p class="kicker"><strong>{span("caption")}</strong><span lang="en">CatCasa</span></p>
<select id="rl-language" aria-label="Language / Lingua / 语言 / Langue / Idioma" hidden>{options}</select></div>
<h2 id="rl-heading">{span("title")}</h2>
<p class="lede">{span("lead")}</p>
<noscript><p>The example below assumes a five-month stay, €4,000 for the stay, €2,150 on day one, €75 in monthly extras, €125 in fees, one month in advance and two months of deposit. Enable JavaScript to change the amounts.</p></noscript>
<div class="rl-work">
<form id="rl-form" autocomplete="off" novalidate hidden>
<div class="rl-fields">{inputs}</div>
<p class="rl-fine">{span("assume")}</p>
<div class="rl-buttons"><button type="button" id="rl-try">{span("nudge")}</button>
<button type="reset" id="rl-reset">{span("reset")}</button></div>
</form>
<div id="rl-answer">
<div class="rl-total" role="status" aria-atomic="true">
<span class="rl-total-name">{span("maxRent")}</span>
<strong id="rl-number">€650</strong>
<span id="rl-reason">{escape(COPY["en"]["byEntry"])}</span></div>
<dl id="rl-stats">{stats}</dl>
<div class="rl-download" hidden><button type="button" id="rl-export">{span("export")} ↓</button>
<p class="rl-fine">{span("privacy")}</p></div>
</div>
</div>
<div class="rl-findings">
<figure id="rl-chart" aria-labelledby="rl-chart-title">
<h3 id="rl-chart-title">{span("estimate")} <span id="rl-budget">€650</span></h3>
<p class="sub">{span("match")}</p>
<ul>{bars}</ul>
<div class="rl-key"><span><i></i>{span("exact")}</span><span><b></b>{span("maybe")}</span></div>
<figcaption>{span("note")} {span("facts")}</figcaption>
</figure>
<aside class="rl-background">
<p class="label">{span("example")}</p>
<p class="rl-tip">{span("tip")}</p>
<details><summary>{span("formula")}</summary><p>{span("detail")}</p></details>
<details><summary>{span("bins")}</summary><p>{span("method")}</p></details>
<p class="rl-links"><strong>{span("data")}</strong>
<a href="data/budget-counts.csv">{span("sourceOne")} ↗</a>
<a href="data/asking-rents.csv">{span("sourceTwo")} ↗</a></p>
</aside>
</div></section>
<script type="application/json" id="rent-limit-data">{data}</script>
<script defer src="rent-limit.js"></script>"""
