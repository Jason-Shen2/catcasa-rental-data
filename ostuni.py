"""Render one multilingual Ostuni price example from twelve verified rent rows."""
import csv
import json
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / "docs" / "ostuni"
SLUG = "ostuni-affitto-annuale"
DAY = "2026-12-18"
SOURCES = {
    "city": "https://catcasa.io/it/ostuni",
    "listing": "https://catcasa.io/it/listings/spacest-171952",
    "spacest": "https://spacest.com/rent-listing/171952",
    "coast": "https://www.comune.ostuni.br.it/vivere-il-comune/luoghi/villanova/",
    "operator": "https://www.stpbrindisi.it/index.php/ostuni",
    "line1": "https://www.stpbrindisi.it/index.php/ostuni/1067-corse-scolastiche-2"
}
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
METHOD = "https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/docs/ostuni"
LINKS = [SOURCES[k] for k in ["city", "listing", "spacest", "coast", "line1"]] + ["ostuni/canoni-2027.csv", METHOD]


def unique(pairs):
    data = dict(pairs)
    if len(pairs) != len(data):
        raise ValueError("Duplicate copy key")
    return data


COPY = json.loads((ROOT / "ostuni_copy.json").read_text(encoding="utf-8"), object_pairs_hook=unique)
IT = COPY["it"]
NOTE = dict(slug=SLUG, lang="it", place="Ostuni", topic="Canoni e deposito",
            title=IT["heading"], intro=IT["intro"], limit=IT["scope"], updated="2026-12-18T17:24:00Z")


def verify():
    with (FOLDER / "canoni-2027.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 12
    for i, row in enumerate(rows, 1):
        assert row["checked_utc"] == DAY and row["month"] == f"2027-{i:02}"
        assert row["base_eur"] == "2070"
        assert int(row["rent_eur"]) == (5000 if i == 6 else 2070)
        assert int(row["rent_eur"]) - int(row["base_eur"]) == int(row["difference_eur"])
    amounts = [int(row["rent_eur"]) for row in rows]
    assert sum(amounts) == 27770 and sum(amounts) + 67 == 27837
    assert sum(int(r["difference_eur"]) for r in rows) == 2930
    assert set(COPY) == {"it", "en", "zh"}
    for v in COPY.values():
        assert v.keys() == IT.keys() and all(v.values())
        assert len(v["months"].split()) == len(v["minical"].split()) == 12
        assert len(v["links"]) == len(LINKS)
    return amounts


def label(key, tag="span", attrs=""):
    return f'<{tag} data-o="{key}"{attrs}>{escape(IT[key])}</{tag}>'


def field(key, caption, amount):
    return (f'<label for="o-{key}">{label(caption)}'
            f'<input id="o-{key}" type="text" inputmode="decimal" value="{amount}" '
            'pattern="[0-9]{1,5}([.,][0-9]{1,2})?" autocomplete="off" spellcheck="false" '
            'required aria-describedby="o-err"></label>')


def info(caption, key, value):
    return f'<div><dt>{label(caption)}</dt><dd id="o-{key}">{value}</dd></div>'


def render(page, as_json, org):
    rents = verify()
    languages = "".join(f'<option lang="{k}" value="{k}">{v["lang"]}</option>' for k, v in COPY.items())
    bars, options = [], []
    for i, value in enumerate(rents):
        long_name = IT["months"].split()[i]
        short = IT["minical"].split()[i]
        selected = " selected" if i == 5 else ""
        money = f'{value:,}'.replace(",", ".") + " €"
        options.append(f'<option value="{i}"{selected}>{long_name}</option>')
        state = "true" if i == 5 else "false"
        flag = "o-over" if value > 2070 else ""
        bars.append(f'<button type="button" class="{flag}" data-month="{i}" aria-label="{long_name}, {money}" '
                    f'aria-pressed="{state}" title="{long_name} · {money}" disabled>'
                    f'<i aria-hidden="true" style="--bar:{100*value/max(rents):.3f}%"></i><span>{short}</span></button>')
    sources = "".join(f'<li><a data-source="{i}" href="{url}">{escape(text)}</a></li>'
                      for i, (text, url) in enumerate(zip(IT["links"], LINKS)))
    stories = "".join(f'<section>{label(k,"h3")}{label(v,"p")}</section>' for k, v in zip("abc", "pqr"))
    data = as_json({"rents": rents, "reference": 2070, "deposit": 5000, "extra": 67, "copy": COPY})
    body = f"""<article id="annual" lang="it">
<header>
<div class="o-line"><p class="kicker">{label('region','strong')}<time data-o="date" datetime="{DAY}">{IT['date']}</time></p>
<label hidden id="o-langlabel"><span class="o-sr" data-o="langlabel">{IT['langlabel']}</span><select id="o-lang">{languages}</select></label></div>
{label('heading','h1')}
{label('intro','p',' class="lede"')}
</header>
<div id="o-sheet">
<section class="o-set">
<div class="o-line"><h2 data-o="cal">{IT['cal']}</h2><strong id="o-mode">{IT['example']}</strong></div>
<div id="o-plot" role="group" aria-label="{IT['cal']}">{''.join(bars)}</div>
<div class="o-key">{label('regular')}{label('higher')}</div>
<noscript><p>{IT["noscript"]}</p></noscript>
<div id="o-controls" hidden>
<a id="o-short" href="#o-live"><span data-o="total">{IT['total']}</span><b>27.770 €</b></a>
<p id="o-action" data-o="act">{IT['act']}</p>
<div class="o-two">
<label for="o-month">{label('monthly')}<select id="o-month">{''.join(options)}</select></label>
{field('edit','selected',5000)}
</div>
<div class="o-two o-baseline">{field('base','base',2070)}<button id="o-equal" data-o="apply" type="button">{IT["apply"]}</button></div>
<div class="o-two">{field('extra','extra',0)}{field('bond','deposit',5000)}</div>
<button type="button" class="o-link" id="o-add">{IT["add"]}</button>
<p class="o-fine" data-o="hint">{escape(IT["hint"])}</p>
<p role="alert" id="o-err" hidden>{escape(IT["error"])}</p>
</div></section>
<section class="o-receipt">
<h2 data-o="sum">{IT["sum"]}</h2>
<div id="o-live" aria-atomic="true" aria-live="polite">
<div id="o-results">
<strong id="o-rents">27.770 €</strong>
<dl>
{info('mean','mean','2.314,17 €')}
{info('same','comp','24.840 €')}
{info('gap','gap','+2.930 €')}
{info('day','days','0 €')}
{info('total','pay','27.770 €')}
{info('bank','security','5.000 €')}
</dl>
</div>
{label("blocked","p"," hidden")}
</div>
{label('excluded','p',' class="o-fine"')}
<div class="o-tools" hidden><button id="o-save" type="button" data-o="save">{IT["save"]}</button>
<button id="o-reset" class="o-link" type="button" data-o="reset">{IT["reset"]}</button></div>
</section></div>
<div class="o-note">
<div>{label("note","h2")}{stories}</div>
<aside>
{label("aside","h3")}<blockquote data-o="ask">{escape(IT["ask"])}</blockquote>
{label("sources","h3")}<ul>{sources}</ul>
{label("more","h3")}
<ul><li><a id="o-gaeta" href="gaeta/">{label('comparison')}</a></li><li><a id="o-wb" href="workbook.html#rent-limit">{label('workbook')}</a></li></ul>
</aside>
</div>
{label("scope","p",' class="o-scope"')}
</article>
<script id="o-data" type="application/json">{data}</script>
<script src="ostuni/annuale.js" defer></script>"""
    url = BASE + SLUG + ".html"
    metadata = {
        "@type": "Article", "headline": NOTE["title"], "datePublished": DAY, "author": org,
        "mainEntityOfPage": url, "articleSection": NOTE["topic"], "citation": LINKS[:5],
        "isBasedOn": SOURCES["spacest"],
        "hasPart": {
            "@type": "Dataset", "name": "Ostuni · Dodici canoni mensili per una sola abitazione",
            "description": "Canoni di un singolo annuncio, differenza dal prezzo iniziale e mese di riferimento. Deposito e costi accessori esclusi.",
            "url": url + "#o-sheet", "datePublished": DAY, "creator": org, "temporalCoverage": "2027",
            "spatialCoverage": {"@type": "City", "name": "Ostuni", "containedInPlace": {"@type": "Country", "name": "Italy"}},
            "isBasedOn": SOURCES["spacest"], "isAccessibleForFree": True,
            "distribution": [{"@type": "DataDownload", "contentUrl": BASE + LINKS[5], "encodingFormat": "text/csv"}]
        }
    }
    page(SLUG + ".html", NOTE["title"], IT["intro"], body, "it", metadata)


if __name__ == "__main__":
    verify()
    print("Verified 12 months, both rent totals and three language sets.")
