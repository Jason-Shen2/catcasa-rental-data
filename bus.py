"""Family budgets in Ostuni. No passenger or housing records are needed."""
from pathlib import Path
from html import escape
import csv
import json
from reading_links import reading_link

ROOT = Path(__file__).resolve().parent
COPY = json.loads((ROOT / "bus_copy.json").read_text(encoding="utf-8"))
STAMP = "2026-12-18"
SLUG = "ostuni-villanova-autobus-famiglie"
NOTE = dict(COPY["it"], slug=SLUG, updated="2026-12-18T21:36:00Z")
FOLDER = "ostuni-linea-1"
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
CODE = "https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_bus.cjs"
REFERENCES = [
    "https://www.stpbrindisi.it/index.php/ostuni/1067-corse-scolastiche-2",
    "https://www.stpbrindisi.it/images/pdf/linee-orari/urbano/ostuni/Linea%201.pdf",
    "https://www.stpbrindisi.it/index.php/linee-e-orari/deviazioni-novita-servizio",
    "https://www.stpbrindisi.it/images/pdf/regolamento-di-viaggio/REGOLAMENTO-DI-VIAGGIO-2026.pdf",
    "https://www.stpbrindisi.it/index.php/biglietti-e-abbonamenti/tariffe",
    "https://www.stpbrindisi.it/images/pdf/tariffe/2015-09/Tariffario_Urbano_Ostuni_ultimate_stampa.pdf",
    "https://www.stpbrindisi.it/images/pdf/tariffe/2015-09/Tariffario_A_Bordo_ultimate__stampa.pdf",
    "https://www.comune.ostuni.br.it/vivere-il-comune/luoghi/villanova/"
]
KEYS = ["town", "coast", "riders", "days", "extra", "fare", "walk", "margin"]
EXAMPLE = ["690", "716", "2", "4", "0", "", "14", "10"]


def export():
    rows = []
    for riders in range(1, 7):
        for days in range(15):
            for extra in range(days + 1):
                count = 2 * riders * (days + extra)
                for fare in (110, 130, 200):
                    cost = count * fare
                    cap = 2600 // count if count else ""
                    rows.append([riders, days, extra, count, fare, 69000, 71600, cost,
                                 69000 + cost, cost - 2600, cap])
    assert len(rows) == 2160
    assert [r[-2] for r in rows if r[:3] == [2, 4, 0]] == [-840, -520, 600]
    with (ROOT/"docs"/FOLDER/"esempi.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("paying_riders days second_outing_days tickets fare_cents lodging_a_cents lodging_b_cents bus_cents total_a_cents a_minus_b_cents cap_cents".split())
        writer.writerows(rows)


def view(k, t):
    def tr(key):
        return escape(t[key])

    def euro(cents):
        s = f"{cents/100:.2f}"
        return s.replace(".", ",") + " €" if k == "it" else "€" + s

    fields = []
    for i, key in enumerate(KEYS):
        mode = "decimal" if key in ("town", "coast", "fare") else "numeric"
        note = f' placeholder="{tr("optional")}"' if key == "fare" else " required"
        fields.append(f'<label>{escape(t["fields"][i])}<input type="text" inputmode="{mode}" '
                      f'data-key="{key}" value="{EXAMPLE[i]}" autocomplete="off" aria-describedby="bx-error-{k}"{note}></label>')
    buttons = "".join(f'<button type="button" data-plan="{b}">{tr(b)}</button>' for b in ("fewer","more","reset"))
    rows = []
    for i, price in enumerate((110, 130, 200, 0)):
        cost = price * 16
        diff = cost - 2600
        signer = "win" if diff < 0 else "lose"
        values = [euro(price), euro(cost), euro(cost + 69000), tr(signer).replace("{v}",euro(abs(diff)))]
        cells = []
        for j, value in enumerate(values):
            tag = "th" if j == 0 else "td"
            scope = ' scope="row"' if j == 0 else ""
            before = f'<small>{tr("your")}</small>' if i == 3 and j == 0 else ""
            cells.append(f'<{tag}{scope}>{before}<span data-amount>{value if i<3 else ""}</span></{tag}>')
        flag = " hidden" if i == 3 else ""
        rows.append(f'<tr data-price-row data-side="{signer}"{flag}>{"".join(cells)}</tr>')
    heads = lambda key: "".join(f'<th scope="col">{escape(h)}</th>' for h in t[key])
    timetable = ""
    for i, name in enumerate(t["days"]):
        dep, arr, walk = ("18:45", "19:25", "18:21") if i == 1 else ("19:20", "20:00", "18:56")
        timetable += f'<tr><th scope="row">{escape(name)}</th><td>{dep}</td><td>{arr}</td><td data-leave>{walk}</td></tr>'
    links = "".join(f'<li><a href="{escape(h)}">{escape(txt)}</a></li>' for h,txt in zip(REFERENCES,t["refs"]))
    return f"""<article lang="{t['lang']}" id="{k}" class="bx-page" data-bus-page="{k}">
<header>
<p class="kicker"><strong>{tr('place')}</strong><span>{tr('kicker')}</span><time datetime="{STAMP}">{tr('date')}</time></p>
<h1>{tr('title')}</h1><p class="bx-lead">{tr('intro')}</p>
<p class="bx-note">{tr('limit')}</p></header>
<noscript><p>{tr('noscript')}</p></noscript>
<section class="bx-grid">
<div class="bx-input"><h2>{tr('top')}</h2><p>{tr('inputs')}</p>
<div class="bx-fields">{''.join(fields[:6])}</div>
<div class="bx-actions">{buttons}</div><p class="bx-note">{tr('limitInput')}</p>
<p class="bx-error" role="alert" id="bx-error-{k}" hidden>{tr('error')}</p></div>
<div class="bx-output" aria-live="polite" aria-atomic="true">
<h2 id="bx-h-{k}">{tr('head')}</h2>
<div class="bx-values">
<dl><div><dt>{tr("ticket")}</dt><dd data-qty>16</dd></div>
<div><dt>{tr("cap")}</dt><dd data-cap>{euro(162)}</dd></div>
<div><dt>{tr("walk")}</dt><dd data-coast>{euro(71600)}</dd></div></dl>
<table aria-labelledby="bx-h-{k}"><thead><tr>{heads('cols')}</tr></thead><tbody>{''.join(rows)}</tbody></table>
<p class="bx-note">{tr('caption')}</p></div></div></section>
<section class="bx-grid bx-story">
<div><h2>{tr("how")}</h2><p>{tr("math")}</p>
<p>{tr("child")}</p><p>{tr("choice")}</p></div>
<div><h2 id="bx-when-{k}">{tr("departure")}</h2><p>{tr("when")}</p>
<div class="bx-fields">{''.join(fields[6:])}</div>
<table class="bx-schedule" aria-labelledby="bx-when-{k}" aria-live="polite">
<thead><tr>{heads('schedule')}</tr></thead><tbody>{timetable}</tbody></table>
<p class="bx-note">{tr('valid')}</p><p>{tr('local')}</p></div></section>
<section class="bx-grid bx-cite"><div><h2>{tr("sources")}</h2><ul>{links}</ul></div>
<div><a class="primary" download href="{FOLDER}/esempi.csv">{tr('download')} ↓</a>
<p>{tr('about')}</p><p><a href="{CODE}">{tr('code')}</a></p>
{reading_link("ostuni-"+k)}
<p><a href="ostuni-appartamenti-famiglie.html#{k}">{tr('car')} →</a></p></div></section>
</article>"""


def publish(page, as_json, org):
    export()
    tabs = ''.join(f'<a href="#{k}" hreflang="{t["lang"]}" lang="{t["lang"]}">{t["name"]}</a>'
                   for k,t in COPY.items())
    body = f'<div class="bx-languages" role="group" aria-label="Lingua" translate="no">{tabs}</div>'
    dictionary = {}
    for key, part in COPY.items():
        assert set(part) == set(COPY["it"]) and len(part["refs"]) == len(REFERENCES)
        assert len(part["fields"]) == 8 and len(part["schedule"]) == 4
        body += view(key, part)
        dictionary[key] = {k:part[k] for k in ["lang","title","over","noTrips","win","lose","equal"]}
    body += f'<script type="application/json" id="bus-copy">{as_json(dictionary)}</script>'
    body += f'<script defer src="{FOLDER}/budget.js"></script>'
    schema = {"@type":"Article", "headline":NOTE["title"], "author":org,
              "datePublished":STAMP, "dateModified":STAMP, "citation":REFERENCES,
              "inLanguage":[t["lang"] for t in COPY.values()],
              "about":{"@type":"City","name":"Ostuni","containedInPlace":{"@type":"Country","name":"Italia"}},
              "hasPart":{"@type":"DigitalDocument","name":NOTE["download"],"encodingFormat":"text/csv",
                         "url":BASE + FOLDER + "/esempi.csv"}}
    page(SLUG + ".html", NOTE["title"], NOTE["intro"], body,"it",schema)
