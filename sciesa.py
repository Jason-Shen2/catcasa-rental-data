"""Three-language reading of small-sample medians near NABA and IED Sciesa."""
import json
from html import escape
from pathlib import Path

import check_median as calc

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "docs" / "data"
FOLDER, SLUG = "sciesa", "milan-naba-ied-sciesa"
STAMP = "2026-12-19"
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
COPY = json.loads((ROOT / "sciesa_copy.json").read_text(encoding="utf-8"))
NOTE = dict(COPY["zh"], slug=SLUG, updated=STAMP+"T00:23:00Z")
SCHOOLS = [
    ("NABA Milano", "Via Carlo Darwin 20", "https://www.naba.it/it/faq/proposta-accademica/campus-naba-sedi"),
    ("IED Sciesa", "Via Amatore Sciesa 4", "https://www.ied.it/milano")
]
LINKS = [
    FOLDER+"/"+calc.OUT, "data/asking-rents.csv", "data/budget-counts.csv", "data/campus-pairs.csv",
    "https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/check_median.py", "methods.html"
]
KEY = ("IED - Sciesa", "room")
DISPLAY = {
    "Cattolica - Milan":"Cattolica", "IED - Sciesa":"IED Sciesa", "Civica - Jazz and CEM":"Civica Jazz / CEM",
    "Civica - Villa Simonetta":"Civica Villa Simonetta", "University of Milan - Central":"Statale · Centrale",
    "Marangoni - Design":"Marangoni Design", "Polimi - Leonardo":"Polimi Leonardo"
}


def money(v, k):
    return str(v)+" €" if k=="it" else "€"+str(v)


def facts():
    rents = {(a["area"],a["unit"]):a for a in calc.read(DATA/"asking-rents.csv")
             if a["scope"]=="campus" and a["area"] in ("NABA Milan","IED - Sciesa")}
    for name in ["room","studio","apartment"]:
        p,q = [rents[a,name] for a in ["NABA Milan","IED - Sciesa"]]
        assert int(p["median"])-int(q["median"]) == (15 if name=="room" else 25)
        assert p["provider"]==q["provider"]=="Spacest" and p["date_utc"]==q["date_utc"]==calc.DATE
    pairs = {r["ceiling_eur"]:r for r in calc.read(DATA/"campus-pairs.csv")
             if (r["campus_a"],r["campus_b"])==("ied-sciesa","naba")}
    for cap, expected in [("all",(8,7)),("750",(2,3)),("800",(4,3)),("850",(4,4))]:
        r = pairs[cap]
        assert tuple(int(r[key]) for key in ("hits_a","hits_b","both","distinct_ids"))==(*expected,0,sum(expected))
    return rents


def groups(records):
    data = {}
    for _, area, unit, price, n, hits, _, med, *_ in records:
        group = data.setdefault((area,unit), {"area":DISPLAY.get(area,area),"unit":unit,"n":n,"median":med,"series":[]})
        assert group["n"]==n and group["median"]==med
        group["series"].append([price,hits])
    assert list(data[KEY]["series"])[7:9]==[[800,4],[850,4]]
    return [data[KEY]]+[g for a,g in data.items() if a!=KEY]


def section(k,t,rows,table):
    def tx(name):
        return escape(t[name])
    def euros(x):
        return money(x,k)
    def label(g):
        return escape(g["area"]+" · "+t["types"][g["unit"]])
    def option(value,text,selected):
        flag=" selected" if selected else ""
        return f'<option value="{value}"{flag}>{text}</option>'
    def cell(area,unit):
        r=table[area,unit]
        count=tx("count").format(n=r["ads"])
        return f'<td><b>{euros(r["median"])}</b><span>{count}</span><span>{r["minimum"]}–{r["maximum"]}</span></td>'
    heading=tx("title").replace("IED Sciesa","IED Sciesa")
    if k=="zh":
        heading=heading.replace("少一条挂牌会怎样？",'<span class="si-tail">少一条挂牌会怎样？</span>')
    columns="".join(f'<th scope="col">{escape(v)}</th>' for v in t["tableHead"])
    matrix="".join(f'<tr><th scope="row">{escape(v)}</th>{cell("NABA Milan",u)}{cell("IED - Sciesa",u)}</tr>' for u,v in t["types"].items())
    addresses="".join(f'<li><a href="{site}">{name}</a><span>{address}</span></li>' for name,address,site in SCHOOLS)
    sources="".join(f'<li><a href="{u}">{escape(word)}</a></li>' for u,word in zip(LINKS,t["sources"]))
    options="".join(option(i,label(g),i==0) for i,g in enumerate(rows))
    budgets="".join(option(v,euros(v),v==850) for v,_ in rows[0]["series"])
    examples="".join(f'<li><a href="#{k}/{i}/{v}" data-example><span>{label(g)}</span><b>{euros(v)} ↗</b></a></li>'
                     for i,g in enumerate(rows) for v,count in g["series"] if count*2==g["n"])
    cases=tx("cases").format(a=4,n=8)
    facts=tx("ads").format(n=8,m=euros(835),k=4,h=4)
    left=tx("remaining").format(left=7,rank=4)
    return f"""<article class="si" id="{k}" lang="{t['lang']}">
<header><div><div class="si-tag">{tx("series")}</div><h1>{heading}</h1>
<p class="lede">{tx("intro")}</p><p class="si-small">{tx("kicker")} · <time datetime="{STAMP}">{tx("date")}</time></p></div>
<figure class="si-front"><h2>{tx("chartTitle")}</h2>
<div class="si-band" aria-hidden="true"><div><b>{tx("bandLow")}</b><div>{'<i></i>'*4}</div></div><div><b>{tx("bandHigh")}</b><div>{'<i></i>'*4}</div></div></div>
<figcaption><span class="si-access">{tx("bandLow")} · {tx("bandHigh")}. </span>{tx("caption")}</figcaption>
<div class="si-sides"><div><p>{tx("capLow")}</p><strong>&gt; {euros(850)}</strong><p>{tx("whyLow")}</p></div>
<div><p>{tx("capHigh")}</p><strong>≤ {euros(800)}</strong><p>{tx("whyHigh")}</p></div></div>
<p class="si-meaning">{tx("figMedian")}</p></figure></header>
<p class="si-note">{tx("hold")}</p>
<section class="si-types"><div><h2>{tx("snapshot")}</h2><p>{tx("methodA")}</p><p>{tx("methodB")}</p></div>
<div><table><caption>{tx("tableTitle")}</caption><thead><tr>{columns}</tr></thead><tbody>{matrix}</tbody></table></div></section>
<section class="si-test"><div><h2>{tx("titleTool")}</h2><p>{tx("tip")}</p>
<div class="si-inputs"><label>{tx("group")}<select data-area>{options}</select></label><label>{tx("budget")}<select data-cap>{budgets}</select></label>
<button type="button" data-reset>{tx("reset")} ↺</button></div></div>
<div class="si-report" role="status" aria-live="polite" aria-atomic="true">
<h3 data-answer>{escape(t["answers"][2])}</h3><p data-start>{facts}</p><p data-order>{left}</p>
<div class="si-track" aria-hidden="true"><div data-meter style="width:50%"></div></div>
<div class="si-summary"><p><span>{escape(t["labels"][0])}</span><b data-ok>{cases}</b></p>
<p><span>{escape(t["labels"][1])}</span><b data-high>{cases}</b></p></div></div></section>
<section class="si-change"><div><h2>{tx("change")}</h2><p>{tx("sixIntro")}</p>
<ul class="si-list">{examples}</ul></div>
<div><h2>{tx("basis")}</h2><p>{tx("proof")}</p><p>{tx("limits")}</p><p class="si-small">{tx("limit")}</p></div></section>
<section class="si-sources"><div><h2>{tx("visit")}</h2><p>{tx("travel")}</p>
<ul class="si-list">{addresses}</ul><p>{tx('live')} · <a href="https://catcasa.io/{k}/milan/near-naba">NABA</a> · <a href="https://catcasa.io/{k}/milan/near-ied-sciesa">IED Sciesa</a></p></div>
<div><h2>{tx("data")}</h2><ul class="si-download">{sources}</ul>
<p><a href="milan-campus-budgets.html#{k}">{tx("related")}</a></p>
<p class="si-small">{tx("stamp")}</p></div></section></article>"""


def publish(page,as_json,org):
    records=calc.rows(DATA)
    out=ROOT/"docs"/FOLDER
    out.mkdir(exist_ok=True)
    calc.export(out/calc.OUT,records)
    data=groups(records)
    table=facts()
    language="".join(f'<a href="#{k}" data-si-lang="{k}" lang="{t["lang"]}">{t["name"]}</a>' for k,t in COPY.items())
    html=f'<div class="si-languages" role="group" aria-label="语言 / Lingua / Language">{language}</div>'
    small={}
    for k,t in COPY.items():
        assert set(t)==set(COPY["zh"]) and len(t["sources"])==len(LINKS)
        html+=section(k,t,data,table)
        small[k]={field:t[field] for field in ("lang","ads","remaining","answers","cases","title","nav","date","intro")}
    config=as_json({"groups":data,"labels":small})
    html+=f'<script type="application/json" id="si-config">{config}</script><script src="sciesa/median.js" defer></script>'
    meta={"@type":"Article","headline":NOTE["title"],"datePublished":STAMP,"dateModified":STAMP,"author":org,
          "inLanguage":[t["lang"] for t in COPY.values()],
          "about":{"@type":"City","name":"Milano","containedInPlace":{"@type":"Country","name":"Italia"}},
          "citation":[BASE+path for path in LINKS[1:4]]+[s for _,_,s in SCHOOLS],
          "hasPart":{"@type":"DigitalDocument","name":"Milan campus rent medians after one ad is omitted",
                     "encodingFormat":"text/csv","url":BASE+LINKS[0]}}
    page(SLUG+".html",NOTE["title"],NOTE["intro"],html,NOTE["lang"],meta)
