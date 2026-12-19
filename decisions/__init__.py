"""Build standalone multilingual worksheets using the published city aggregates."""
import csv
import json
from pathlib import Path
from html import escape

HERE = Path(__file__).resolve().parent
NAMES = {"en":"English","it":"Italiano","pt":"Português","zh":"中文","ja":"日本語"}
FILES = {code: ("index" if code == "en" else code) + ".html" for code in NAMES}
CITY_NAMES = ["Florence","Lisbon","Madrid","Milan","Padua","Porto","Rome","Valencia"]
SCENARIOS = ["alghero","lisboa","bills","tokyo"]


def load(key):
    return json.loads((HERE / (key+".json")).read_text(encoding="utf-8"))


def script(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def sample(docs):
    rows = {}
    with (docs / "data/budget-counts.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["ads"])
            if (r["scope"], r["currency"], r["unit"]) != ("city","EUR","room") or n < 8:
                continue
            assert r["date_utc"] == "2026-12-17"
            v = rows.setdefault(r["area"], dict(n=n,counts=[]))
            assert n == v["n"]
            v["counts"].append([int(r["monthly_ceiling"]),int(r["at_or_below"])])
    assert sorted(rows) == CITY_NAMES
    vals = []
    for name in CITY_NAMES:
        city = rows[name]
        city["counts"].sort()
        assert [m for m,n in city["counts"]] == [500,550,600,650,675,700,750,800,850,900]
        numbers = [n for m,n in city["counts"]]
        assert 0 <= numbers[0] and numbers == sorted(numbers) and numbers[-1] <= city["n"]
        vals.append(city)
    assert sum(x["n"] for x in vals)==181
    assert [sum(x["counts"][i][1] for x in vals) for i in (5,6,7)] == [113,128,154]
    return vals


def language(lang):
    return {"zh":"zh-Hans","pt":"pt-PT"}.get(lang,lang)


def references(lang):
    is_zh, is_it, is_ja = lang == "zh", lang == "it", lang == "ja"
    compare = {"zh":"Ucompare","it":"itcompare","ja":"Tcompare"}.get(lang,"encompare")
    return {
        "alghero":["Aterm","Awelcome","zhA" if is_zh else "itA" if is_it else "Aroom"],
        "lisboa":["zhLisb" if is_zh else "itLisb" if is_it else "Lbudget",
                  "zhLis" if is_zh else "itLis" if is_it else "Lpt"],
        "bills":["Udata","method",compare],
        "tokyo":[compare,"Tokzh" if is_zh else "Tokit" if is_it else "Tquote" if is_ja else "Token"]
    }


def build_section(t, lang, i, fields, source):
    name = SCENARIOS[i]
    doc = t[name]
    rules = fields[name]
    refs = references(lang)[name]
    assert len(refs)==len(doc["refs"]) and len(doc["fields"])==len(rules["ids"])
    links = "".join(f'<li><a href="{escape(source[ref])}">{escape(txt)} <span aria-hidden="true">↗</span></a></li>'
                    for ref,txt in zip(refs,doc["refs"]))
    inputs = []
    for j,(key,label) in enumerate(zip(rules["ids"],doc["fields"])):
        low = rules["mins"][j]
        high = rules["maxs"][j]
        val = rules["defs"][j]
        assert 0<=low<=val<=high
        unit = "" if key in ("bedrooms","months","nights") else ("€" if rules["currency"]=="EUR" else "¥")
        field_id = f"{name}-{key}"
        inputs.append(f"""<label for="{field_id}"><span>{escape(label)}</span>
<span class="box"><span aria-hidden="true">{unit}</span><input type="number" min="{low}" max="{high}" value="{val}" step="1" required autocomplete="off" aria-label="{escape(label)} {unit} ({low}–{high})" name="{key}" id="{field_id}" inputmode="numeric"></span>
<small>{low}–{high}</small></label>""")
    return f"""
<section id="{name}" class="case" aria-labelledby="{name}-heading">
<div class="case-title"><span class="ordinal" aria-hidden="true">0{i+1}</span>
<div><p class="place">{escape(doc["where"])}</p><h2 id="{name}-heading">{escape(doc["title"])}</h2></div></div>
<p class="intro">{escape(doc["intro"])}</p>
<div class="paper"><div class="interactive" hidden>
<div class="control"><div class="toolbar"><h3>{escape(t["form"])}</h3><button type="button" data-reset>{escape(t["clear"])} ↺</button></div>
<div class="fields">{''.join(inputs)}</div>
<p class="warn" role="alert" hidden>{escape(t["error"])}</p></div>
<div class="readout"><div class="answer" role="status" aria-live="polite" aria-atomic="true"></div>
<div class="actions"><button type="button" data-csv>{escape(t["csv"])} ↓</button><button type="button" data-share>{escape(t["share"])} ↗</button></div>
<label class="share" hidden>{escape(t["link"])}<input readonly type="text" spellcheck="false" autocomplete="off"></label></div></div>
<aside><p><b>{escape(t["sample"])}</b> {escape(doc["example"])}</p></aside></div>
<p class="note">{escape(doc["note"])}</p>
<ul aria-label="{escape(t["sources"])}" class="sources">{links}</ul>
<a class="up" href="#top">{escape(t["up"])} ↑</a>
</section>"""


def publish(docs, root):
    base = root + "rent-decisions/"
    folder = docs / "rent-decisions"
    folder.mkdir(exist_ok=True)
    fields = load("fields")
    source = load("sources")
    sample_data = sample(docs)
    src = lambda name: (HERE/name).read_text(encoding="utf-8").strip()
    urls = {k:base + (v if k!="en" else "") for k,v in FILES.items()}
    fragments = [f'<link rel="alternate" hreflang="{language(k)}" href="{url}">' for k,url in urls.items()]
    fragments.append(f'<link rel="alternate" hreflang="x-default" href="{base}">')
    alt = "\n".join(fragments)
    for lang, name in FILES.items():
        t = load(lang)
        url = urls[lang]
        schema = {"@context":"https://schema.org","@type":"WebApplication","name":t["title"],"url":url,
                  "applicationCategory":"EducationalApplication","operatingSystem":"Any","inLanguage":language(lang),
                  "description":t["lead"],"datePublished":"2026-12-19",
                  "author":{"@type":"Organization","name":"CatCasa","url":"https://catcasa.io/"},
                  "offers":{"@type":"Offer","price":"0","priceCurrency":"EUR"},
                  "citation":[source[key] for key in ["Aterm","Awelcome","Udata"]]}
        editions = ""
        for k,link in urls.items():
            tag = 'aria-current="page"' if k==lang else ''
            editions += f'<a data-lang="{k}" {tag} hreflang="{language(k)}" lang="{language(k)}" href="{link}">{NAMES[k]}</a>'
        jump = "".join(f'<a href="#{item}"><span>0{i+1}</span>{escape(t["short"][i])}</a>' for i,item in enumerate(SCENARIOS))
        sections = "".join(build_section(t,lang,i,fields,source) for i in range(4))
        config = dict(t=t,lang=lang,rules=fields,cities=sample_data,url=url,urls=urls)
        assert all("</script" not in src(f) for f in ["model.js","client.js"])
        content = f"""<!doctype html>
<html lang="{language(lang)}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(t["title"])} · CatCasa</title>
<meta name="description" content="{escape(t["lead"])}">
<meta name="referrer" content="no-referrer">
<link rel="canonical" href="{url}">
{alt}
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{escape(t["title"])}">
<meta property="og:description" content="{escape(t["lead"])}">
<script type="application/ld+json">{script(schema)}</script>
<style>{src("worksheet.css")}</style>
</head><body id="top"><div class="wrap">
<header><a class="brand" href="{root}"><span class="sign" aria-hidden="true"></span>CatCasa</a>
<nav class="langs" aria-label="{escape(t['language'])}">{editions}</nav></header>
<main>
<div class="cover"><div><p class="series">{escape(t["tag"])}</p>
<h1>{escape(t["heading"])}</h1>
<p class="deck">{escape(t["lead"])}</p></div>{src("facade.svg")}</div>
<nav class="jump" aria-label="{escape(t['jump'])}">{jump}</nav>
<div class="detail"><p>{escape(t["privacy"])}</p><a download="catcasa-{lang}.html" href="{url}">{escape(t["offline"])} ↓</a><button type="button" data-print hidden>{escape(t["print"])}</button></div>
<noscript>{escape(t["noscript"])}</noscript>
{sections}
</main><footer><strong>{escape(t["site"])}</strong> · <time datetime="2026-12-19">{escape(t["published"])}</time>
<p>{escape(t["about"])}</p><p>{escape(t["saveHelp"])}</p>
<a href="{root}#studies">{escape(t['home'])}</a>
<a href="{source['book']}">{escape(t['linkPdf'])}</a></footer></div>
<script>(function(){{"use strict";
{src('model.js')}
const config = {script(config)};
{src('client.js')}
}})();</script></body></html>"""
        (folder/name).write_text(content+"\n", encoding="utf-8")
    return list(urls.values())
