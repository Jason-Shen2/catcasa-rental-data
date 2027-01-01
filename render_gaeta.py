"""Static first-party full-month comparison, progressively enhanced on the device."""
from pathlib import Path
from html import escape
import json
from verify_gaeta import verify, generate, FLAT, covered, nights, ARRIVAL, DEPARTURE

HERE = Path(__file__).resolve().parent
COPY = json.loads((HERE / "gaeta_copy.json").read_text(encoding="utf-8"))
OUT = HERE / "docs" / "gaeta"
BASE = "https://jason-shen2.github.io/catcasa-rental-data/gaeta/"
ORG = {"@type": "Organization", "name": "CatCasa", "url": "https://catcasa.io/"}
PARK = "https://www.parchilazio.it/monteorlando-ricerca_dormire"
CHECKER = "https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_gaeta.py"
URLS = {"it": "", "en": "en.html", "zh": "zh.html"}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def render(code, prices):
    c = COPY[code]
    home = BASE + URLS[code]
    lang = c["lang"]
    monthly = c["months"]
    short = c["short"]
    alt_links = "\n".join(
        f'<link rel="alternate" hreflang="{entry["lang"]}" href="{BASE}{URLS[key]}">'
        for key, entry in COPY.items()
    )
    langs = " ".join(
        f'<a lang="{entry["lang"]}" hreflang="{entry["lang"]}" href="{URLS[key] or "./"}">{entry["name"]}</a>'
        if key != code else f'<span aria-current="page">{entry["name"]}</span>'
        for key, entry in COPY.items()
    )

    def num(value):
        return f"{value:,}".replace(",", ".") if code == "it" else f"{value:,}"

    def money(value):
        return f"{num(value)}\u00a0€" if code == "it" else f"€{num(value)}"

    def options(selected, floor=0):
        return "".join(
            f'<option value="{i}"{" selected" if i == selected else ""}{" disabled" if i < floor else ""}>{s}</option>'
            for i, s in enumerate(monthly)
        )

    def field(key, label, amount):
        return (f'<label for="r{key}">{label}<span><input id="r{key}" type="text" inputmode="decimal" '
                f'autocomplete="off" required value="{amount}" aria-describedby="hint">€</span></label>')

    columns = []
    for i, value in enumerate(prices):
        mark = ' class="active"' if 5 <= i <= 7 else ""
        columns.append(
            f'<li{mark}><b>{num(value)}</b><div aria-hidden="true"><i style="height:{100 * value / max(prices):.2f}%"></i></div>'
            f'<span>{short[i]}</span></li>'
        )
    fields = "".join(field(i, name, prices[i]) for i, name in enumerate(monthly))
    initial=sum(prices[5:8])
    maximum=max(sum(prices[i:i+3])for i in range(10))
    fit=[sum(prices[i:i+3]) for i in range(10)if covered(i,i+2)]
    fit_status=c['matches'].format(n=len(fit),total=10,price=money(min(fit)))+' '+c['chosenYes']
    table = []
    for i in range(10):
        s = sum(prices[i:i + 3])
        delta = s - initial
        period = f"{short[i]} – {short[i+2]}"
        mark = ' aria-current="true"' if i == 5 else ""
        offset = c["now"]if i==5 else ("−"if delta<0 else "+"if delta>0 else "") + money(abs(delta))
        fit_class='fits'if covered(i,i+2) else 'misses'
        fit_label=c['ok'if covered(i,i+2)else 'miss']
        table.append(
            f'<tr{mark} class="{fit_class}"><th scope="row">{period}<small>{nights(i,i+2)} {c["nights"]}</small>'
            f'<small class="eligibility">{fit_label}</small></th><td><i style="width:{100*s/maximum:.3f}%"></i>'
            f'<b>{money(s)}</b></td><td>{offset}</td></tr>'
        )
    calculation = " + ".join(money(value) for value in prices[5:8])
    schema = {
        "@context": "https://schema.org", "@type": "WebPage", "name": c["title"], "url": home,
        "description": c["desc"], "datePublished": "2026-12-18", "dateModified": "2027-01-01", "inLanguage": lang,
        "publisher": ORG, "author": ORG, "citation": PARK,
        "mainEntity": {
            "@type": "WebApplication", "name": c["title"], "url": home, "inLanguage": lang,
            "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
            "isAccessibleForFree": True, "creator": ORG,
            "isBasedOn": [ BASE + "monthly.csv", BASE + "periods.csv"]
        }
    }
    js_data = dump({k: c[k] for k in ("short", "locale", "own", "sample", "now", "ok", "miss", "nights", "chosenYes", "chosenNo", "rangeError", "none", "matches", "plain")})
    guide = "it" if code == "it" else "en"
    station = "https://www.rfi.it/" + ("it/stazioni" if guide == "it" else "en/stations") + "/formia-gaeta.html"
    ask_it = "" if code == "it" else '<blockquote lang="it">' + escape(COPY["it"]["arrivalAsk"]) + '</blockquote>'
    compare = "https://catcasa.io" + ("" if code == "zh" else "/" + code) + "/guides/rent-comparison"
    ask_quote = "" if code == "it" else '<blockquote lang="it">' + escape(COPY["it"]["prompt"]) + '</blockquote>'
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(c['title'])} | CatCasa</title>
<meta name="description" content="{escape(c['desc'])}">
<link rel="canonical" href="{home}">
{alt_links}
<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website"><meta property="og:site_name" content="CatCasa">
<meta property="og:title" content="{escape(c['title'])}">
<meta property="og:url" content="{home}">
<meta property="og:description" content="{escape(c['desc'])}">
<link rel="icon" href="../metro/catcasa.png">
<link rel="stylesheet" href="calendar.css">
<script type="application/ld+json">{dump(schema)}</script>
<script type="application/json" id="labels">{js_data}</script>
<script defer src="calendar.js"></script>
</head>
<body>
<header><a class="wordmark" href="../"><img src="../metro/catcasa.png" width="36" height="36" alt="">CatCasa <span>{c['brand']}</span></a>
<nav aria-label="{c['language']}">{langs}</nav></header>
<main>
<div class="hero">
<div><p class="tag">{c['kicker']} <span> / </span> {c['year']}</p><h1>{c['title']}</h1></div>
<div><p class="lead">{c['lead']}</p><p class="source"><a href="#method">{c['sourceBadge']}</a></p></div>
</div>
<noscript><p>{c['js']}</p></noscript>
<div class="board">
<div class="toolbar">
<fieldset disabled id="dates"><legend>{c['choose']}</legend>
<label>{c['first']}<select id="start">{options(5)}</select></label>
<label>{c['last']}<select id="end">{options(7,5)}</select></label>
</fieldset>
<p id="state">{c['sample']}</p>
</div>
<div class="summary" aria-live="polite" aria-atomic="true">
<p id="warning" hidden>{c['invalid']}</p>
<div id="totals">
<div class="major">{c['rent']}<strong id="total">{money(initial)}</strong></div>
<div>{c['mean']}<strong id="mean">{money(initial//3)}</strong></div>
<div>{c['flat']}<strong id="flat">{money(3*FLAT)}</strong></div>
<div>{c['diff']}<strong id="delta">+{money(initial-3*FLAT)}</strong></div>
</div></div>
<div id="chart">
<div class="legend"><span>{c['chartLabel']}</span><span>{c['active']}</span></div>
<ol id="bars" aria-label="{c['chartLabel']}">{''.join(columns)}</ol>
<p class="math"><span>{c['formula']}</span> <b id="calc">{calculation} = {money(initial)}</b></p>
</div>
<details id="editor">
<summary>{c['edit']}</summary>
<p id="hint">{c['editHint']}</p>
<fieldset disabled id="prices">{fields}{field('flat', c['benchmark'], FLAT)}</fieldset>
</details>
<div class="tools" hidden>
<button id="reset" type="button">{c['reset']}</button>
<button id="save" type="button">{c['download']} ↓ CSV</button>
<button id="print" type="button">{c['print']}</button>
</div>
<p class="limits">{c['length']} {c['note']}</p>
</div>
<section class="coverage" aria-labelledby="need-heading">
<h2 id="need-heading">{c['need']}</h2>
<fieldset id="need" disabled><legend>{c['need']}</legend>
<label for="arrive">{c['from']}<input id="arrive" type="date" autocomplete="off" value="{ARRIVAL}" min="2027-01-01" max="2027-12-31" required aria-describedby="range"></label>
<label for="leave">{c['until']}<input id="leave" type="date" autocomplete="off" value="{DEPARTURE}" min="2027-01-02" max="2028-01-01" required aria-describedby="range"></label>
<label for="strict" class="only" hidden><input type="checkbox" id="strict" autocomplete="off">{c['strict']}</label>
</fieldset>
<p id="range">{c['rangeHint']}</p><p id="result" role="status" aria-live="polite" aria-atomic="true">{fit_status}</p>
</section>
<div class="lower">
<section id="comparison"><h2>{c['comparison']}</h2><p>{c['compareHint']}</p>
<table><caption class="sr">{c['export']}</caption>
<thead><tr><th scope="col">{c['interval']}</th><th scope="col">{c['total']}</th><th scope="col">{c['relative']}</th></tr></thead>
<tbody id="periods">{''.join(table)}</tbody></table>
</section>
<article><h2>{c['caption']}</h2><p>{c['story']}</p><p>{c['count']}</p>
<h2>{c['ask']}</h2><blockquote>{c['prompt']}</blockquote>{ask_quote}<p>{c['terms']}</p></article>
</div>
<section id="arrival" aria-labelledby="arrival-title">
<h2 id="arrival-title">{escape(c['arrivalQ'])}</h2>
<p>{escape(c['arrival'])}</p>
<blockquote>{escape(c["arrivalAsk"])}</blockquote>{ask_it}
<p>{escape(c["directory"])}</p>
<div class="links"><a href="{station}" hreflang="{guide}" rel="noreferrer">{escape(c["stationLink"])}</a>
<a href="{PARK}" hreflang="it" rel="noreferrer">{escape(c["stayLink"])}</a></div>
</section>
<section id="method"><h2>{c['method']}</h2><p>{c['methodText']}</p>
<div class="links"><a href="../ostuni-affitto-annuale.html#{code}">{c['exampleLink']}</a><a href="monthly.csv" download>{c['monthsCSV']} ↓ CSV</a><a href="periods.csv" download>{c['periodsCSV']} ↓ CSV</a><a href="{CHECKER}">{c['verify']}</a></div>
</section>
</main>
<footer><a href="../">{c['other']}</a><a href="{compare}">{c['compareLink']}</a><a href="https://catcasa.io/{guide}/gaeta" hreflang="{guide}">{c['cityLink']}</a></footer>
</body>
</html>
"""
    (OUT / (URLS[code] or "index.html")).write_text(html, encoding="utf-8")
    return home


def publish():
    generate(OUT)
    prices = verify(OUT)
    assert set(URLS) == set(COPY)
    assert all(set(s) == set(COPY["it"]) for s in COPY.values())
    assert all(len(s["short"]) == len(s["months"]) == 12 for s in COPY.values())
    return [render(lang, prices) for lang in URLS]


if __name__ == "__main__":
    print(*publish(), sep="\n")
