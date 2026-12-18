"""Render a Tokyo rent and fees comparison in three languages from four public tables."""
from pathlib import Path
from html import escape as h
import json
from verify_tokyo import CEILINGS, FILES, WALKS, counts, rows, verify

PROJECT = Path(__file__).resolve().parent
DIST = PROJECT / "docs" / "tokyo"
ROOT = "https://jason-shen2.github.io/catcasa-rental-data/tokyo/"
GITHUB = "https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/docs/tokyo"
REFS = [
    "https://x-house.co.jp/column/sharehouse/xross-1717/",
    "https://lp.x-house.co.jp/furnished/",
    "https://x-house.co.jp/column/usefulinfo/xross-2500/",
    "https://www.studyinjapan.go.jp/en/life/cost-of-living/",
]
PAGES = json.loads((PROJECT / "tokyo_copy.json").read_text(encoding="utf-8"))
ORDER = ["private", "semi", "dorm", "apartment", "all"]


def url(q):
    return ROOT + (q["file"] if q["file"] != "index.html" else "")


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def number(v):
    return f"{int(v):,}"


def yen(v):
    return "¥" + number(v)


def pack():
    budget = {}
    for row in rows(DIST, "monthly-budgets"):
        if row["option"] in ORDER:
            budget.setdefault(row["ceiling_jpy"] + "-" + row["max_walk_min"], {})[row["option"]] = counts(row)
    areas = {}
    for row in rows(DIST, "area-budgets"):
        areas.setdefault(row["ceiling_jpy"], {})[row["area"]] = [
            int(row[key]) for key in ["ads", "listed_from", "listed_through", "listed_from_walk10"]
        ]
    medians = {}
    locations = {}
    for row in rows(DIST, "monthly-medians"):
        if row["area"] == "tokyo":
            medians[row["option"]] = row
        else:
            locations[row["area"]] = (row["municipality_ja"], row["municipality_en"], int(row["median_listed_from_jpy"]))
    return dict(budget=budget, areas=areas, locations=locations, medians=medians)


def select(id_, title, options, initial):
    group = "".join(f'<option value="{h(v)}"{" selected" if v == initial else ""}>{h(k)}</option>' for v, k in options)
    return f'<label for="{id_}">{h(title)}<select id="{id_}" disabled>{group}</select></label>'


def headers(q, keys):
    return '<thead><tr>' + "".join('<th scope="col">' + h(q[k]) + '</th>' for k in keys) + '</tr></thead>'


def place_name(q, values):
    ja, en = values[:2]
    if q["lang"] == "ja":
        return h(ja)
    if q["lang"] == "zh-Hans":
        return h(ja.translate(str.maketrans("練馬東広渋沢戸橋並調黒豊飾島鷹", "练马东广涩泽户桥并调黑丰饰岛鹰"))) + f'<small lang="en">{h(en)}</small>'
    return h(en) + f'<small lang="ja">{h(ja)}</small>'


def render(q, data):
    lang = q["lang"]
    base = url(q)
    stay_label = {"ja": "初期費用と解約事務手数料を含めて、1〜12か月の予算を計算する",
                  "zh-Hans": "把入住费和退租手续费算进去，比较一到十二个月的总预算",
                  "en": "Include standard move-in and move-out fees for a stay of 1–12 months"}[lang]
    stay_file = "" if lang == "en" else q["file"]
    t = lambda k: h(q[k])
    edition = {"ja": "ja/", "en": "en/", "zh-Hans": ""}[lang]
    alternate = "".join(f'<link rel="alternate" hreflang="{p["lang"]}" href="{url(p)}">' for p in PAGES)
    nav = ""
    for p in PAGES:
        here = ' aria-current="page"' if p == q else ""
        local = "./" if p["file"] == "index.html" else p["file"]
        nav += f'<a href="{local}" lang="{p["lang"]}" hreflang="{p["lang"]}"{here}>{h(p["native"])}</a>'
    org = {"@type": "Organization", "name": "CatCasa", "url": "https://catcasa.io/"}
    ld = {
        "@context": "https://schema.org", "@type": "Article", "headline": q["title"],
        "inLanguage": lang, "author": org, "publisher": org, "datePublished": "2026-12-18",
        "url": base, "mainEntityOfPage": base, "description": q["description"],
        "spatialCoverage": {"@type": "Place", "name": "Tokyo, Japan"},
        "isBasedOn": [ROOT + f + ".csv" for f in FILES], "citation": REFS[0],
    }
    fees = [(v, q["uncapped"] if v == "all" else yen(v)) for v in CEILINGS]
    choices = [(k, q["names"][k]) for k in ORDER]
    walks = [("any", q["walkAny"])] + [(w, q["walkMinute"].replace("{m}", w)) for w in WALKS[:-1]]
    filters = select("kind", q["kind"], choices, "private")
    filters += select("cap", q["cap"], fees, "65000")
    filters += select("walk", q["walk"], walks, "any")
    area_pickers = select("max", q["areaCap"], fees, "80000")
    area_pickers += select("sort", q["order"], q["sorts"].items(), "near")
    initial = data["budget"]["65000-any"]
    sample = initial["private"]
    bars = ""
    for i, key in [(1, "rent"), (3, "from"), (4, "through")]:
        parts = q["within"].format(n=number(sample[i]), total=number(sample[0]))
        ratio = 100 * sample[i] / sample[0]
        bars += f'<div data-col="{i}"><p><span>{t(key)}</span><strong>{h(parts)}</strong></p>'
        bars += f'<div class="track" aria-hidden="true"><div style="width:{ratio:.3f}%"></div></div></div>'
    room_rows = ""
    summary_rows = ""
    for k in ORDER:
        name = q["union"] if k == "all" else q["names"][k]
        cells = "".join(f"<td>{number(initial[k][i])}</td>" for i in (0, 1, 3, 4))
        active = ' class="current"' if k == "private" else ""
        room_rows += f'<tr data-kind="{k}"{active}><th scope="row">{h(name)}</th>{cells}</tr>'
        if k == "all":
            continue
        r = data["medians"][k]
        summary_rows += (f'<tr><th scope="row">{h(name)}</th><td>{number(r["ads"])}</td>'
                         f'<td>{yen(r["median_rent_from_jpy"])}</td><td>{yen(r["median_listed_from_jpy"])}</td>'
                         f'<td>{r["rent_ranges"]}</td></tr>')
    values = data["areas"]["80000"]
    area_rows = ""
    for code in sorted(values, key=lambda k: (-values[k][3], k)):
        n, hits, high, near = values[code]
        where = data["locations"][code]
        area_rows += (f'<tr data-code="{code}"><th scope="row">{place_name(q, where)}</th>'
                      f'<td>{n}</td><td>{yen(where[2])}</td><td>{hits}</td><td>{high}</td>'
                      f'<td><strong>{near}</strong><span aria-hidden="true" class="meter" style="--pct:{100*near/n:.3f}%"></span></td></tr>')
    downloads = "".join(f'<li><a download href="{name}.csv">{h(label)} <small>CSV</small></a></li>'
                        for name, label in zip(FILES, q["fileLabels"]))
    refs = "".join(f'<li><a href="{ref}">{h(label)} ↗</a></li>' for ref, label in zip(REFS, q["refs"]))
    texts = {k: q[k] for k in ("names", "cut", "crossOne", "stable", "within", "copied", "copy", "lang")}
    payload = {k: data[k] for k in ("budget", "areas", "locations")}
    page = f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t('tab')}</title><meta name="description" content="{t('description')}">
<link rel="canonical" href="{base}">{alternate}<link rel="alternate" hreflang="x-default" href="{ROOT}">
<meta property="og:type" content="article"><meta property="og:site_name" content="CatCasa Rental Data">
<meta property="og:title" content="{t('tab')}"><meta property="og:description" content="{t('description')}"><meta property="og:url" content="{base}">
<link rel="icon" href="../metro/catcasa.png"><link rel="stylesheet" href="tokyo.css">
<script type="application/ld+json">{js(ld)}</script>
</head><body>
<header><div class="frame row">
<a href="../" class="brand"><img src="../metro/catcasa.png" width="35" height="35" alt="">CatCasa <span>{t('brand')}</span></a>
<nav id="locale" aria-label="{t('change')}">{nav}</nav></div></header>
<main class="frame"><article>
<div class="intro">
<p class="dateline">{t('topic')} &nbsp; / &nbsp; <time datetime="2026-12-18">{t('date')}</time></p>
<h1>{t('title')}</h1>
<p class="lede">{t('intro')}</p><p class="by">{t('by')}</p></div>
<section id="budget" aria-labelledby="first">
<div class="panel">
<div class="inputs"><h2 id="first">{t('header')}</h2>{filters}</div>
<div class="plot"><div class="row"><h3 id="selection">{h(q['names']['private'])}</h3><span id="chip">{yen(65000)}</span></div>
<div aria-live="polite" aria-atomic="true"><div id="bars">{bars}</div>
<p class="hint" id="cut">{h(q['cut'].format(cross=7))}</p></div>
<p class="hint" id="all" hidden>{t('allHint')}</p></div></div>
<div class="under"><p>{t('explain')}</p><div class="tools"><button type="button" id="copy" data-copy hidden>{t('copy')}</button><button id="print" type="button" hidden>{t('print')}</button></div></div>
<label id="fallback" hidden>{t('fallback')}<input id="clipboard" readonly></label></section>
<section class="split">
<div><h2>{t('costs')}</h2><p>{t('costText')}</p><p>{t('overlapNote')}</p><p>{t('travelNote')}</p></div>
<div class="sheet" tabindex="0" role="region" aria-label="{t('at')}">
<table id="results"><caption>{t('at')}</caption>{headers(q,['column','colN','base','start','high'])}<tbody>{room_rows}</tbody></table></div></section>
<section class="split">
<div><h2>{t('mid')}</h2><p>{t('midIntro')}</p><p>{t('small')}</p></div>
<div class="sheet" tabindex="0" role="region" aria-label="{t('midCaption')}">
<table id="medians"><caption>{t('midCaption')}</caption>{headers(q,['column','colN','rents','monthly','spans'])}<tbody>{summary_rows}</tbody></table></div></section>
<section><div class="read"><h2>{t('dual')}</h2><p>{t('dualText')}</p><p>{t('dualMore')}</p><p><a href="../tokyo-stay/{stay_file}">{h(stay_label)} ↗</a></p><p><a href="../tokyo-room-budget.html" hreflang="ja">{t('old')} ↗</a></p></div></section>
<section id="places">
<h2>{t('places')}</h2>
<p class="areaIntro">{t('areaIntro')}</p>
<div class="picker">{area_pickers}<p class="hint">{t('areaHint')}</p></div>
<p class="scroll hint">{t('areaDir')}</p>
<div class="sheet" role="region" tabindex="0" aria-label="{t('areaCaption')}">
<table id="placesTable"><caption>{t('areaCaption')} · <span id="areaCeiling">{yen(80000)}</span></caption>
{headers(q,['area','colN','areaPrice','areaLabel','areaWide','near'])}<tbody>{area_rows}</tbody></table>
</div><div class="tools area-tools"><button type="button" data-copy hidden>{t('copy')}</button></div></section>
<section class="split question">
<div><h2>{t('utilities')}</h2><p>{t('utilitiesBody')}</p></div>
<div><blockquote lang="ja">{t('question')}</blockquote><p>{t('gloss')}</p><a href="https://sites.google.com/view/catcasa-rental-phrasebook/nihongo">{t('phrase')} ↗</a></div></section>
<section class="split method">
<div><h2>{t('method')}</h2><p>{t('method1')}</p><p>{t('method2')}</p><p>{t('method3')}</p></div>
<div><h2>{t('files')}</h2><ul>{downloads}</ul><h3>{t('references')}</h3><ul>{refs}</ul></div>
</section><p class="last">{t('address')}</p></article></main>
<footer><div class="frame"><a href="https://catcasa.io/{edition}guides/tokyo-rental-budget">{t('guide')} ↗</a><a href="{GITHUB}">{t('source')} ↗</a><a href="https://catcasa.io/">CatCasa ↗</a></div></footer>
<script id="labels" type="application/json">{js(texts)}</script><script id="data" type="application/json">{js(payload)}</script>
<script src="tokyo.js"></script></body></html>
"""
    (DIST / q["file"]).write_text(page, encoding="utf-8")


def publish():
    verify(DIST)
    data = pack()
    for q in PAGES:
        render(q, data)
    return [url(p) for p in PAGES]


if __name__ == "__main__":
    publish()
