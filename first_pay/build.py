"""Render every number, assumption and worked schedule in the first HTML."""
from html import escape as h
import json
from .model import (
    HERE, OUT, BASE, SITE, REPO, TAGS, UNITS, ITEMS, DATA,
    address, language, part, example, money, comparison, VISITING, RTL, publication,
)

HOST_QUESTION = {
    "fa": ("de", "متن آلمانی برای مسئول اقامت",
           "Wann müssen die Kaution und die Reinigungsgebühr jeweils bei Ihnen eingehen? Ist die erste Miete separat fällig? Könnten Sie mir bitte die Beträge mit den jeweiligen Zahlungsterminen bestätigen?"),
    "ar": ("fr", "صيغة فرنسية لمراسلة السكن",
           "L’avance versée à la réservation a-t-elle bien été déduite du premier loyer ? Quel solde reste à payer ? Pourriez-vous me confirmer séparément le montant du dépôt de garantie et la date limite de chaque paiement ?"),
    "tr": ("de", "Yurt yönetimine Almanca mesaj",
           "Ist die Buchungsgebühr im Gesamtbetrag für den ersten Monat enthalten? Könnten Sie mir bitte für die Kaution und die Buchungsgebühr jeweils den Betrag und den Zahlungstermin nennen?"),
    "vi": ("ja", "Tin nhắn tiếng Nhật gửi công ty quản lý",
           "初回の請求に含まれる家賃は何月何日から何月何日までの分でしょうか。支払期限と、前払いした期間が終わった後の次回の家賃の引き落とし日も教えていただけますか。"),
}

NEXT = {
    'fa': ("https://catcasa.io/en/bonn", "en", "راهنمای اجارهٔ خصوصی در بن به انگلیسی"),
    'ar': ("https://catcasa.io/en/lyon", "en", "دليل الإيجار الخاص في ليون بالإنجليزية"),
    'tr': ("https://catcasa.io/en/vienna", "en", "Viyana’da özel kiralık konut rehberi (İngilizce)"),
    'vi': (SITE+"japan-rent/vi/", "vi", "So sánh giá khởi điểm ở 7 khu vực tại Nhật, ngoài Saitama"),
}

def local_link(k):
    if k not in NEXT:
        return ""
    url,lang,label = NEXT[k]
    return f'<a href="{url}" hreflang="{lang}">{h(label)} ↗</a>'

def message(k, t):
    if k not in HOST_QUESTION:
        return ""
    lang, label, msg = HOST_QUESTION[k]
    return f'''<h3>{h(label)}</h3><p id="translation" lang="{lang}" dir="ltr">{h(msg)}</p>
<div class="buttons"><button type="button" hidden id="copy-local" aria-describedby="translation">{t["copy"]} · {h(DATA[lang]["identity"][1])}</button><span id="copied-local" role="status" hidden>{t["copied"]}</span></div>'''

def markup(k):
    t = DATA[k]
    url = address(k)
    image = BASE + k + ".png"
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "WebPage", "url": url, "@id": url+"#page",
        "name": t["title"], "description": t["intro"], "inLanguage": language(k),
        "datePublished": publication(k)[:10],
        "image": {"@type":"ImageObject", "url":image,"width":1200,"height":630},
        "publisher": {"@type":"Organization","name":"CatCasa","url":"https://catcasa.io/"},
        "citation": t["href"],
        "mainEntity": {
            "@type":"WebApplication", "@id":url+"#tool",
            "name":t["title"], "url":url, "inLanguage":language(k),
            "description": t["intro"], "isAccessibleForFree":True,
            "applicationCategory":"UtilitiesApplication",
            "operatingSystem":"Any", "browserRequirements":"JavaScript",
            "author":{"@type":"Organization","name":"CatCasa","url":"https://catcasa.io/"}
        }
    }, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

def head(k):
    v = DATA[k]
    t = {name: h(text) for name,text in v.items() if isinstance(text,str)}
    url = address(k)
    alternates = "".join(f'<link rel="alternate" hreflang="{language(a)}" href="{address(a)}">\n' for a in TAGS)
    cdn = "../" if k != "en" else "./"
    image = BASE+k+".png"
    alt = h(v["case"]+" · "+v["peak"]+" "+money(k,example(k)["peak"])+" · "+v["late"]+" "+money(k,example(k)["late"]))
    direction = ' dir="rtl"' if k in RTL else ''
    subscription = ('' if k in VISITING else
        f'<link rel="alternate" type="application/atom+xml" href="{SITE}feeds/{k}.xml" title="{t["feed"]}">')
    return f'''<!doctype html>
<html lang="{language(k)}"{direction}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#143633">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{t["title"]} · CatCasa</title>
<meta name="description" content="{t["intro"]}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" hreflang="x-default" href="{BASE}">
{subscription}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa">
<meta property="og:type" content="article"><meta property="og:site_name" content="CatCasa">
<meta property="og:url" content="{url}"><meta property="og:locale" content="{v["identity"][2].replace('-','_')}">
<meta property="og:title" content="{t["title"]}"><meta property="og:description" content="{t["intro"]}">
<meta property="og:image" content="{image}"><meta property="og:image:alt" content="{alt}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t["title"]}">
<meta name="twitter:description" content="{t["intro"]}"><meta name="twitter:image" content="{image}">
<meta name="twitter:image:alt" content="{alt}">
<link rel="stylesheet" href="{cdn}calendar.css?v=2">
<script type="application/ld+json">{markup(k)}</script>
<script src="{cdn}calendar.js?v=2" defer></script>
</head>
'''

def controls(k, t):
    v = DATA[k]
    unit = v["identity"][3]
    options = ''.join('<option'+(' selected' if item==unit else '')+'>'+item+'</option>' for item in UNITS)
    groups = []
    def amount(name,num):
        return (f'<input id="{name}" type="text" inputmode="decimal" autocomplete="off"'
                f' aria-describedby="amount-rule" spellcheck="false" value="{num or ""}">')
    for a,b,title in [(0,6,"expense"), (6,len(ITEMS),"receipt")]:
        inputs = []
        for i in range(a,b):
            name = ITEMS[i]
            label = h(v["rows"][name])
            inputs.append(f'''<div class="entry">
<span id="{name}-text" class="label">{label}</span>
<label><span class="sr">{label} · {t["date"]}</span><input id="{name}-date" type="date" min="1000-01-01" max="2999-12-31" autocomplete="off" value="{v["dates"][i]}"></label>
<label><span class="sr">{label} · {t["amount"]}</span>{amount(name+'-value', v['amounts'][i+1])}</label>
</div>''')
        groups.append(f'''<fieldset class="{title}"><legend>{t[title]}</legend>
<div aria-hidden="true" class="entry heads"><span></span><span>{t["date"]}</span><span>{t["amount"]} </span></div>
{"".join(inputs)}
</fieldset>''')
    return f'''<section id="schedule" hidden aria-labelledby="edit-title" data-personal="{t['manual']}" data-sample="{t['sample']}" data-locale="{v["identity"][2]}" data-replace="{t['replace']}" data-warning="{t['warning']}" data-absent="{t['withheld']}">
<div class="eyebrow" id="editor-title">{t["sample"]}</div>
<h2 id="edit-title">{t["plan"]}</h2>
<div class="buttons"><button type="button" id="blank">{t["blank"]}</button><button type="button" id="restore">{t["reset"]}</button></div>
<p class="micro">{t["privacy"]}</p>
<div class="balance"><label>{t["currency"]}<select id="currency" autocomplete="off">{options}</select></label>
<label>{t["cash"]}{amount('cash',v['amounts'][0])}</label></div>
<p class="micro" id="amount-rule">{t["warning"]} {t["zero"]} {t["amountRule"]}</p>
{"".join(groups)}
<p class="micro">{t["funds"]}</p>
<div id="recap" class="recap">
<p>{t["peak"]} <strong id="compact-peak"></strong></p>
<p>{t["gap"]} <strong id="compact-gap"></strong></p>
</div>
<p id="invalid-inline" class="bad" hidden>{t["invalid"]}</p>
<a href="#summary" class="cta">{t["photo"]} · {t["table"]}</a>
</section>'''

def initial_rows(k, result):
    names = DATA[k]["rows"]
    html = []
    for date, entries, need in result["days"]:
        rows = []
        for key,amt in entries:
            out = key in ITEMS[:6]
            direction = 'debit' if out else 'receipt'
            signed = ('−' if out else '+')+money(k,amt)
            rows.append(f'<div class="{direction}"><span>{h(names[key])}</span><b>{signed}</b></div>')
        highlight = ' class="peak"' if date == result["when"] else ''
        html.append(f'<tr{highlight}><th scope="row">{date}</th><td>{"".join(rows)}</td><td>{money(k,need)}</td></tr>')
    return '\n'.join(html)

def results(k,t):
    r = example(k)
    def price(s):
        return f'<strong id="result-{s}">{money(k,r[s])}</strong>'
    pct = 100*r['peak']/r['late']
    return f'''<section id="summary" aria-labelledby="mode">
<div class="summary">
<h2 id="mode" class="eyebrow">{t['sample']}</h2>
<p id="error" role="alert" hidden>{t["invalid"]}</p>
<div id="results" aria-live="polite" aria-atomic="true">
<p>{t["peak"]}{price("peak")}<span class="when">{t["onDate"]} · <span id="when">{r["when"]}</span></span></p>
<div class="line" aria-hidden="true"><i id="peak-bar" style="width:{pct:.2f}%"></i></div>
<p>{t["late"]}{price("late")}</p>
<div class="line" aria-hidden="true"><i id="late-bar" style="width:100%"></i></div>
<div class="pair"><p>{t["before"]}{price("before")}</p><p>{t["gap"]}{price("gap")}</p></div>
</div>
</div>
<p class="fine">{t["rules"]}</p>
<p class="fine">{t["stress"]}</p>
<p class="fine">{t["notice"]}</p>
<p id="cash-print">{t["cash"]} · <span id="cash-label">{money(k,DATA[k]["amounts"][0])}</span></p>
<div class="buttons"><button type="button" id="print" hidden>{t["print"]}</button><a href="#daily">{t["table"]} ↓</a></div>
<noscript><p>{t["noscript"]} {t["cash"]} · {money(k,DATA[k]["amounts"][0])}</p></noscript>
</section>'''

def illustration():
    return '''<svg width="142" height="104" viewBox="0 0 142 104" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.5">
<g transform="rotate(-7 65 56)">
<rect x="17" y="16" width="93" height="72" rx="8" fill="#fffcf5"/>
<path d="M17 38h93M38 8v16M87 8v16" stroke-linecap="round"/>
<path d="M30 49h10m8 0h10m8 0h10m8 0h10M30 62h10m8 0h10m8 0h10M30 75h10m8 0h10m8 0h10" stroke-width="5"/>
<circle cx="53" cy="62" r="8" fill="#ffbc71"/>
</g>
<circle cx="105" cy="71" r="26" fill="#c5efdf"/>
<path d="m88 70 17-15 17 15m-30-2v16h10v-9h6v9h10V68" stroke-linejoin="round" stroke-linecap="round"/>
</svg>'''

def render(k):
    v = DATA[k]
    t = {key: h(text) for key,text in v.items() if isinstance(text,str)}
    def lang(a):
        active = ' aria-current="page"' if k==a else ''
        return f'<a href="{address(a)}" lang="{language(a)}" hreflang="{language(a)}"{active}>{h(DATA[a]["identity"][1])}</a>'
    library = SITE + "rent-library/" + ("" if k in VISITING else part(k))
    updates = SITE + ("studies.xml" if k in VISITING else f"feeds/{k}.xml")
    return head(k)+f'''<body>
<header><div class="bound top">
<a href="{SITE}" class="wordmark"><span aria-hidden="true">⌂</span> CatCasa</a>
<details><summary>{t["ui"]} · {v["identity"][1]}</summary>
<nav aria-label="{t["ui"]}">{"".join(lang(a) for a in TAGS)}</nav></details>
</div></header>
<main class="bound">
<div class="hero">
<div><p class="eyebrow">{t["brand"]}</p>
<h1>{t["h1"]}</h1>
<p>{t["intro"]}</p>
<div class="buttons"><a id="jump-to-edit" hidden class="cta" href="#schedule">{t["plan"]} ↓</a>
<a href="#example">{t["sample"]} ↓</a></div></div>
{illustration()}
</div>
<div id="tool" class="layout">
{controls(k,t)}
{results(k,t)}
</div>
<section id="daily" class="ruled">
<h2>{t["table"]}</h2>
<table aria-describedby="method">
<caption class="sr">{t["table"]}</caption>
<thead><tr><th scope="col">{t["date"]}</th><th scope="col">{t["event"]}</th><th scope="col">{t["need"]}</th></tr></thead>
<tbody id="events">{initial_rows(k,example(k))}</tbody>
</table>
<p id="method">{t["method"]}</p>
</section>
<div class="articles">
<article id="example">
<p class="eyebrow">{t["case"]}</p>
<h2>{t["headline"]}</h2>
<p>{t["walk"]}</p><p class="micro">{t["note"]}</p>
<h3>{t["school"]}</h3><p>{t["what"]}</p>
<a href="{t["href"]}" rel="noreferrer">{t["source"]} ↗</a>
</article>
<aside class="question">
<h2>{t["question"]}</h2><p id="question">{t["ask"]}</p>
<div class="buttons"><button type="button" hidden id="copy">{t["copy"]}</button><span id="copied" role="status" hidden>{t["copied"]}</span></div>
{message(k,t)}
</aside></div>
<section class="ruled end">
<h2>{t["how"]}</h2>
<p>{t["direction"]} {t["funds"]}</p>
<p>{t["rules"]} {t["stress"]}</p>
</section>
<nav class="ruled resources" aria-label="{t['more']}">
<h2>{t["more"]}</h2>
<a class="cta" href="{comparison(k)}">{t['guide']} ↗</a>{local_link(k)}
<a href="{library}">{t['other']} →</a></nav>
</main>
<footer><div class="bound">
<span>© CatCasa · <time datetime="{publication(k)[:10]}">{publication(k)[:10]}</time></span>
<a href="{updates}" type="application/atom+xml">{t['feed']}</a>
<a href="{REPO}">GitHub ↗</a>
</div></footer>
</body>
</html>'''

def build():
    for k in TAGS:
        parent = OUT/part(k)
        parent.mkdir(parents=True, exist_ok=True)
        (parent/'index.html').write_text(render(k)+'\n',encoding='utf-8')
    for name in ('calendar.css','calendar.js'):
        (OUT/name).write_bytes((HERE/name).read_bytes())

if __name__ == '__main__':
    build()
