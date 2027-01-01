"""Build the static documentation from the checked aggregate tables. Python 3.9+."""
import json
import campus_map
import campus_revision
from reading_links import reading_link
import table_metadata
import rent_limit
import paris_access
import ostuni
import quote_cases
import classrooms
import valencia
import v1
import cash
import catalogue
import decisions
import notti
import family
import bus
import paris_budget
import previews
from studio import studio_compare
from rent_fit import build as fit
from tokyo_lines import build as tokyo_lines
from semester_gaps import build as semester_gaps
from term_budget import build as term_budget
from italy_stays import build as italy_stays
from erasmus import build as erasmus
import milan_limits
import vimodrone
import sciesa
import cross
from itertools import combinations
from html import escape as esc
from pathlib import Path
from verify import verify, read

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
REPO = "https://github.com/Jason-Shen2/catcasa-rental-data"
ORG = {"@type": "Organization", "name": "CatCasa", "url": "https://catcasa.io/"}
DATE = "2026-12-17"
TITLE = "Monthly asking rents in 36 markets and Milan campus and metro searches"
DESC = ("CatCasa counted long-term rental ads by city, housing type and monthly budget. "
        "Nine CSV files include asking rent ranges, budget counts and overlapping searches in Milan.")
FILES = {
    "asking-rents": ("Monthly asking rents", "109 rows of price ranges and sample sizes. Medians appear from five ads."),
    "budget-counts": ("Counts at each budget", "769 rows for 83 groups with five or more observations. The ceiling is inclusive."),
    "milan-line-pairs": ("Two-line searches by budget", "100 combinations of metro pairs and rent ceilings. Includes shared and distinct counts."),
    "campus-pairs": ("Two-campus overlap", "78 full comparisons and 450 budget pairs across 13 campus searches."),
    "campus-distances": ("Do the circles meet?", "78 distances, geographic overlap and shared room ads at two monthly rent limits."),
    "campus-coverage": ("All campuses against the city", "11 comparisons of matches, distinct IDs and room ads outside every campus search."),
    "line-sets": ("Exact Milan line sets", "Each room ad contributes to a single set of lines, regardless of its price."),
    "common-ads": ("Milan overlap matrix", "The diagonal is the number of room ads on each line. Other cells show overlaps."),
    "campus-and-line": ("Milan campuses and lines", "13 campus filters crossed with five metro filters. Columns can overlap."),
}
WORDS = {  # language label, navigation, data and source labels, date
    "en": ["English", "Studies", "Explore", "Methods", "Data", "Local reference", "17 Dec 2026"],
    "it": ["Italiano", "Ricerche", "Esplora", "Metodo", "Dati", "Riferimento locale", "17 dic 2026"],
    "pt": ["Português", "Estudos", "Explorar", "Método", "Dados", "Referência local", "17 dez 2026"],
    "es": ["Español", "Estudios", "Explorar", "Método", "Datos", "Referencia local", "17 dic 2026"],
    "zh-Hans": ["中文", "研究文章", "查询数据", "统计方法", "数据表", "当地资料", "2026 年 12 月 17 日"],
    "ja": ["日本語", "調査記事", "データ検索", "集計方法", "データ", "関連資料", "2026年12月17日"],
    "de": ["Deutsch", "Analysen", "Suche", "Methode", "Daten", "Weitere Hinweise", "17. Dez. 2026"],
    "fr": ["Français", "Études", "Explorer", "Méthode", "Données", "Source locale", "17 déc. 2026"],
}
MARK = """<svg aria-hidden="true" viewBox="0 0 40 40" fill="none">
<path d="M4 16 20 4l16 12v19H4z" fill="#005e58"/>
<path d="M11 28v-6m9 6V14m9 14v-9" stroke="#faf9f4" stroke-width="4"/>
</svg>"""
PAGES = []
RENTS, CAPS = verify()
PAIRS = {(r["line_a"], r["line_b"], int(r["ceiling_eur"])): r for r in read("milan-line-pairs")}
NOTES = json.loads((ROOT / "notes.json").read_text(encoding="utf-8")) + [ostuni.NOTE] + classrooms.NOTES + [valencia.NOTE, v1.NOTE, cash.NOTE, family.NOTE, cross.NOTE, bus.NOTE, paris_budget.NOTE, milan_limits.NOTE, vimodrone.NOTE, sciesa.NOTE]

for note in NOTES:
    if note["slug"] + ".html" in campus_revision.TARGETS:
        note["revised"] = max(campus_revision.EDITED, note.get("revised", ""))


def as_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def page(filename, title, description, body, language="en", schema=None):
    target = "" if filename == "index.html" else filename
    url = BASE + target
    assert url not in PAGES
    PAGES.append(url)
    if schema is None:
        schema = {"@type": "WebPage", "name": title}
    schema = {"@context": "https://schema.org", "url": url, "inLanguage": language,
              "description": description, "publisher": ORG, "datePublished": DATE, **schema}
    if filename in campus_revision.TARGETS or filename == "index.html":
        schema["dateModified"] = max(schema.get("dateModified", ""), campus_revision.EDITED)
    if filename in ('index.html','methods.html'):
        from library.model import PUBLISHER
        schema["publisher"] = PUBLISHER
        if filename=="index.html":
            schema["creator"] = PUBLISHER
            schema["dateModified"] = quote_cases.DAY
        else:
            schema["dateModified"] = quote_cases.DAY
    _, studies, explore, methods, data, _, date = WORDS[language]
    def link(path, label):
        current = ' aria-current="page"' if path == target else ""
        return f'<a href="{path}"{current}>{label}</a>'
    og_type = "article" if schema["@type"] == "Article" else "website"
    atlas_css = '\n<link rel="stylesheet" href="campus.css">' if filename == "milan-campus-map.html" else ""
    if filename == "index.html":
        atlas_css = '\n<link rel="stylesheet" href="reading.css"><script defer src="reading.js"></script>'
    if filename == "paris-petit-echantillon.html":
        atlas_css = '\n<link rel="stylesheet" href="paris/access.css">'
    if filename == "workbook.html":
        atlas_css = '\n<link rel="stylesheet" href="rent-limit.css">'
    footer_day = DATE
    if filename == ostuni.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="ostuni/annuale.css">'
        footer_day, date = ostuni.DAY, ostuni.IT["date"]
    if filename == cross.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="milan-cross/read.css">'
        footer_day, date = cross.STAMP, cross.NOTE["date"]
    if filename == sciesa.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="sciesa/median.css">'
        footer_day, date = sciesa.STAMP, sciesa.NOTE["date"]
    if filename == vimodrone.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="vimodrone/layout.css">'
        footer_day, date = vimodrone.STAMP, vimodrone.NOTE["date"]
    if filename == milan_limits.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="milan-limits/layout.css">'
        footer_day, date = milan_limits.STAMP, milan_limits.NOTE["date"]
    if filename == paris_budget.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="paris-budget/layout.css">'
        footer_day, date = paris_budget.STAMP, paris_budget.NOTE["date"]
    if filename == bus.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="ostuni-linea-1/layout.css">'
        footer_day, date = bus.STAMP, bus.NOTE["date"]
    if filename == family.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="ostuni-famiglie/famiglia.css">'
        footer_day, date = family.STAMP, family.NOTE["date"]
    if filename == cash.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="milan-cash/cash.css">'
        footer_day, date = cash.STAMP, cash.NOTE["date"]
    if filename == v1.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="montesilvano/compare.css">'
        footer_day, date = v1.STAMP, v1.NOTE["date"]
    if filename == valencia.SLUG + ".html":
        atlas_css = '\n<link rel="stylesheet" href="valencia-dates/dates.css">'
        footer_day, date = valencia.STAMP, valencia.NOTE["date"]
    if filename in classrooms.FILES:
        atlas_css = '\n<link rel="stylesheet" href="milan-classrooms/walk.css">'
        footer_day = classrooms.WHEN
        date = next(v["date"] for v in classrooms.NOTES if v["slug"] + ".html" == filename)
    if filename in (ostuni.SLUG+'.html',valencia.SLUG+'.html'):
        atlas_css='\n<link rel="stylesheet" href="quote-workbook.css">'+atlas_css
    content = f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · CatCasa Rental Data</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/atom+xml" href="{BASE}studies.xml" title="CatCasa Rental Data · Atom">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="CatCasa Rental Data">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<link rel="stylesheet" href="data.css">{atlas_css}
<script type="application/ld+json">{as_json(schema)}</script>
</head>
<body>
<nav>
<a href="./" class="brand" lang="en">{MARK}CatCasa Rental Data</a>
{link("./#studies", studies)}{link("explore.html", explore)}{link("methods.html", methods)}{link("./#files", data)}
</nav>
<main>{body}</main>
<footer><span>CatCasa · <time datetime="{footer_day}">{date}</time></span>
<a href="./#studies">{studies}</a><a href="methods.html">{methods}</a><a href="studies.xml">Atom</a><a href="{REPO}">GitHub ↗</a></footer>
</body></html>
"""
    (DOCS / filename).write_text(campus_revision.annotate(filename, content), encoding="utf-8")


def money(amount, lang="en", currency="EUR"):
    if currency == "JPY":
        return f"{int(amount):,}円" if lang == "ja" else f"¥{int(amount):,}"
    if lang in ("en", "zh-Hans"):
        return f"€{int(amount):,}"
    separator = "." if lang in ("it", "de") else "\u202f"
    return f"{int(amount):,}".replace(",", separator) + "\u00a0€"


def article_table(note):
    lang = note["lang"]
    kind = note.get("kind", "ceiling")
    heads = [note["head"]]
    rows = []
    if kind == "schoolCoverage":
        src = "campus-coverage"
        heads.extend(["Milan", "Filter hits", "Distinct in areas", "Outside"])
        numbers = {r["ceiling_eur"]: r for r in read(src)}
        for c in note["caps"]:
            r = numbers[str(c)]
            rows.append([money(c) if c != "all" else "All rents"]
                        + [r[k] for k in ("city_room_ads", "filter_hits", "in_any", "outside_all")])
    elif kind in ("schoolPair", "three"):
        src = "campus-pairs"
        heads.extend(note["columns"])
        pairs = {(r["campus_a"], r["campus_b"], r["ceiling_eur"]): r for r in read(src)}
        if kind == "three":
            groups = [(a, b, "all", label) for a, b, label in note["groups"]]
        else:
            a, b = note["groups"]
            groups = [(a, b, str(c), money(c, lang)) for c in note["caps"]]
        for a, b, c, title in groups:
            r = pairs[a, b, c]
            rows.append([title] + [r[k] for k in ("hits_a", "hits_b", "both", "distinct_ids")])
    elif kind == "coverage":
        heads.extend(["Highest coverage", "Ads", "Missed"])
        src = "line-sets"
        exact = [(set(r["exact_line_set"].split("+")), int(r["distinct_room_ads"])) for r in read(src)]
        possible = sorted(set().union(*(s for s, _ in exact)))
        n = sum(count for _, count in exact)
        for size in range(1, len(possible) + 1):
            scores = {choice: sum(count for group, count in exact if group.intersection(choice))
                      for choice in combinations(possible, size)}
            best = max(scores.values())
            for choice, hits in scores.items():
                if hits == best:
                    rows.append([str(size), " + ".join(choice), str(hits), str(n - hits)])
        assert [int(r[2]) for r in rows] == [29, 44, 49, 49, 54, 56]
    elif kind == "campus":
        src = "campus-and-line"
        campus = {r["campus_filter"]: r for r in read(src)}
        lines = ["M1", "M2", "M3", "M4", "M5"]
        heads.extend(["Tutti"] + lines)
        for code, label in note["groups"]:
            r = campus[code]
            rows.append([label, r["distinct_room_ads"]] + [r[line] for line in lines])
    elif kind == "weighted":
        src = "budget-counts"
        heads.extend(["符合预算", "样本数", "占比"])
        qualified = {k[1] for k in CAPS if k[0] == "city" and k[2] == "room"
                     and int(RENTS[k]["ads"]) >= 10 and RENTS[k]["currency"] == "EUR"}
        assert qualified == {name for name, label in note["groups"]}
        for name, label in note["groups"]:
            k = ("city", name, "room")
            hits, n = CAPS[k][650], int(RENTS[k]["ads"])
            rows.append([label, str(hits), str(n), f"{hits/n:.1%}"])
        assert sum(int(r[1]) for r in rows) == 82 and sum(int(r[2]) for r in rows) == 173
        assert round(100 * sum(int(r[1])/int(r[2]) for r in rows)/len(rows), 1) == 49.8
    elif kind == "pair":
        a, b = note["groups"]
        heads.extend([a, b, "Both", "Distinct"])
        for amount in note["caps"]:
            r = PAIRS[a, b, amount]
            rows.append([money(amount)] + [r[k] for k in ("hits_a", "hits_b", "both", "distinct_ids")])
        src = "milan-line-pairs"
    else:
        groups = []
        for g in note["groups"]:
            k = g[0], g[1], g[3] if len(g) > 3 else note["unit"]
            groups.append((k, g[2] if len(g) > 2 else g[1]))
        if kind == "range":
            heads += ["Annonces", "Minimum", "Maximum"]
            for k, name in groups:
                r = RENTS[k]
                rows.append([name, r["ads"], money(r["minimum"], lang), money(r["maximum"], lang)])
            src = "asking-rents"
        else:
            src = "budget-counts"
            heads += [name for k, name in groups]
            for amount in note["caps"]:
                row = [money(amount, lang, note.get("currency", "EUR"))]
                for k, name in groups:
                    row.append((CAPS[k][amount], int(RENTS[k]["ads"])))
                rows.append(row)
    def cell(value):
        if isinstance(value, tuple):
            hits, n = value
            return f'<td class="split">{hits} / {n}<i aria-hidden="true" style="width:{100 * hits / n:.2f}%"></i></td>'
        return f"<td>{esc(value)}</td>"
    header = "".join(f'<th scope="col">{esc(h)}</th>' for h in heads)
    body = "".join(f'<tr><th scope="row">{esc(row[0])}</th>' + "".join(cell(x) for x in row[1:]) + "</tr>" for row in rows)
    title = esc(note["caption"])
    markup = f"""<figure class="data">
<div class="scroll" role="region" aria-label="{title}" tabindex="0">
<table><caption>{title}</caption><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>
</div><figcaption>{esc(note['limit'])}</figcaption></figure>"""
    if kind == "coverage":
        all_rows = []
        for size in range(1, len(possible) + 1):
            for choice in combinations(possible, size):
                hits = sum(count for group, count in exact if group.intersection(choice))
                label = " + ".join(choice)
                all_rows.append(f'<tr><th scope="row">{label}</th><td>{hits}</td><td>{n-hits}</td></tr>')
        assert len(all_rows) == 31
        markup += f"""<details class="unions"><summary>Show all 31 combinations</summary>
<div class="scroll" role="region" aria-label="All metro line combinations" tabindex="0">
<table><caption>Distinct room ads reached, out of 56</caption>
<thead><tr><th scope="col">Filters</th><th scope="col">Reached</th><th scope="col">Missed</th></tr></thead>
<tbody>{''.join(all_rows)}</tbody></table></div></details>
<p><a href="milan-metro-overlap.html#compare-lines">Check two lines at a specific rent ceiling →</a></p>"""
    return src, markup


def article(note):
    if note["slug"] == cross.SLUG:
        return cross.publish(page, as_json, ORG)
    if note["slug"] == sciesa.SLUG:
        return sciesa.publish(page, as_json, ORG)
    if note["slug"] == vimodrone.SLUG:
        return vimodrone.publish(page, as_json, ORG)
    if note["slug"] == milan_limits.SLUG:
        return milan_limits.publish(page, as_json, ORG)
    if note["slug"] == paris_budget.SLUG:
        return paris_budget.publish(page, as_json, ORG)
    if note["slug"] == bus.SLUG:
        return bus.publish(page, as_json, ORG)
    if note["slug"] == family.SLUG:
        return family.publish(page, as_json, ORG)
    if note["slug"] == cash.SLUG:
        return cash.publish(page, as_json, ORG)
    if note["slug"] == v1.SLUG:
        return v1.publish(page, as_json, ORG)
    if note["slug"] == valencia.SLUG:
        return valencia.publish(page, as_json, ORG)
    if note["slug"] + ".html" in classrooms.FILES:
        return classrooms.render(note, page, as_json, ORG)
    if note["slug"] == ostuni.SLUG:
        return ostuni.render(page, as_json, ORG)
    language = note["lang"]
    _, studies, _, methods, data, local, date = WORDS[language]
    if note.get("kind") == "weighted":
        local = "计算方法"
    filename = note["slug"] + ".html"
    fields = " · ".join(esc(note[k]) for k in ("place", "topic"))
    src, table = article_table(note)
    text = []
    for heading, *paragraphs in note["sections"]:
        text.append(f"<h2>{esc(heading)}</h2>")
        text.extend(f"<p>{esc(paragraph)}</p>" for paragraph in paragraphs)
    if "mapLink" in note:
        a, b, cap, label = note["mapLink"]
        link = f"milan-campus-map.html#first={a}&amp;second={b}&amp;cap={cap}"
        text.append(f'<p><a href="{link}" hreflang="en">{esc(label)}</a></p>')
    if note["slug"] in ("polimi-bovisa-leonardo", "bovisa-villa-simonetta"):
        text.append('<p><a href="polimi-walk/it.html">Quante stanze distano al massimo 20 minuti a piedi da via Durando 10 o da via La Masa 34?</a> Il confronto include anche via Lambruschini 4 e piazza Leonardo da Vinci 32.</p>')
    if note["slug"] == "porto-lisboa":
        text.append('<p><a href="lisboa/" hreflang="pt">Que quartos permitem chegar à NOVA e à Católica sem mudar de linha?</a> Em 18 de dezembro, cinco anúncios de até 650 € passavam nos dois testes. Ocupavam apenas dois pontos no mapa. Compare os dez locais de estudo e veja como a estação de saída altera os resultados.</p>')
    if note["slug"] == "tokyo-room-budget":
        text.append('<p><a href="tokyo-stay/ja.html">5か月の予算が40万円なら、月額の上限はいくら？</a> 家具家電付きアパートは通常の初期費用と解約事務手数料を引くと月5万9千円まで。12月18日の集計では983件のうち6件が収まりました。</p>')
        text.append('<p><a href="tokyo/ja.html">共益費とサポート料を含めると、月6万5千円以内の個室は何件？</a> 12月18日の別集計では、相部屋として掲載されていても個室を選べる15件を含め、88件の料金表を比較しました。</p>')
    transit = note["slug"] == "paris-petit-echantillon"
    jump = ('<p class="pa-jump"><a href="#metro">Marche et loyer sur 21 lignes à Paris</a> · '
            '<a href="#metro-en" lang="en">English</a> · <a href="#metro-zh" lang="zh">中文</a></p>') if transit else ""
    source, href = note["source"]
    body = f"""<article class="reading">
<header><p class="kicker"><strong>{fields}</strong><span>CatCasa</span><time datetime="{DATE}">{date}</time></p>
<h1>{esc(note["title"])}</h1>
<p class="lede">{esc(note["intro"])}</p>{jump}</header>
{table}
<div class="copy">{''.join(text)}
{line_tool() if note.get("kind") == "pair" else ""}
{reading_link(note["slug"]) if not transit else ""}<aside class="smallprint">
<p>{local} · <a href="{esc(href)}">{esc(source)}</a></p>
<p>{data} · <a href="data/{src}.csv" download>{src}.csv</a> · <a href="methods.html">{methods} (EN)</a></p>
<p><a href="./#studies">← {studies}</a></p>
</aside></div></article>"""
    if transit:
        body += paris_access.section(as_json, REPO)
    page(filename, note["title"], note["intro"], body, language, {
        **({"hasPart": paris_access.data_object(BASE, BASE + filename, ORG)} if transit else {}),
        "@type": "Article", "headline": note["title"], "author": ORG,
        "mainEntityOfPage": BASE + filename, "isBasedOn": BASE + "data/" + src + ".csv",
        "citation": href, "articleSection": note["topic"],
        **({"dateModified": note["revised"]} if "revised" in note else {})
    })


def line_tool():
    lines = sorted({a for a, b, amount in PAIRS} | {b for a, b, amount in PAIRS})
    amounts = sorted({amount for a, b, amount in PAIRS})
    records = [[a, b, amount, int(r["hits_a"]), int(r["hits_b"]), int(r["both"])]
               for (a, b, amount), r in PAIRS.items()]
    selected = "M1"
    ceiling = 650
    choices = "".join(f'<option>{line}</option>' for line in lines)
    options = "".join(f'<option value="{c}"{" selected" if c == ceiling else ""}>€{c}</option>' for c in amounts)
    initial = []
    for a, b, cap, x, y, shared in records:
        if a == selected and cap == ceiling:
            initial.append(f'<tr><th scope="row">{b}</th><td>{y}</td><td>{shared}</td>'
                           f'<td><strong>{y-shared}</strong></td><td>{x+y-shared}</td></tr>')
    return f"""<section class="data" id="compare-lines">
<h2>Which other line adds the most ads?</h2>
<p>For three to five searches, <a href="metro/#groups">compare all 31 groups of lines</a> and optionally keep a line you already checked.</p>
<p>Choose the first line and a monthly budget. Each row compares one alternative with the first search. The extra IDs can overlap across rows.</p>
<div class="tools metro" hidden id="line-filters">
<label>First search<select id="first-line">{choices}</select></label>
<label>Monthly ceiling<select id="line-cap">{options}</select></label>
</div>
<p class="line-reading" id="line-info" role="status">M1 has 15 ads at €650 or less. M3 adds 7 more, bringing the pair to 22 distinct IDs.</p>
<div class="scroll" role="region" aria-label="Milan metro search comparisons" tabindex="0">
<table id="compare" aria-describedby="line-info">
<thead><tr><th scope="col">Add</th><th scope="col">Ads</th><th scope="col">Shared</th><th scope="col">Extra</th><th scope="col">Distinct</th></tr></thead>
<tbody>{''.join(initial)}</tbody></table></div>
<script type="application/json" id="line-counts">{as_json(records)}</script>
<script defer src="compare.js"></script></section>"""


def home():
    bars = []
    for key, series in CAPS.items():
        r = RENTS[key]
        if r["scope"] == "city" and r["unit"] == "room" and r["currency"] == "EUR" and int(r["ads"]) >= 10:
            n, hits = int(r["ads"]), series[650]
            bars.append((hits / n, r["area"], hits, n))
    chart = "".join(
        f'<div class="bar"><span>{esc(name)}</span><span class="groove" aria-hidden="true">'
        f'<i style="width:{100 * share:.2f}%"></i></span><span>{hits} / {n}</span></div>'
        for share, name, hits, n in sorted(bars, reverse=True)
    )
    directory = catalogue.catalogue(NOTES)
    files = "".join(f'<div><dt><a href="data/{k}.csv" download>{title} ↓ CSV</a></dt><dd>{desc}</dd></div>'
                    for k, (title, desc) in FILES.items())
    body = f"""<section class="feature">
<div><p class="kicker"><strong>Housing data</strong><time datetime="{DATE}">17 Dec 2026 · UTC</time></p>
<h1>How far does a rent budget go?</h1>
<p class="lede">In Milan, 27 of 56 room ads asked €650 a month or less. In Rome, 16 of 41 did. Explore monthly asking rents from 870 ads in 36 markets in CatCasa’s public catalogue.</p>
<div class="rd-jump"><a class="primary" href="explore.html">Compare budgets <span aria-hidden="true">→</span></a>
<a href="#studies">Browse by city ↓</a></div>
<p class="rd-note">Planning a semester? <a href="workbook.html#rent-limit">Find a monthly rent limit</a> or <a href="workbook.html">download the student workbook</a>.</p></div>
<figure class="bars">
<h2>Rooms at €650 or less per month</h2>
<p class="sub">Matching ads / room ads in each sample</p>
{chart}
<figcaption>All euro city samples with at least 10 room ads. Bar length shows the share within each sample. These are advertised rents and may exclude bills.</figcaption>
</figure></section>
<section class="block" id="erasmus-rent">
<p class="kicker"><strong>Study abroad</strong><time datetime="2026-12-28">28 Dec 2026</time></p>
<h2><a href="erasmus-rent/">Can an Erasmus+ grant cover five rent payments?</a></h2>
<p>At Utrecht University’s standard 2026/27 maximum of 112 funded days, the basic grant for Italy works out to €1,456. Five months at Milan’s private-room median come to €3,675. Compare eight sending universities with asking rents in seven EU countries or enter the figures on your own agreement.</p>
<p><a href="erasmus-rent/#compare">Check a lease →</a> · <a href="erasmus-rent/examples.csv" download>Eight examples · CSV</a> · <a href="erasmus-rent/#universities">University sources</a></p>
<p><a href="erasmus-rent/" hreflang="en" lang="en">English</a> · <a href="erasmus-rent/fr/" hreflang="fr" lang="fr">Français</a> · <a href="erasmus-rent/nl/" hreflang="nl" lang="nl">Nederlands</a> · <a href="erasmus-rent/de/" hreflang="de" lang="de">Deutsch</a> · <a href="erasmus-rent/it/" hreflang="it" lang="it">Italiano</a> · <a href="erasmus-rent/es/" hreflang="es" lang="es">Español</a> · <a href="erasmus-rent/pt/" hreflang="pt-PT" lang="pt-PT">Português</a> · <a href="erasmus-rent/zh/" hreflang="zh-Hans" lang="zh-Hans">简体中文</a></p>
</section>
<section class="block" id="italy-stays">
<p class="kicker"><strong>Italy · 7,896 municipalities</strong><time datetime="2026-12-28">28 Dec 2026 · UTC</time></p>
<h2><a href="italy-stays/en/">How much of Italy’s accommodation is in holiday rentals?</a></h2>
<p>In 2025 holiday dwellings accounted for 84.7% of establishments and 42.6% of bed places. In Gaeta and Minturno, the order of the two towns changes when you switch from establishments to beds. Compare the two measures and ask in Italian how many people can sleep in the same flat.</p>
<p><a href="italy-stays/en/#compare">Compare two municipalities →</a> · <a href="italy-stays/istat-2025.csv" download>Municipal data · CSV</a></p>
<p><a href="italy-stays/" hreflang="it" lang="it">Italiano</a> · <a href="italy-stays/en/" hreflang="en" lang="en">English</a> · <a href="italy-stays/zh/" hreflang="zh-Hans" lang="zh-Hans">简体中文</a> · <a href="italy-stays/de/" hreflang="de" lang="de">Deutsch</a> · <a href="italy-stays/fr/" hreflang="fr" lang="fr">Français</a> · <a href="italy-stays/es/" hreflang="es" lang="es">Español</a> · <a href="italy-stays/pt/" hreflang="pt-PT" lang="pt-PT">Português</a> · <a href="italy-stays/ja/" hreflang="ja" lang="ja">日本語</a> · <a href="italy-stays/nl/" hreflang="nl" lang="nl">Nederlands</a></p>
<p class="rd-note">Source · Istat, 2025. CatCasa selected two categories and calculated shares. Annual capacity includes seasonal openings. Check availability with the property.</p>
</section>
<section class="block" id="term-budget">
<p class="kicker"><strong>Eight countries · 30 currencies</strong><time datetime="2026-12-28">28 Dec 2026 · UTC</time></p>
<h2><a href="term-budget/">Will $4,000 cover five rent payments in Milan or six in Madrid?</a></h2>
<p>In this example a Milan room costs €40 more per month, but five payments cost €495 less than six in Madrid. Set the two contract lengths separately and compare rent per study week in your own currency.</p>
<p><a href="term-budget/#compare">Compare two areas →</a> · <a href="term-budget/comparisons.csv" download>Download 12 examples · CSV</a></p>
<p><a href="term-budget/" hreflang="en" lang="en">English</a> · <a href="term-budget/zh/" hreflang="zh-Hans" lang="zh-Hans">简体中文</a> · <a href="term-budget/zh-hant/" hreflang="zh-Hant" lang="zh-Hant">繁體中文</a> · <a href="term-budget/fr/" hreflang="fr" lang="fr">Français</a> · <a href="term-budget/de/" hreflang="de" lang="de">Deutsch</a> · <a href="term-budget/it/" hreflang="it" lang="it">Italiano</a> · <a href="term-budget/es/" hreflang="es" lang="es">Español</a> · <a href="term-budget/pt/" hreflang="pt-PT" lang="pt-PT">Português</a> · <a href="term-budget/ja/" hreflang="ja" lang="ja">日本語</a> · <a href="term-budget/ko/" hreflang="ko" lang="ko">한국어</a> · <a href="term-budget/id/" hreflang="id" lang="id">Bahasa Indonesia</a> · <a href="term-budget/nl/" hreflang="nl" lang="nl">Nederlands</a></p>
<p class="rd-note">Based on 32,506 long-term ads in 194 search areas on 26 December 2026. Currency conversions use European Central Bank reference rates from 24 December. Allow separately for bills, fees and deposits.</p>
</section>
<section class="block" id="semester-gaps">
<p class="kicker"><strong>Exchange stays in nine cities</strong><time datetime="2027-01-01">1 Jan 2027 · UTC</time></p>
<h2><a href="semester-gaps/">Will you have your room keys when you need them?</a></h2>
<p>For a Stuvo contract starting on Friday 5 February 2027 in Leuven, an arrival on 1 February can mean four nights elsewhere. Miss both Friday key slots and wait until Monday, and that becomes seven nights under the same contract.</p>
<p><a href="semester-gaps/#plan">Check dates and costs →</a> · <a hreflang="fr" lang="fr" href="semester-gaps/fr/#lille-welcome">Arrivée à Lille →</a> · <a hreflang="de" lang="de" href="semester-gaps/de/#vienna-presemester">Früher nach Wien →</a> · <a hreflang="zh-Hans" lang="zh-Hans" href="semester-gaps/zh/#lille-welcome">里尔交换住宿日期 →</a> · <a hreflang="nl" lang="nl" href="semester-gaps/nl/#leuven-friday">Sleutel afhalen in Leuven →</a></p>
<p class="rd-note">Compare an early handover in <a href="semester-gaps/#lille-welcome">Lille</a> with two arrival deadlines at <a href="semester-gaps/#vienna-kickoff">WU Vienna</a>. The 14 examples include temporary stays on both sides of a rental in Lisbon. Travel dates and temporary rates are illustrative. Eligibility varies by provider.</p>
</section>
<section class="block" id="budget-steps">
<p class="kicker"><strong>Eight countries</strong><time datetime="2027-01-01">1 Jan 2027 · UTC</time></p>
<h2><a href="budget-steps/">Does a higher rent cap give you more private rooms?</a></h2>
<p>Ten more Porto listings fit when the monthly cap rises from €700 to €800. Only one is a private room. In Tokyo, the step from ¥70,000 to ¥80,000 adds 390 furnished apartments and no private rooms.</p>
<p><a href="budget-steps/#areas">Compare 110 search areas →</a> · <a href="budget-steps/counts.csv" download>Download 1,938 rows (CSV)</a> · <a lang="zh-Hans" href="budget-steps/zh/">东京房租预算 →</a> · <a lang="pt" href="budget-steps/pt/">Quartos no Porto →</a> · <a lang="de" href="budget-steps/de/">WG-Zimmer in Stuttgart →</a></p>
<p class="rd-note">A snapshot of 32,890 long-term asking rents. Prices may be starting rates. The figures do not establish availability.</p>
</section>
<section class="block" id="waseda-exchange">
<p class="kicker"><strong>Tokyo</strong><time datetime="2027-01-01">1 Jan 2027 · UTC</time></p>
<h2><a href="waseda-exchange/">Which Waseda exchange dorms cost ¥80,000 a month or less?</a></h2>
<p>Hoshien 5 has the lowest starting rent, but its minimum with monthly charges is ¥13,100 above Sodai-ryo’s North Wing. Test your budget against the highest charge in each dorm before choosing your preferences.</p>
<p><a href="waseda-exchange/#budget">Compare six room groups →</a> · <a lang="ja" hreflang="ja" href="waseda-exchange/ja/">交換留学生寮の費用 →</a> · <a lang="zh-Hans" hreflang="zh-Hans" href="waseda-exchange/zh/">春季宿舍预算 →</a> · <a lang="ko" hreflang="ko" href="waseda-exchange/ko/">기숙사 비용 →</a></p>
<p class="rd-note">Waseda assigns rooms by lottery. The study includes <a href="waseda-exchange/#dates">spring 2027 application dates</a> and an example for a move-out on 5 August. Confirm fee schedules with the university.</p>
</section>
<section class="block" id="tokyo-lines">
<p class="kicker"><strong>Tokyo</strong><time datetime="2026-12-27">27 Dec 2026 · UTC</time></p>
<h2><a href="tokyo-lines/">Tokyo apartment search by train line</a></h2>
<p>At ¥80,000 or less per month and within a 10-minute walk of a station, 13 of the 14 ads on the Fukutoshin Line also matched the Yurakucho Line. Searching both found 16 distinct ads. Allowing a 15-minute walk raised the total to 37.</p>
<p><a href="tokyo-lines/#compare">Compare 23 train lines →</a> · <a hreflang="ja" lang="ja" href="tokyo-lines/ja/">家賃・駅徒歩で沿線を比較 →</a> · <a hreflang="zh-Hans" lang="zh-Hans" href="tokyo-lines/zh/">东京租房线路对比 →</a></p>
<p class="rd-note">The sample covers 955 furnished apartment ads from XROSS HOUSE in CatCasa’s Tokyo area. Of these, 695 had station data. Prices use the minimum advertised rent before fees.</p>
</section>
<section class="block" id="room-board">
<p class="kicker"><strong>Student costs</strong><time datetime="2027-01-01">1 Jan 2027 · UTC</time></p>
<h2><a href="room-board/">Would you save money by moving out of residence?</a></h2>
<p>One €650 room saves €60 over five payments in a made-up semester budget. Paying for one extra month makes the private room €590 more expensive. Compare your bill with and without the school meal plan, then check what you still owe.</p>
<p><a href="room-board/#compare">Check your limit →</a> · <a href="room-board/#valencia">Valencia</a> · <a href="room-board/#oviedo">Oviedo</a> · <a href="room-board/#tokyo">Tokyo</a></p>
</section>
<section class="block" id="lower-rent">
<p class="kicker"><strong>Rent and deposit</strong><time datetime="2026-12-31">31 Dec 2026 · UTC</time></p>
<h2><a href="lower-rent/">When does a cheaper rent take more of your moving budget?</a></h2>
<p>On 21,160 of 71,524 links to a cheaper offer with both deposits known, one full month of rent plus the deposit came to more. A link counts once across languages, and an ad can appear in several pairs.</p>
<p><a href="lower-rent/#compare">Try two offers →</a> · <a href="lower-rent/#areas">Explore 67 areas →</a> · <a href="lower-rent/#method">Check the method</a></p>
</section>
<section class="block" id="semester-lab">
<p class="kicker"><strong>Student housing worksheet</strong><time datetime="2026-12-31">31 Dec 2026</time></p>
<h2><a href="semester-lab/">What will a semester of rent cost?</a></h2>
<p>In a Tokyo practice quote, a room saves ¥2,500 per month but costs ¥15,000 more in fees. When does it become cheaper? Try eight rent questions, check the working and change one condition at a time.</p>
<p><a href="semester-lab/#tokyo">Try Tokyo →</a> · <a href="semester-lab/#film">Watch the five-minute film</a> · <a href="semester-lab/#print">Print a worksheet</a></p>
</section>
<section class="block" id="campus-rooms">
<p class="kicker"><strong>Rooms near 19 university sites</strong><time datetime="2026-12-31">31 Dec 2026 · UTC</time></p>
<h2><a href="campus-rooms/">How much does a room cost a little farther from campus?</a></h2>
<p>At <a href="campus-rooms/#lyon">Lyon 2, Berges du Rhône</a>, the median monthly asking rent fell from €625 within 2 km to €545 in the 2–4 km band. Around <a href="campus-rooms/#poggi">Bologna’s Palazzo Poggi</a>, it rose from €650 to €730. Try your monthly limit and see how many ads and map locations fit it.</p>
<p><a href="campus-rooms/#compare">Compare rents →</a> · <a hreflang="fr" lang="fr" href="campus-rooms/fr/">Chambres près des campus</a> · <a hreflang="it" lang="it" href="campus-rooms/it/">Stanze vicino all’università</a> · <a hreflang="de" lang="de" href="campus-rooms/de/">Zimmer in Uninähe</a> · <a hreflang="es" lang="es" href="campus-rooms/es/">Habitaciones cerca del campus</a> · <a hreflang="pt-PT" lang="pt-PT" href="campus-rooms/pt/">Quartos perto da universidade</a> · <a hreflang="zh-Hans" lang="zh-Hans" href="campus-rooms/zh/">校区周边单间比价</a></p>
<p class="rd-note">Spacest ads on CatCasa, 31 December 2026. Distances are straight lines from a named point at each university. Several ads may share a map location. Check the route and the total bill for the dates you need.</p>
</section>
<section class="block" id="rent-fit">
<p class="kicker"><strong>Seven countries</strong><time datetime="2026-12-26">26 Dec 2026 · UTC</time></p>
<h2><a href="rent-fit/">Where does €700 cover the median rent for a room?</a></h2>
<p>In 115 of 154 search areas, the median advertised rent for a private room was at or below €700 per month. Subtract bills, spread one-off costs over your stay and compare two places using the same housing type.</p>
<p><a href="rent-fit/#calculator">Compare your budget →</a> · <a href="rent-fit/#madrid-rome">Madrid and Rome at €695</a> · <a hreflang="zh-Hans" lang="zh-Hans" href="rent-fit/zh/">欧洲租房预算计算器 →</a></p>
<p class="rd-note">Across private rooms, studios and apartments there were 193 search areas with a qualifying sample. Area names can overlap. Check current availability separately.</p>
</section>
<section class="block" id="studio-or-room">
<p class="kicker"><strong>New comparison</strong><time datetime="2026-12-26">26 Dec 2026 · UTC</time></p>
<h2><a href="studio-or-room/">A room or a studio for the semester?</a></h2>
<p>For a room, the median asking rent was €70 lower in Porto than in Lisbon. For a studio, it was €177.50 higher. Compare 11 search areas or enter two real offers and include monthly bills.</p>
<p><a href="studio-or-room/#compare">Compare two offers →</a> · <a href="studio-or-room/#data">See samples and quartiles</a> · <a href="studio-or-room/studio-room.csv" download>Download CSV</a></p>
<p class="rd-note">A separate catalogue snapshot with at least 30 long-term ads of each type in every area. The samples differ from the December 17 study above.</p>
</section>
<section class="block" id="unterricht" lang="de">
<p class="kicker"><strong>Unterrichtsmaterial</strong><time datetime="2026-12-26">26. Dezember 2026</time></p>
<h2><a href="mietvergleich/">Welches Zimmer passt ins Budget?</a></h2>
<p>Zwei fiktive Angebote, sechs Monate Praktikum und eine Kaution in drei Raten. Vergleiche den Gesamtpreis mit dem Geld, das in den ersten Monaten tatsächlich verfügbar sein muss.</p>
<p><a href="mietvergleich/#rechnung">Kassenplan ausprobieren →</a> · <a href="mietvergleich/zimmervergleich.pdf">Arbeitsblatt mit Lösung (PDF)</a></p>
<p class="rd-note">45 Minuten für Klasse 9 und höher sowie berufliche Schulen. Alle Zahlen sind erfunden.</p>
</section>
{directory}
<section id="files" class="block"><h2>Download the data</h2>
<p>{len(FILES)} aggregate tables in UTF-8. <a href="methods.html">Read the methods and limitations</a> before combining rows.</p>
<dl class="downloads">{files}</dl>
<p><a href="datapackage.json" download>Field definitions, missing values and SHA-256 hashes (JSON)</a> · <a href="{REPO}/blob/main/CITATION.cff">Citation file</a></p>
<p>CatCasa published this snapshot from its own rental search catalogue. Listings come from Spacest and XROSS HOUSE. The samples cannot establish citywide prices or current availability.</p>
<a href="{REPO}/blob/main/verify.py">Verify the tables with Python ↗</a></section>"""
    page("index.html", TITLE, DESC, body, schema={
        "@type": "Dataset", "@id": BASE + "#dataset", "name": TITLE, "creator": ORG,
        "temporalCoverage": DATE, "version": "2026.12.17", "measurementTechnique": "Counts of public long-term rental ad IDs, by advertised monthly rent",
        "variableMeasured": ["Monthly asking rent in local currency", "Number of ads", "Number of ads at or below rent ceiling", "Shared listing count"],
        "distribution": [
            {"@type": "DataDownload", "name": v[0], "description": v[1], "encodingFormat": "text/csv",
             "contentUrl": BASE + "data/" + k + ".csv"} for k, v in FILES.items()
        ],
        "isBasedOn": "https://catcasa.io/cities"
    })


def methods():
    body = f"""<article class="reading">
<p class="kicker"><strong>Methods</strong><span>CatCasa</span><time datetime="{DATE}">17 Dec 2026 · UTC</time></p>
<h1>What counts as a rental ad?</h1>
<p class="lede">One listing ID counts once in a given search. The same ID can appear in several searches. Two different IDs can describe the same home.</p>
<div class="copy">
<h2>Where the numbers come from</h2>
<p>CatCasa is a rental search platform. It prepared this analysis using the anonymous long-term results of its <a href="https://catcasa.io/cities">public catalogue</a>. Spacest supplied the European listings and XROSS HOUSE supplied the Tokyo listings. These are convenience samples. No city has been weighted to match its housing stock.</p>
<p>On 17 December 2026 CatCasa read 191 markets page by page, comparing the reported totals with the rows read and checking membership against the public listing sitemap. The set of 2,099 public listing IDs stayed the same at the beginning and end of each collection. This check cannot prove that every listing stayed unchanged between reads.</p>
<p>The first pass ran from 16:42 to 16:43 UTC. A second check of Milan intersections ran at 17:43–17:44. Budget counts were taken at 18:24–18:25 and Milan pairs at 18:26. The later passes matched the original published group sizes, ranges and medians, and the Milan overlap counts agreed across checks. Differences from other snapshots may reflect coverage or filters.</p>
<h2>Who enters the sample</h2>
<p>Each retained ad had a positive monthly price, a city and an explicit accommodation type. Missing currency values defaulted to EUR. Tokyo used JPY. The study excluded demo records, IDs outside the public sitemap, and types outside room, shared-room, studio and apartment. In Tokyo, 984 additional ads had no separate type field in the search results and were excluded. The follow-up below uses price lines in the detailed listings.</p>
<p>At three or four observations the study publishes only a range and count. At five or more it also publishes the median and budget counts. The median is the middle asking price, or the mean of two middle prices when the count is even. An omitted group is below the reporting threshold or has no eligible ads. A blank median is never a zero.</p>
<p>The 57 city and type groups contain 870 ads across 36 markets. Of those, 35 groups covering 792 ads meet the five-ad threshold. Milan adds 52 overlapping campus and metro views, 48 of which meet that threshold. Never add those views to city totals.</p>
<h2 id="sample-versions">Why do earlier CatCasa counts differ?</h2>
<p><strong>Walking to two Milan addresses.</strong> On 18 December 2026, CatCasa compared 56 Spacest room ads in Milan at 37 distinct map points. Try the <a href="bocconi-room-walking-time.html">Bocconi classroom comparison</a> or <a href="bicocca-stanza-u1-u16.html" lang="it">una stanza per U1 e U16 in Bicocca</a>. Both require a walk within the stated limit each way for both addresses. Station travel is a separate calculation. <a href="{classrooms.META}">Seven source tables and documentation</a>.</p>
<p><strong>Can one ad change a median?</strong> The <a href="milan-naba-ied-sciesa.html#en">NABA and IED Sciesa comparison</a> holds NABA fixed. It tests one omission at a time in each even campus and home type sample of at least six. When an even sample splits exactly at a rent limit, removing one lower or one higher rent gives opposite answers about the new median. The <a href="sciesa/milan-median-check.csv">139 checks</a> cover 15 groups in nine areas. The counts describe sensitivity to one omission, not odds of future availability.</p>
<p><strong>Housing and the M2 fare boundary.</strong> The <a href="vimodrone-milano-m2.html#en">Milan and Vimodrone comparison</a> uses two hypothetical monthly housing costs and three pairs of ATM pass prices checked on 18 December 2026. The <a href="vimodrone/monthly-passes.csv" download>454 rows</a> cover all ways to allocate one to twelve calendar months among those pairs. For any one traveller, use only combinations for which they qualify. Prices are in euro cents. The housing limit for Vimodrone rounds down so the combined cost stays within the Milan total.</p>
<p><strong>Different limits at two campuses.</strong> Each room ID had one asking rent across campus searches. When the two limits differ, an ID must meet the lower limit to appear in both results. The <a href="milan-campus-budgets.html#en">two rent limits calculator</a> uses 45 pairs of campus areas with at least five room ads on each side before filtering. The <a href="milan-limits/milan-room-limits.csv" download>4,500 combinations</a> include 450 checks where the limits are equal. All 450 reproduce the original counts.</p>
<p><strong>Campus and metro searches.</strong> For the <a href="milan-campus-after-metro.html">65 campus and line pairs</a>, subtract the shared count from the second search to find additional IDs. Use the room sample for the 17 December 2026 Milan catalogue. <a href="milan-campus-after-metro.html#rents">Read the 52 sample sizes and asking rents</a> and <a href="milan-campus-after-metro.html#lines">the 110 metro pairs</a> as HTML.</p>
<p><strong>Five months in Paris.</strong> The <a href="paris-studio-cinq-mois.html#en">deposit comparison</a> assumes two hypothetical furnished studios with monthly advance payments, a fixed charge for each lease and full return of the deposit. The <a href="paris-budget/scenarios.csv">1,540 scenarios</a> vary separate bills, the deposit, one-off expenses and available cash. These examples are independent of the four Paris studio ads in the December sample.</p>
<p><strong>Ostuni without a car.</strong> The <a href="ostuni-villanova-autobus-famiglie.html#en">bus comparison</a> uses two hypothetical quotes (€690 in town and €716 on the coast). Each paying rider buys two single tickets per outing. The <a href="ostuni-linea-1/esempi.csv">2,160 examples</a> cover 1 to 6 paying riders, 0 to 14 days, zero to one extra round trip per day and three prices. All amounts in the table are whole euro cents. The fare limit is the difference between lodging costs divided by the ticket count, rounded down. It is blank for zero journeys. The prices illustrate sensitivity. Confirm the fare and route with the operator. Last departures apply to the published winter schedule through 8 June 2027.</p>
<p><strong>Ostuni with children.</strong> The <a href="ostuni-appartamenti-famiglie.html#en">family apartment example</a> tests 528 combinations of beach days and afternoon returns under three travel and parking rules. All amounts and times are hypothetical. The <a href="ostuni-famiglie/catcasa-ostuni-famiglie.pdf">fillable Italian worksheet</a> has no submit action.</p>
<p><strong>Milan exchange budget.</strong> The <a href="milan-room-comparison-calculator.html">room comparison calculator</a> illustrates the effect of paying one to five months in advance. The two offers are fictional. The sum of payments for the full term less the deposit refund equals the stay cost. The download reports euro amounts to two decimal places and commute times in minutes.</p>
<p><strong>Evenings in Montesilvano.</strong> The <a href="montesilvano-pescara-ultima-v1.html#en">last V1 comparison</a> uses public TUA notices for December 2026 plus two fictional housing offers. The 3,640 scenarios compare time at the terminus with the last planned departure. No observed rent or transfer fare enters the calculation. <a href="montesilvano/dec24-26.csv">Example amounts and margins</a> · <a href="montesilvano/v1.csv">Notices and departure times</a>.</p>
<p><strong>Arrival dates in Valencia.</strong> The <a href="valencia-affitto-maggio.html#en">move-in worksheet</a> compares two fictional written totals, both ending on 1 July. To find the nightly ceiling, subtract only the fixed fees for temporary lodging from the saving on rent. Divide the remainder by the nights to cover and round down to a cent. To find the actual saving, also deduct the cost of those nights. Changing a date requires a new written quote.</p>
<p><strong>Annual rent in Ostuni.</strong> The <a href="ostuni-affitto-annuale.html#en">annual worksheet</a> adds twelve independently entered rents and compares that total with twelve equal payments. Extend the stay by the same number of nights on each side. Refundable deposits affect cash needed at signing. These January 2027 examples replace the earlier single-property figures. All amounts for both worksheets are fictional.</p>
<p><strong>Walking distance.</strong> The <a href="polimi-walk/">Polimi walking study</a> checks each of 56 Milan room ads against four street addresses. It applies the time limit to the longer of the two modelled walks between the address and the advertised point. A separate comparison traces 112 directions between public stations and those addresses. No room locations are published. The <a href="polimi-walk/gate-counts.csv" download>room counts</a> use two catalogue checks at 23:50 UTC on 17 December 2026.</p>
<p><strong>Reading a search page.</strong> The <a href="metro/#groups">Milan filter comparison</a> shows the progression from 207 M1 results to 205 positive long-term euro rents. Of those, 195 stated Milan as their city and 29 were room ads with Milan explicitly recorded. See the <a href="metro/milan-filters.csv" download>18 filters</a> or the <a href="metro/line-groups.csv" download>341 group counts</a>. CatCasa repeated the filters at 22:35–22:36 UTC and the group counts at 22:53–22:54 UTC. These two supplementary files accompany the three-language comparison and sit outside the original nine-table release.</p>
<p><strong>Tokyo.</strong> A <a href="https://gist.github.com/Jason-Shen2/bcf3ff8fed3c97babac916c6152ecd5b">table published at 16:09 UTC</a> reported 34 XROSS HOUSE ads, including seven private rooms with a median asking rent of ¥48,000. At 16:42–16:43 UTC the public results covered a different pool. Of 1,078 eligible XROSS HOUSE IDs before checking the type, 73 explicitly described a private room and 21 a shared bedroom. The private-room median in this second sample was ¥47,000. The results omitted the type field for the remaining 984. A missing studio row in the later table cannot establish that no studios were offered.</p>
<p><strong>Full months in Gaeta.</strong> The <a href="gaeta/en.html">2027 rent calendar</a> uses a fictional quote. The <a href="gaeta/monthly.csv">twelve amounts</a> produce <a href="gaeta/periods.csv">78 uninterrupted stays</a>. Count the first night and exclude checkout day. For a placement from 20 June to 1 August, both May through July and June through August work. A 2 August checkout needs a new quote for the extra night in the earlier option. Ask about key collection and charges separately.</p>
<p><strong>Lisbon Metro and study locations.</strong> A <a href="lisboa/en.html">separate check on 18 December at 02:39 UTC</a> counted 20 room ads among 49 long-term Spacest ads. The test uses a straight-line radius around a study location or a ride between two distinct stations on one line, with the same radius at each end. Each ad counts once per destination. Five ads met both the NOVA Campolide and Católica Palma de Cima tests at €650, 650 metres and eight stops. They shared just two published map points. Neither a point nor a price establishes that a room is vacant. <a href="lisboa/station-choices.csv">Exit station counts</a> hold the two radii separate to show which end changes the result.</p>
<p><strong>Renting in Tokyo for one to twelve months.</strong> The <a href="tokyo-stay/">stay calculator</a> uses a separate 12:37–12:38 UTC check on 18 December. CatCasa excluded one ad with inconsistent initial charges and retained 1,093 price options in 1,077 ads. After adding standard entry and tax-inclusive exit charges, six of 983 furnished apartment options fit a five-month budget of ¥400,000. Prices for utilities, transfers and other personal arrangements can change the result. Download the <a href="tokyo-stay/term-budgets.csv" download>4,608 budget comparisons</a> or <a href="tokyo-stay/price-groups.csv" download>grouped prices</a>.</p>
<p><strong>Tokyo monthly charges.</strong> A <a href="tokyo/">separate check on 18 December at 00:32 UTC</a> matched the price lines in Japanese, English and Chinese for 1,078 XROSS HOUSE ads. The 984 listings without a search type quoted furnished apartments. Fifteen ads filed under shared accommodation also offered a private room. The <a download href="tokyo/monthly-medians.csv">new medians</a> include 88 private room options. The median starting rent was ¥48,000 and the median starting subtotal including listed common and support charges was ¥64,500. Utility and guarantee costs can fall outside the subtotal. The original data package is unchanged.</p>
<p><strong>Milan.</strong> An <a href="https://gist.github.com/Jason-Shen2/02749d37334d9b6a8644934f914f170c">earlier table</a> counted all the room ads that matched each geographic filter. The study here also requires the city field to match Milan and the ID to appear in the listing sitemap. A check at 20:06 UTC on 17 December 2026 reproduced both sets of counts by applying these filters to the same results. Some rows in each geographic search did not have a matching city field.</p>
<div class="scroll" role="region" aria-label="Comparison of Milan sample rules" tabindex="0"><table>
<caption>Room ads in the two Milan samples, 17 December 2026</caption>
<thead><tr><th scope="col">Filter</th><th scope="col">All matches</th><th scope="col">Study</th><th scope="col">Median in both</th></tr></thead>
<tbody><tr><th scope="row">Leonardo</th><td>10</td><td>9</td><td>€680</td></tr>
<tr><th scope="row">Bovisa</th><td>13</td><td>11</td><td>€625</td></tr>
<tr><th scope="row">M2</th><td>17</td><td>16</td><td>€700</td></tr></tbody></table></div>
<p>Use one release consistently. Any difference across the Tokyo samples may reflect catalogue coverage or classification. The two releases cannot show a change in market prices or vacancies. Both Paris samples contained four studio ads and four apartment ads with the same price ranges.</p>
<h2>Reading the columns</h2>
<p><code>scope</code> identifies city, campus or metro. <code>area</code> names the filter. <code>unit</code> describes how the provider categorised the accommodation. An apartment price applies to the advertised unit. It provides no bedroom or occupancy guarantee. A shared room involves sharing sleeping space.</p>
<p><code>ads</code> counts eligible IDs. <code>minimum</code>, <code>median</code> and <code>maximum</code> use the indicated currency per month. The number in <code>at_or_below</code> includes an ad priced exactly at <code>monthly_ceiling</code>. Each budget row reuses the full sample, so never sum rows at different ceilings. Divide by <code>ads</code> for the share.</p>
<p>Bills, deposit requirements, dates and minimum stays can differ. This study observes asking rents. It cannot estimate signed rents, availability or total monthly costs.</p>
<h2>Combining searches in Milan</h2>
<p>A campus filter covers a straight-line radius of two kilometres from one reference point. A line filter follows the platform’s nearby-station search. Both serve as starting points for checking actual trips. Neither measures door-to-door time.</p>
<p>The five line searches found 109 room matches across 56 distinct listing IDs. In <code>line-sets.csv</code>, each ID belongs to exactly one set. In <code>common-ads.csv</code>, each intersection includes IDs that also matched other lines. In <code>campus-and-line.csv</code>, each line column counts the IDs shared with that campus filter, including small counts for overlap checks.</p>
<p>For two lines at the same budget, add <code>hits_a</code> and <code>hits_b</code>, then subtract <code>both</code> once. The result is <code>distinct_ids</code>. The extra ads from adding line B are <code>hits_b − both</code>. The overlap changes with the price limit. See the <a href="milan-metro-overlap.html">M1 and M5 example</a>.</p>
<h2 id="campus-pairs">Comparing two campus areas</h2>
<p>At 20:27–20:28 UTC CatCasa read the 13 campus results again to measure overlap. A second pass at 20:28 counted the contributions of each Milan room ID to every pair. Both methods agreed on all 528 pair rows and 11 city comparisons. The listing ID set, the campus sizes, the campus and line intersections and the 100 line comparisons matched the earlier passes.</p>
<p>The <a href="data/campus-pairs.csv" download>campus table</a> covers all 78 unordered pairs without a price limit. For the 45 pairs where each full room sample had at least five ads it includes ten rent ceilings. Within a row, <code>both</code> counts the intersection and <code>distinct_ids</code> the union. Subtract <code>both</code> from <code>hits_b</code> to see how many IDs the second search adds. The label <code>all</code> removes the rent cap.</p>
<p>The <a href="data/campus-distances.csv" download>distance table</a> uses the haversine formula with Earth radius 6,371,000 m. It reports the nearest metre between each pair of campus reference points. The column <code>circles_meet</code> equals 1 when this distance is at most 4,000 m before rounding. Each search radius is 2,000 m. The nearest case to the boundary is more than 19 m away. The two rent columns use inclusive limits. Blank cells indicate a full campus sample below five ads on at least one side. A zero indicates that no shared ad met the price limit. Coordinates and derived distances © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>.</p>
<p>The <a href="data/campus-coverage.csv" download>city comparison</a> always uses all 13 campuses. <code>filter_hits</code> counts appearances across searches. Each eligible ID contributes once to <code>one_campus</code>, <code>multiple_campuses</code> or <code>outside_all</code>. The first two groups sum to <code>in_any</code>. These counts come from the underlying sets. Adding pairwise overlap counts would count some IDs several times.</p>
<p>The <a href="milan-campus-map.html">campus diagram</a> locates the search centres and displays the matched counts. Campus coordinates © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Metro paths © <a href="https://dati.comune.milano.it/dataset/ds539_atm-percorsi-linee-metropolitane">Comune di Milano / AMAT</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, grouped by line, rounded and cropped. Campus coordinates do not disclose home locations.</p>
<h2>Verify and cite the release</h2>
<p>The <a href="{REPO}">project repository</a> contains an offline checker for internal consistency, including exact line sets, the overlap matrix, budget counts, and bounds on campus intersections. It checks the published aggregates. The files contain no individual IDs, addresses or raw listings, so they cannot reproduce historical search results from scratch.</p>
<p>Earlier notes include the <a href="https://gist.github.com/Jason-Shen2/cf9908034abbd803813e433dec019b11">public city searches</a> and the <a href="https://gist.github.com/Jason-Shen2/e0e6fd77d8a7e7436948458c9ebc89de">Milan intersection check</a>. The <a href="https://docs.google.com/spreadsheets/d/e/2PACX-1vTzDsnSzQclZ1efu97SRE_pbQN3cIhlLNZO074k5tWHthpSHX0cUBGA4R80puGoY5DmdJObNpt8fMmO/pubhtml">read-only tables</a> also show the 109 price groups.</p>
<p class="smallprint">Suggested citation · CatCasa. <a href="./">{TITLE}</a>. 17 December 2026 UTC. Include the scope, unit type, currency, sample size and any rent ceiling used.</p>
</div></article>"""
    page("methods.html", "How CatCasa counts rental ads, budgets and search overlaps",
         "Definitions, time of collection, sample limits and the arithmetic behind CatCasa’s published rental data.", body)


def explore():
    modes = {
        "EUR-room": ("Room · EUR", 650),
        "EUR-studio": ("Studio · EUR", 900),
        "EUR-apartment": ("Apartment · EUR", 1500),
        "JPY-room": ("Private room · JPY", 45000),
        "JPY-shared-room": ("Shared room · JPY", 35000),
    }
    views = {"city": "City", "metro": "Milan line", "campus": "Milan campus"}
    groups = []
    for k, bracket in CAPS.items():
        r = RENTS[k]
        mode = r["currency"] + "-" + r["unit"]
        assert mode in modes
        groups.append({"mode": mode, "area": r["area"], "scope": views[r["scope"]], "n": int(r["ads"]), "counts": bracket})
    groups.sort(key=lambda r: (r["scope"], r["area"]))
    subset = [r for r in groups if r["mode"] == "EUR-room"]
    default_rows = []
    for r in subset:
        h, n = r["counts"][650], r["n"]
        default_rows.append(f'<tr><th scope="row">{esc(r["area"])}</th><td>{esc(r["scope"])}</td>'
                            f'<td>{h}</td><td>{n}</td><td>{100*h/n:.1f}%</td></tr>')
    choices = "".join(f'<option value="{k}" data-start="{v[1]}">{esc(v[0])}</option>' for k, v in modes.items())
    body = f"""<section class="board">
<header class="reading"><p class="kicker"><strong>Budget explorer</strong><span>CatCasa</span>
<time datetime="{DATE}">17 Dec 2026 · UTC</time></p>
<h1>Count ads within a monthly budget</h1>
<p class="lede">Each row shows the ads priced at or below a rent ceiling. Milan’s campus and metro filters overlap. Read each row separately.</p>
<p><a href="workbook.html#rent-limit">Use your move-in budget to work out a rent ceiling</a>.</p></header>
<form id="filters" class="tools" hidden>
<label>Housing and currency<select id="mode">{choices}</select></label>
<label>Monthly ceiling<select id="ceiling"></select></label>
<label>City, campus or line<input id="area" type="search" placeholder="e.g. Porto or M5" autocomplete="off"></label>
<button type="reset">Reset</button></form>
<noscript><p>Showing the €650 room sample. Other budgets are in the <a href="data/budget-counts.csv">full CSV</a>.</p></noscript>
<p id="summary" role="status">{len(subset)} groups · Room · EUR · €650 or less</p>
<div class="scroll" role="region" aria-label="Budget counts by area" tabindex="0">
<table id="results" aria-describedby="summary"><thead><tr><th scope="col">Area</th><th scope="col">Filter</th>
<th scope="col">Within budget</th><th scope="col">Sample</th><th scope="col">Share</th></tr></thead>
<tbody>{''.join(default_rows)}</tbody></table></div>
<div class="smallprint">
<p>Only groups with five or more observations qualify. A zero means the sample exists but no ads meet the ceiling. A missing area may have too few ads. Read the <a href="methods.html">sample rules</a> or <a href="data/budget-counts.csv" download>download all 769 budget counts</a>.</p>
<p>CatCasa’s public catalogue supplied the listed prices. Actual monthly expenses can include extra charges. Filters run locally in your browser.</p></div>
</section><script id="observations" type="application/json">{as_json(groups)}</script>
<script defer src="explore.js"></script>"""
    page("explore.html", "Rental ads within a monthly budget by city and housing type",
         "Choose a rent ceiling to see how many long-term room, studio and apartment ads meet it across the CatCasa sample.", body)



def workbook():
    pdf = "catcasa-student-rental-workbook.pdf"
    title = "How to compare two student rooms for a five-month stay"
    summary = ("In this example, the €700 room costs €125 less over five months than the €650 room. "
               "Calculate a rent limit from your move-in budget or download a fillable worksheet.")
    inputs = [("Rent per month", "€650", "€700"), ("Bills per month", "€75", "€40"),
              ("Transport per month", "€30", "€20"), ("One-off fees", "€200", "€50"),
              ("Refundable deposit", "€1,300", "€700"), ("One-way trip", "35 min", "20 min"),
              ("Recurring monthly cost", "€755", "€760"), ("Five-month cost", "€3,975", "€3,850"),
              ("Average per month", "€795", "€770"), ("Cash at entry", "€2,255", "€1,510"),
              ("Total commute", "93 h 20 min", "53 h 20 min")]
    table = "".join(f'<tr><th scope="row">{label}</th><td>{a}</td><td>{b}</td></tr>' for label, a, b in inputs)
    body = f"""<article class="reading">
<header><p class="kicker"><strong>Student rental workbook</strong><span>CatCasa</span><time datetime="{DATE}">17 Dec 2026</time></p>
<h1>{title}</h1><p class="lede">{summary}</p>
<a class="primary" href="{pdf}" download type="application/pdf">Download the six-page PDF <span aria-hidden="true">↓</span></a>
<p class="rl-intro">Paying several months in advance? <a href="milan-room-comparison-calculator.html">Compare both offers and export a monthly payment schedule</a>.</p>
<p class="rl-intro"><a href="#rent-limit">Find a rent limit from two budgets</a> · <a href="#rent-limit-zh" lang="zh">中文</a> · <a href="#rent-limit-it" lang="it">Italiano</a> · <a href="#rent-limit-fr" lang="fr">Français</a> · <a href="#rent-limit-pt" lang="pt">Português</a> · <a href="#rent-limit-es" lang="es">Español</a></p></header>
<figure class="data">
<div class="scroll" role="region" aria-label="Worked room comparison" tabindex="0">
<table><caption>Example offers for the same dates and 16 campus days per month</caption>
<thead><tr><th scope="col">Cost or time</th><th scope="col">Room A</th><th scope="col">Room B</th></tr></thead>
<tbody>{table}</tbody></table></div>
<figcaption>CatCasa created these examples to illustrate the calculation. Both deposits are assumed to be returned in full and all one-off fees are due at entry.</figcaption></figure>
<div class="copy">
<h2>What would change the decision?</h2>
<p>Room B saves €35 on bills and €10 on transport each month. That covers €45 of its €50 rent premium. The extra €5 per month adds up to €25, while the one-off fees are €150 lower. Over five months, Room B saves €125.</p>
<p>Before choosing, ask how the bills were estimated. An extra €25 every month for heating in Room B would absorb the entire €125 saving. If the landlord gives a range, run the calculation twice, once at each end. The <a href="https://catcasa.io/en/guides/rent-comparison">CatCasa comparison calculator</a> lets you change the term, expenses and commute.</p>
<h2>What is due at the start?</h2>
<p>The example adds the first month of rent, bills and transport to the upfront fees and deposit. That comes to €2,255 for A and €1,510 for B. If two months of rent are due in advance, add another month of rent to the entry budget. Keep the number of months in the full cost unchanged.</p>
<h2>How much time does a shorter route save?</h2>
<p>At 16 days on campus for five months, the student makes 80 round trips. A difference of 15 minutes each way saves 2,400 minutes, or 40 hours. If a course meets in different buildings, test the routes separately and use a typical week.</p>
<h2>Use the worksheet at a viewing</h2>
<p>Save a copy and open it in a PDF reader that supports forms. Page 3 has 25 fields for two offers. The fields accept typed values and the calculations are manual. Page 6 has five checkboxes and questions about bills in Italian, French, Spanish, Portuguese and German. The PDF has no submit button or scripts.</p>
<p>Pages 4 and 5 use <a href="explore.html">room counts in seven cities</a> and a <a href="milan-metro-overlap.html">Milan metro example</a>. On 17 December 2026, M1 and M5 together returned 18 distinct room ad IDs at €650 or less, including seven seen in both searches.</p>
<aside class="smallprint">
<p>CatCasa published this workbook and its <a href="methods.html">research methods</a>. The examples on pages 1 to 3 are hypothetical. The data on pages 4 and 5 come from Spacest ads in CatCasa’s public catalogue. Those counts cannot establish current vacancies, unique homes or citywide rents.</p>
<p><a href="{pdf}" type="application/pdf">Open the PDF in a browser</a> · <a href="https://catcasa.io/en/about">About CatCasa</a></p>
</aside></div></article>"""
    body += rent_limit.section(RENTS, CAPS, as_json)
    page("workbook.html", title, summary, body, schema={
        "dateModified": "2026-12-18",
        "hasPart": {
            "@type": "WebApplication", "name": "CatCasa room budget calculator",
            "url": BASE + "workbook.html#rent-limit", "inLanguage": list(rent_limit.COPY),
            "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web",
            "isAccessibleForFree": True, "publisher": ORG,
            "isBasedOn": [BASE + "data/asking-rents.csv", BASE + "data/budget-counts.csv"],
        },
        "@type": "WebPage", "name": title, "mainEntity": {
            "@type": "DigitalDocument", "name": "The five-month rent check",
            "headline": title, "inLanguage": "en", "author": ORG, "datePublished": DATE,
            "encoding": {"@type": "MediaObject", "encodingFormat": "application/pdf", "contentUrl": BASE + pdf},
            "isBasedOn": [BASE + "explore.html", BASE + "milan-metro-overlap.html"],
        }
    })


def atom_feed():
    """Emit full canonical URLs and stable IDs for the editorial articles only."""
    feed_url = BASE + "studies.xml"
    first_release = "2026-12-17T18:52:41Z"
    studio_date = "2026-12-26T15:07:00Z"
    studio_url = BASE + "studio-or-room/"
    edu_url = BASE + 'mietvergleich/'
    edu_date = '2026-12-26T18:27:00Z'
    fit_date = "2026-12-26T20:26:00Z"
    tokyo_date = "2026-12-27T16:28:00Z"
    semester_date = "2026-12-27T17:00:00Z"
    semester_updated = "2027-01-01T04:13:00Z"
    revised = max(erasmus.STAMP, italy_stays.STAMP, term_budget.STAMP, semester_updated, tokyo_date, fit_date, edu_date, studio_date, max(i.get("revised", i.get("updated", first_release)) for i in NOTES))
    parts = ['<?xml version="1.0" encoding="utf-8"?>',
             '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">',
             f'<id>{BASE}#studies</id>',
             '<title>CatCasa Rental Data · Studies</title>',
             f'<link href="{feed_url}" rel="self" type="application/atom+xml"/>',
             f'<link href="{BASE}" rel="alternate" type="text/html"/>',
             '<author><name>CatCasa</name><uri>https://catcasa.io/</uri></author>',
             f'<updated>{revised}</updated>']
    for k,lang in enumerate(erasmus.LANGS):
        values=erasmus.COPY[lang]
        url=erasmus.canonical(k)
        parts.extend([f'<entry xml:lang="{lang}">',f'<id>{url}</id>',
                      f'<title>{esc(values["title"])}</title>',
                      f'<link rel="alternate" type="text/html" href="{url}"/>',
                      f'<updated>{erasmus.STAMP}</updated>', f'<published>{erasmus.STAMP}</published>',
                      f'<summary>{esc(values["intro"])}</summary>', '</entry>'])
    for k,values in enumerate(italy_stays.COPY):
        lang=values['lang']
        url=italy_stays.canonical(k)
        parts.extend([f'<entry xml:lang="{lang}">',f'<id>{url}</id>',
                      f'<title>{esc(values["title"])}</title>',
                      f'<link rel="alternate" type="text/html" href="{url}"/>',
                      f'<updated>{italy_stays.STAMP}</updated>', f'<published>{italy_stays.STAMP}</published>',
                      f'<summary>{esc(values["intro"])}</summary>', '</entry>'])
    for k,lang in enumerate(term_budget.LANGS):
        values=term_budget.COPY[lang]
        url=term_budget.canonical(k)
        parts.extend([f'<entry xml:lang="{lang}">',f'<id>{url}</id>',
                      f'<title>{esc(values["title"])}</title>',
                      f'<link rel="alternate" type="text/html" href="{url}"/>',
                      f'<updated>{term_budget.STAMP}</updated>', f'<published>{term_budget.STAMP}</published>',
                      f'<summary>{esc(values["intro"])}</summary>', '</entry>'])
    for k,lang in enumerate(semester_gaps.LANGS):
        values=semester_gaps.COPY
        url=semester_gaps.canonical(k)
        parts.extend([f'<entry xml:lang="{lang}">',f'<id>{url}</id>',
                      f'<title>{esc(values["h1"][k])}</title>',
                      f'<link rel="alternate" type="text/html" href="{url}"/>',
                      f'<updated>{semester_updated}</updated>', f'<published>{semester_updated if lang=="nl" else semester_date}</published>',
                      f'<summary>{esc(values["summary"][k])}</summary>', '</entry>'])
    for k,lang in enumerate(tokyo_lines.LANGS):
        values=tokyo_lines.COPY["ui"]
        url=tokyo_lines.canonical(k)
        parts.extend([f'<entry xml:lang="{lang}">',f'<id>{url}</id>',
                      f'<title>{esc(values["heading"][k])}</title>',
                      f'<link rel="alternate" type="text/html" href="{url}"/>',
                      f'<updated>{tokyo_date}</updated>', f'<published>{tokyo_date}</published>',
                      f'<summary>{esc(values["lead"][k])}</summary>', '</entry>'])
    for zh,lang,heading,summary in [
        (False,"en","How far does a monthly rent budget go?",
         "Compare two search areas and calculate a monthly rent limit after bills. At €700, 115 of 154 area filters reached the median room rent."),
        (True,"zh-Hans","欧洲七国租房预算比较",
         "扣除每月账单和一次性费用后，比较两地挂牌月租。上限为 700 欧元时，154 个找房地区中有 115 个的单间中位数在预算内。")
    ]:
        parts.extend([f'<entry xml:lang="{lang}">', f'<id>{fit.canonical(zh)}</id>',
                      f'<title>{esc(heading)}</title>', f'<link rel="alternate" type="text/html" href="{fit.canonical(zh)}"/>',
                      f'<updated>{fit_date}</updated>', f'<published>{fit_date}</published>',
                      f'<summary>{esc(summary)}</summary>', '</entry>'])
    parts.extend(['<entry xml:lang="de">', f'<id>{edu_url}</id>',
                  '<title>Welches Zimmer passt ins Budget?</title>',
                  f'<link rel="alternate" type="text/html" href="{edu_url}"/>',
                  f'<updated>{edu_date}</updated>', f'<published>{edu_date}</published>',
                  '<summary>Ein Kassenplan mit zwei fiktiven Zimmerangeboten, Arbeitsblatt und Lösung für eine Unterrichtsstunde ab Klasse 9.</summary>',
                  '</entry>'])
    parts.extend(['<entry xml:lang="en">', f'<id>{studio_url}</id>',
                  '<title>Room or studio? Compare asking rents in 11 European search areas</title>',
                  f'<link rel="alternate" type="text/html" href="{studio_url}"/>',
                  f'<updated>{studio_date}</updated>', f'<published>{studio_date}</published>',
                  '<summary>The lower room median was in Porto, the lower studio median in Lisbon. Compare long-term ads by type and check two offers with bills over a common stay. The sample covers CatCasa listings on 26 December 2026.</summary>',
                  '</entry>'])
    for item in reversed(NOTES):
        stamp = item.get("updated", first_release)
        change = item.get("revised", stamp)
        url = BASE + item["slug"] + ".html"
        parts.extend([f'<entry xml:lang="{item["lang"]}">', f'<id>{url}</id>',
                      f'<title>{esc(item["title"])}</title>',
                      f'<link rel="alternate" type="text/html" href="{url}"/>',
                      f'<updated>{change}</updated>', f'<published>{stamp}</published>',
                      f'<summary>{esc(item["intro"] + " " + item["limit"])}</summary>', '</entry>'])
    parts.append("</feed>")
    (DOCS / "studies.xml").write_text("\n".join(parts) + "\n", encoding="utf-8")

if __name__ == "__main__":
    quote_cases.build()
    atom_feed()
    table_metadata.publish(DOCS, FILES, BASE, TITLE, DESC)
    home()
    methods()
    explore()
    workbook()
    campus_map.publish(page, read, CAPS, as_json, BASE, ORG)
    for item in NOTES:
        article(item)
    from verify_metro import verify as check_metro
    check_metro(DOCS / "metro")
    import render_metro
    render_metro.publish()
    PAGES.extend(render_metro.url(edition) for edition in render_metro.pages)
    import render_walk
    PAGES.extend(render_walk.publish())
    import render_tokyo
    PAGES.extend(render_tokyo.publish())
    import render_lisboa
    PAGES.extend(render_lisboa.publish())
    import render_stay
    PAGES.extend(render_stay.publish())
    import render_gaeta
    PAGES.extend(render_gaeta.publish())
    PAGES.extend(decisions.publish(DOCS,BASE))
    PAGES.extend(notti.publish(DOCS,BASE))
    previews.publish(DOCS, BASE)
    studio_compare.publish()
    PAGES.append(BASE + "studio-or-room/")
    for asset in ("index.html", "zimmervergleich.pdf", "kassenplan.js", "unterricht.css"):
        if not (DOCS / "mietvergleich" / asset).is_file():
            raise FileNotFoundError(asset)
    PAGES.append(BASE + "mietvergleich/")
    PAGES.extend(fit.publish())
    PAGES.extend(tokyo_lines.publish())
    PAGES.extend(semester_gaps.publish())
    PAGES.extend(term_budget.publish())
    PAGES.extend(italy_stays.publish())
    PAGES.extend(erasmus.publish())
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap.extend(f"<url><loc>{esc(url)}</loc></url>" for url in PAGES)
    sitemap.append("</urlset>")
    (DOCS / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    (DOCS / ".nojekyll").touch()
    from rent_deposit import build as deposits
    from rent_deposit.attach import attach
    deposits.build()
    attach()
    from campus_lines.build import publish as publish_lines
    from campus_lines.attach import attach as attach_lines
    comparison_pages = publish_lines()
    attach_lines()
    from library.build import publish as publish_library
    from library.attach import attach as attach_library
    library_pages = publish_library()
    attach_library()
    from exam_dates.build import publish as publish_dates
    from exam_dates.attach import attach as attach_dates
    date_pages = publish_dates()
    attach_dates()
    from minimum_stay.build import publish as publish_lengths
    from minimum_stay.attach import attach as attach_lengths
    length_pages = publish_lengths()
    attach_lengths()
    from metro_search.subscription import attach as attach_metro_articles
    attach_metro_articles()
    from first_pay.build import build as build_first_pay
    from first_pay.attach import attach as attach_first_pay
    build_first_pay()
    first_pay = attach_first_pay()
    from room_message.build import publish as publish_room
    from room_message.attach import attach as attach_room
    publish_room()
    room_messages = attach_room()
    from fle_logement.attach import attach as attach_fle
    fr_activities = attach_fle()
    from ad_japanese.build import publish as publish_japanese_lesson
    japanese_lesson = publish_japanese_lesson()
    from japan_rent.build import build as build_japan
    from japan_rent.attach import attach as attach_japan
    build_japan()
    japan_studies = attach_japan()
    from campus_rooms.build import build as build_campus
    from campus_rooms.attach import attach as attach_campus
    build_campus()
    campus_rents = attach_campus()
    from semester_lab.build import build as build_lesson
    from semester_lab.attach import attach as attach_lesson
    build_lesson()
    new_lessons = attach_lesson()
    from key_audio.build import build as build_listening
    from key_audio.attach import attach as attach_listening
    build_listening()
    listening_lesson = attach_listening()
    from lower_rent.build import build as build_pairs
    from lower_rent.attach import attach as attach_pairs
    build_pairs()
    comparisons = attach_pairs()
    from room_board.build import build as build_board
    from room_board.attach import attach as attach_board
    build_board()
    board_pages = attach_board()
    from calendar_dates.build import build as build_lease_dates
    from calendar_dates.attach import attach as attach_lease_dates
    build_lease_dates()
    lease_dates = attach_lease_dates()
    from waseda_exchange.build import build as build_waseda
    from waseda_exchange.attach import attach as attach_waseda
    build_waseda()
    waseda_pages = attach_waseda()
    from budget_steps.build import build as build_steps
    from budget_steps.attach import attach as attach_steps
    build_steps()
    price_step_pages=attach_steps()
    from subscriptions.atom import publish as publish_feeds
    from research_index.build import attach as attach_directory
    publish_feeds()
    attach_directory()
    from revisions.sitemap import apply as apply_reviewed_dates
    apply_reviewed_dates()
    total = len(PAGES) + len(deposits.PROFILES) + len(comparison_pages) + len(library_pages) + len(date_pages) + len(length_pages) + len(first_pay) + len(room_messages) + len(fr_activities) + len(japanese_lesson) + len(japan_studies) + len(campus_rents) + len(new_lessons) + len(listening_lesson) + len(comparisons) + len(board_pages) + len(lease_dates) + len(waseda_pages) + len(price_step_pages)
    print(f"Wrote {total} HTML pages and sitemap.xml.")
