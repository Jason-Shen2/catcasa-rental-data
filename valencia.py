"""Valencia rent comparison. The dates come from observed provider schedules."""
from pathlib import Path
import json
from verify_valencia import DAYS, KINDS, check

COPY = json.loads(Path(__file__).with_name("valencia_copy.json").read_text(encoding="utf-8"))
SLUG = 'valencia-affitto-maggio'
STAMP = '2026-12-18'
NOTE = dict(COPY['it'], slug=SLUG, updated="2026-12-18T19:40:00Z")
NAMES = dict(it="Italiano", es="Español", en="English", zh="中文")
GUIDE = 'https://www.upv.es/entidades/OPII/infoweb/pi/info/1213255normalc.html'
PROVIDER = 'https://spacest.com/rent-listing/'
DATA = ['minimum', 'rent', 'moves']


def money(k, euros):
    raw = format(euros, ',')
    return raw.replace(',', '.') + ' €' if k in ('it', 'es') else '€' + raw


def day(k, n):
    if k == 'zh':
        return f'5 月 {n} 日'
    return f'{n} ' + COPY[k]['month']


def picker(k, which, values, selected):
    opts = ''.join(f'<option value="{n}"{" selected" if n == selected else ""}>{day(k,n)}</option>' for n in values)
    return f'<label>{COPY[k][which]}<select data-part="{which}">{opts}</select></label>'


def header(k, data):
    t = COPY[k]
    bars = []
    for index, kind in enumerate(KINDS):
        s, u = [data[kind][d]['rent'] for d in (15, 16)]
        points = ''.join(f'<div class="vd-row"><span>{t["hero"][j]}</span>'
                         f'<span class="vd-track"><i style="width:{a/40:.2f}%"></i></span>'
                         f'<b translate="no">{money(k,a)}</b></div>' for j, a in enumerate((s,u)))
        bars.append(f'<div class="vd-plot"><h2>{t[kind]}<small>{t["periods"][index]}</small></h2>{points}'
                    f'<p>{t["hero"][2]} <strong translate="no">{money(k,s-u)}</strong></p></div>')
    return f"""<header class="vd-head">
<p class="kicker"><strong>{t["place"]}</strong><time datetime="{STAMP}">{t["date"]}</time></p>
<h1>{t["title"]}</h1><p class="lede">{t["intro"]}</p></header>
<figure class="vd-summary">{"".join(bars)}<figcaption>{t["basis"]}</figcaption></figure>"""


def table(k, kind, data):
    t = COPY[k]
    th = ''.join(f'<th scope="col">{v}</th>' for v in t['col'][:4])
    rows = []
    for n in DAYS:
        row = data[kind][n]
        rows.append(f'<tr data-day="{n}"><th scope="row">{n}</th><td>{row["first"]}</td>'
                    f'<td>{money(k,row["may"])}</td><td>{money(k,row["rent"])}</td></tr>')
    return f'<table><caption>{t[kind]}</caption><thead><tr>{th}</tr></thead><tbody translate="no">{"".join(rows)}</tbody></table>'


def card(k, kind, i):
    t = COPY[k]
    return f"""<section class="vd-card" data-type="{kind}">
<h3>{t[kind]} <small>{t["periods"][i]}</small></h3>
<p>{t["tag"]}</p><strong class="vd-verdict"></strong>
<dl>
<div><dt class="vd-a"></dt><dd translate="no" class="vd-first"></dd></div>
<div><dt class="vd-b"></dt><dd translate="no" class="vd-second"></dd></div>
<div><dt>{t["extra"]}</dt><dd translate="no" class="vd-extra"></dd></div>
<div><dt>{t["limitLabel"]}</dt><dd translate="no" class="vd-limit"></dd></div>
</dl></section>"""


def edition(k, data):
    t = COPY[k]
    cc = 'en' if k == 'es' else k
    urls = [f'https://catcasa.io/{cc}/valencia', PROVIDER+'127512', PROVIDER+'188298',
            GUIDE, 'valencia-habitaciones.html']
    refs = ''.join(f'<li><a href="{u}">{text}</a></li>' for u,text in zip(urls,t['refs']))
    files = ''.join(f'<li><a download href="valencia-dates/{n}.csv">{name} · CSV</a></li>'
                    for n,name in zip(DATA,t['files']))
    controls = picker(k, 'from', DAYS[:-1], 15) + picker(k, 'to', DAYS[1:], 16)
    outputs = ''.join(card(k, kind, i) for i, kind in enumerate(KINDS))
    tables = ''.join(table(k, kind, data) for kind in KINDS)
    return f"""<article class="vd-edition" id="{k}" lang="{t["lang"]}" data-language="{t["language"]}">
{header(k,data)}
<section class="vd-kit" hidden>
<h2>{t["compare"]}</h2>
<p>{t["how"]}</p>
<div class="vd-fields">{controls}
<label>{t["night"]}<input aria-describedby="v-error-{k}" data-part="night" type="text" inputmode="decimal" autocomplete="off" value="80"></label>
</div>
<p class="vd-bad" id="v-error-{k}" role="alert" hidden>{t["empty"]}</p>
<div class="vd-answer" aria-live="polite" aria-atomic="true">
<p translate="no" class="vd-nights"></p><div class="vd-pair">{outputs}</div>
</div>
<p class="vd-fine">{t["legend"]}</p>
<div class="vd-ops"><a class="vd-share" href="#{k}">{t["share"]}</a><button type="button">{t["reset"]}</button></div>
<p class="vd-fine">{t["saved"]}</p>
</section>
<section class="vd-section">
<h2>{t["details"]}</h2><div class="vd-pair"><p>{t["text1"]}</p><p>{t["text2"]}</p></div>
<figure><div class="vd-pair">{tables}</div><figcaption>{t["col"][4]}</figcaption></figure>
</section>
<section class="vd-explain"><h2>{t["selection"]}</h2><div><p>{t["why"]}</p><p>{t["audit"]}</p></div></section>
<section class="vd-explain"><h2>{t["money"]}</h2><div><p>{t["cash"]}</p><p>{t["ask"]}</p>
<blockquote lang="es">Si entro el 15 de mayo y entrego las llaves el 30 de junio, ¿desde qué día se cobra la renta y cuál es el último día que se factura?</blockquote></div></section>
<section class="vd-explain"><h2>{t["sources"]}</h2><div><p>{t["meta"]}</p><ul>{refs}</ul>
<h3>{t["data"]}</h3><ul>{files}</ul></div></section></article>"""


def publish(page, as_json, org):
    data = check()
    assert list(COPY) == list(NAMES)
    assert all(set(t) == set(COPY['it']) for t in COPY.values())
    tabs = ''.join(f'<a href="#{k}" lang="{COPY[k]["lang"]}" hreflang="{COPY[k]["lang"]}" data-lang="{k}">{name}</a>'
                   for k, name in NAMES.items())
    words = {k: {v: t[v] for v in ('first','second','nights','result','lang','title','date','nav')} for k,t in COPY.items()}
    body = '<div class="vd-languages" aria-label="Lingua" role="group">'+tabs+'</div>'
    body += ''.join(edition(k, data) for k in NAMES)
    body += f'<script id="vd-config" type="application/json">{as_json(dict(words=words,data=data,days=DAYS))}</script>'
    body += '<script defer src="valencia-dates/compare.js"></script>'
    schema = {"@type":"Article","headline":NOTE["title"],"author":org,"datePublished":STAMP,
              "dateModified":STAMP,"inLanguage":[t['lang'] for t in COPY.values()],
              "citation":[PROVIDER+'127512',PROVIDER+'188298','https://catcasa.io/it/valencia',GUIDE],
              "about":{"@type":"City","name":"Valencia","containedInPlace":{"@type":"Country","name":"España"}}}
    page(SLUG+'.html', NOTE['title'], NOTE['intro'], body, 'it', schema)
