"""Vimodrone and Milan. Full calendar months, two hypothetical housing offers."""
from pathlib import Path
from html import escape
from itertools import product
import json
import csv

ROOT = Path(__file__).resolve().parent
SLUG = "vimodrone-milano-m2"
FOLDER = "vimodrone"
STAMP = "2026-12-18"
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
COPY = json.loads((ROOT / "vimodrone_copy.json").read_text(encoding="utf8"))
NOTE = dict(COPY["it"], slug=SLUG, updated="2026-12-18T23:22:00Z")
SOURCES = [
    "https://www.atm.it/it/ViaggiaConNoi/Abbonamenti/Pagine/Tipologie.aspx",
    "https://nuovosistematariffario.atm.it/",
    "https://agenziatpl.it/servizi-tpl/sistema-tariffario-integrato",
    "https://www.atm.it/it/ViaggiaConNoi/Documents/ATM%20PER%20I%20GIOVANI.pdf#page=4",
    "https://www.atm.it/it/ViaggiaConNoi/Biglietti/Pagine/Tipologie.aspx",
    "https://www.atm.it/it/ViaggiaConNoi/Documents/Elenco%20Comuni%20STIBM.pdf#page=7"
]
TICKETS = ((3900,5000),(2200,3750),(2200,5000))
QUOTES = (82000,80000)
FILE = "monthly-passes.csv"


def compare(rents, months):
    n = sum(months)
    assert 1 <= n <= 12 and all(isinstance(m,int) and m >= 0 for m in months)
    assert len(months) == 3 and len(rents) == 2
    m, v = [sum(m * pair[i] for m,pair in zip(months,TICKETS)) for i in range(2)]
    a, b = rents
    premium = v - m
    needed = (premium + n - 1) // n
    total_a, total_b = a * n + m, b * n + v
    ceiling = a - needed
    return n, m, v, premium, needed, total_a, total_b, total_b - total_a, ceiling if ceiling >= 0 else ""


def export():
    dest = ROOT / "docs" / FOLDER / FILE
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("w", encoding="utf8",newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("standard_months both_reduced_months city_reduced_months milan_housing_cents_mo vimodrone_housing_cents_mo months milan_passes_cents vimodrone_passes_cents extra_passes_cents needed_discount_cents_mo milan_total_cents vimodrone_total_cents vimodrone_minus_milan_cents vimodrone_limit_cents_mo".split())
        for terms in sorted((x for x in product(range(13), repeat=3) if 1 <= sum(x) <= 12),key=lambda x:(sum(x),x)):
            w.writerow([*terms,*QUOTES,*compare(QUOTES,terms)])
    return dest


def money(k, cents):
    amount = f"{cents/100:,.2f}".removesuffix(".00")
    if k == "it":
        return amount.translate(str.maketrans(",.",".,")) + " €"
    return "€" + amount


def panel(k,t):
    def tr(key):
        return escape(t[key])
    fmt = lambda cents: money(k,cents)
    base = compare(QUOTES, (0,0,5))
    places = t["places"]
    tabs = "".join(f'<button type="button" data-example="{i}" aria-pressed="{str(i==2).lower()}" disabled>{escape(name)}</button>'
                   for i,name in enumerate(t["presets"]))
    inputs = "".join(f'<label>{name}<span><b aria-hidden="true">€</b><input id="vm-{k}-{i}" type="text" data-field="{i}" '
                     f'aria-describedby="vm-help-{k}" inputmode="decimal" value="{val//100}" maxlength="12" autocomplete="off" disabled></span></label>'
                     for i,(name,val) in enumerate(zip(t["labels"],QUOTES)))
    rows = ""
    cases = ""
    for i,(a,b) in enumerate(TICKETS):
        label=escape(t["tiers"][i])
        rows+=f"""<tr><th scope="row">{label}</th><td>{fmt(a)}</td><td>{fmt(b)}</td>
<td><input type="text" maxlength="2" aria-label="{tr('mm')} · {label}" data-field="{i+2}" aria-describedby="vm-terms-{k}" inputmode="numeric" value="{5 if i==2 else 0}" disabled autocomplete="off"></td></tr>"""
        cost = compare(QUOTES,tuple(5 if x==i else 0 for x in range(3)))[7]
        cases += f'<tr><th scope="row">{t["caseNames"][i]}</th><td>{fmt(b-a)}</td><td>{places[int(cost<0)]} · {fmt(abs(cost))}</td></tr>'
    vals=[(QUOTES[0]*5,QUOTES[1]*5),base[1:3],base[5:7]]
    result="".join(f'<tr><th scope="row">{name}</th><td data-val="a{i}">{fmt(a)}</td><td data-val="b{i}">{fmt(b)}</td></tr>'
                   for i,(name,(a,b)) in enumerate(zip(t["costs"],vals)))
    refs = "".join(f'<li><a href="{u}">{escape(v)}</a></li>' for u,v in zip(SOURCES,t["refs"]))
    copyable = "" if k=="it" else f'<p lang="it" class="vm-it">{escape(COPY["it"]["prompt"])}</p>'
    title=f'<h1>{tr("title")}</h1>' if k=="it" else f'<h2 class="vm-title">{tr("title")}</h2>'
    return f"""<article class="vm" id="{k}" lang="{tr('lang')}">
<header><div><p class="vm-by">{tr('kicker')} · {tr('date')}</p>{title}</div>
<div><p class="vm-lead">{tr('intro')}</p><p class="vm-fine">{tr('limit')}</p></div></header>
<ol class="vm-line" aria-label="M2 · Gessate" translate="no"><li>Milano</li><li>Cascina Gobba</li><li>Vimodrone</li><li>Cascina Burrona</li></ol>
<noscript><p>{tr("nojs")}</p></noscript>
<section class="vm-main">
<div class="vm-data">
<h2>{tr('fields')}</h2><p id="vm-help-{k}">{tr('fieldNote')}</p><div class="vm-rents">{inputs}</div>
<h2>{tr("calendar")}</h2><p id="vm-terms-{k}">{tr('calendarNote')}</p>
<table class="vm-terms"><thead><tr><th scope="col">{tr("type")}</th><th scope="col">{tr("city")}</th><th scope="col">{tr("zone")}</th><th scope="col">{tr("mm")}</th></tr></thead>
<tbody>{rows}</tbody></table>
<div class="vm-after"><button type="button" data-reset disabled>{tr("reset")}</button><span>{tr("private")}</span></div>
</div>
<div class="vm-demo">
<h3>{tr('guide')}</h3><div class="vm-pills">{tabs}</div>
<p data-scenario>{escape(t["examples"][2])}</p>
<div class="vm-result" aria-live="polite" aria-atomic="true">
<p class="vm-err" data-error hidden></p>
<div data-answer>
<p class="vm-period" data-period>{tr("outcome").format(n=5)}</p>
<div class="vm-saving"><span data-who>{tr("best").format(place=places[0])}</span><strong data-amount>{fmt(4000)}</strong></div>
<table class="vm-amounts"><caption>{tr('bill')}</caption><thead><tr><th scope="col">€</th><th scope="col">{places[0]}</th><th scope="col">{places[1]}</th></tr></thead>
<tbody>{result}</tbody></table>
<p class="vm-thresh" data-threshold>{tr('threshold')}</p><div class="vm-month"><strong data-limit>{fmt(79200)}</strong><span data-unit>{tr('monthly')}</span></div>
<p data-explain>{tr('premium').format(p=fmt(base[3]),t=fmt(base[4]))}</p><p data-round hidden>{tr("round")}</p>
</div></div></div></section>
<section class="vm-words">
<div><h2>{tr("why")}</h2><p>{tr("why1")}</p><p>{tr("why2")}</p>
<h2>{tr("age")}</h2><p>{tr("age1")}</p><p>{tr("age2")}</p></div>
<div><h2>{tr("table")}</h2><p class="vm-fine">{tr("tableNote")}</p>
<table class="vm-cases"><thead><tr>{''.join(f'<th scope="col">{escape(x)}</th>' for x in t['headers'])}</tr></thead><tbody>{cases}</tbody></table>
<h2>{tr("check")}</h2><blockquote>{tr("prompt")}</blockquote>{copyable}<p>{tr("check2")}</p>
</div></section>
<section class="vm-refs"><div><p class="vm-by">{tr("by")}</p><h2>{tr('math')}</h2><p>{tr('method')}</p>
<p><a class="primary" href="{FOLDER}/{FILE}" download>{tr('data')} ↓</a></p>
<p><a href="https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_vimodrone.cjs">{tr("code")}</a></p></div>
<div><ul>{refs}</ul>
<p>{tr('browse')} · <a href="https://catcasa.io/{k}/vimodrone">Vimodrone</a> · <a href="https://catcasa.io/{k}/milan">{places[0]}</a></p>
<p><a href="milan-room-comparison-calculator.html#{k}">{tr('compare')}</a> · <a href="milan-campus-budgets.html#{k}">{tr("more")}</a></p></div></section></article>"""


def publish(page,as_json,org):
    export()
    links="".join(f'<a data-lang="{k}" lang="{t["lang"]}" href="#{k}">{t["name"]}</a>' for k,t in COPY.items())
    html=f'<div class="vm-languages" role="group" aria-label="Lingua / Language / 语言">{links}</div>'
    small={}
    for k,t in COPY.items():
        assert set(t)==set(COPY["it"]) and len(t["refs"])==len(SOURCES)
        html+=panel(k,t)
        small[k]={x:t[x] for x in 'lang title examples premium high outcome outcomeOne places best tie badRent badMonths'.split()}
    html+=f'<script type="application/json" id="vm-text">{as_json(small)}</script><script src="{FOLDER}/tickets.js" defer></script>'
    schema={"@type":"Article","headline":NOTE["title"],"datePublished":STAMP,"dateModified":STAMP,"author":org,
            "citation":SOURCES,"inLanguage":[t["lang"] for t in COPY.values()],
            "about":[{"@type":"City","name":city,"containedInPlace":{"@type":"Country","name":"Italia"}} for city in ("Milano","Vimodrone")],
            "hasPart":{"@type":"DigitalDocument","name":"Milan and Vimodrone monthly housing and travel costs",
                       "encodingFormat":"text/csv","url":BASE+FOLDER+"/"+FILE}}
    page(SLUG+".html",NOTE["title"],NOTE["intro"],html,"it",schema)
