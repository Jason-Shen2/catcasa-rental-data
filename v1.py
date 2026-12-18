"""A three-language comparison based on published TUA notices and invented prices."""
from html import escape as e
from pathlib import Path
import json
from verify_v1 import REGULAR, EVE, CHRISTMAS, TIMES, NIGHTS, clock, check, emit

ROOT = Path(__file__).parent
COPY = json.loads((ROOT / 'v1_copy.json').read_text(encoding='utf-8'))
SLUG = 'montesilvano-pescara-ultima-v1'
STAMP = '2026-12-18'
NOTE = dict(COPY['it'],slug=SLUG,updated='2026-12-18T20:19:00Z')
SOURCES = [REGULAR, EVE, CHRISTMAS, 'https://www.tuabruzzo.it/filovia-la-verde/percorsi/126-2.html', 'https://www.visitmontesilvano.it/mare-natura/?lang=it']
LOCALES = dict(it='Italiano',en='English',zh='中文')
LOCAL = dict(it='it/',en='en/',zh='zh/')
FILES = ['v1.csv','dec24-26.csv','README.md']


def picker(title, nums, selected, wrap=60):
    options = ''.join(f'<option value="{x}"{" selected" if x==selected else ""}>{x%wrap:02d}</option>'for x in nums)
    return f'<label><span>{e(title)}</span><select disabled>{options}</select></label>'


def money_input(title, value, kind='decimal'):
    return f'<label><span>{e(title)}</span><input disabled type="text" inputmode="{kind}" autocomplete="off" value="{value}"></label>'


def section(k):
    w = COPY[k]
    def s(field):
        return e(w[field])
    def para(name):
        return '<p>'+s(name)+'</p>'
    def opt(key):
        return '<button disabled type="button" data-key="'+key+'">'+s(key)+'</button>'
    rows = []
    for i, ((rule, end),n) in enumerate(zip(TIMES,NIGHTS)):
        left = end-1250
        state = 'past' if left < 0 else 'before'
        after = f'<small>{s("next")}</small>' if end>=1440 else ''
        hour = f'{clock(end)}{after}'
        tag = s('rides')+' · '+e(w['days'][i])+' · '+e(w['special'][i])
        rows.append(f"""<div class="v1-row" role="row" data-state="{state}" data-used="{'yes' if n else 'no'}">
<div role="rowheader">{e(w['days'][i])}<small>{e(w['special'][i])}</small></div>
<div role="cell" class="v1-clock">{hour}</div>
<div role="cell" class="v1-delta"><div class="v1-rail" aria-hidden="true" style="--end:{(end-1080)/6.6:.5f}%;--point:{170/6.6:.5f}%"><i></i></div>
<span class="v1-gap">{'+' if left>=0 else '−'}{abs(left)} min</span></div>
<div role="cell"><input disabled type="text" autocomplete="off" inputmode="numeric" aria-label="{tag}" value="{n}"></div></div>""")
    heads = ''.join('<span role="columnheader">'+s(f)+'</span>' for f in ('oper','times','gap','rides'))
    sources = SOURCES + ['https://catcasa.io/'+LOCAL[k]+'montesilvano']
    anchors = ''.join(f'<li><a href="{u}">{e(n)}</a></li>'for u,n in zip(sources,w['notices']))
    files = ' · '.join(f'<a href="montesilvano/{f}" download>{e(n)} ↓</a>'for f,n in zip(FILES,w['files']))
    marker = f'{SLUG}-{k}'
    return f"""<article id="{k}" class="v1-story" lang="{s("lang")}" translate="no" aria-labelledby="{marker}">
<header><div class="kicker"><strong>V1</strong><b>{s('line')}</b><time datetime="{STAMP}">{s("date")}</time></div>
<h1 id="{marker}">{s('title')}</h1><p class="v1-intro">{s('intro')}</p></header>
<section class="v1-brief"><h2>{s("sub")}</h2>{para("details")}<a href="{CHRISTMAS}">{s("source")} ↗</a></section>
<noscript><p>{s('nojs')}</p></noscript>
<section class="v1-app" aria-label="{s('sub')}">
<div class="v1-form"><h2>{s("set")}</h2>
<div class="v1-time">{picker(w['hour'],range(18,26),20,24)}{picker(w['minute'],range(60),40)}</div>
{money_input(w['walk'],10,"numeric")}
{money_input(w['saving'],42)}
{money_input(w['cost'],24)}
<p>{s("form")} {s("clockNote")}</p></div>
<div class="v1-matrix">
<div class="v1-arrival"><span>{s("arrival")}</span><b data-key="arrival">20:50</b></div>
<div role="table" aria-label="{s("times")}">
<div class="v1-head" role="row">{heads}</div>
{''.join(rows)}</div>
<p class="v1-note"><span class="v1-legend">{s("legend")} </span>{s("margin")}</p>
<div class="v1-presets">{opt('reset')}{opt('week')}</div>
<p class="v1-note">{s("hint")}</p></div>
<div data-key="error" class="v1-error" role="alert" hidden>{s("error")}</div>
<div data-key="results" class="v1-results" role="status" aria-live="polite" aria-atomic="true">
<div><span>{s('late')}</span><b data-key="late">2 / 3</b></div>
<div><span>{s('extra')}</span><b data-key="extra">48 €</b></div>
<div><span>{s('net')}</span><b data-key="net" data-sign="-1">{s('more')} 6 €</b></div>
</div>
<div class="v1-tools"><a class="v1-share" href="#{k}/1240-10-4200-2400-1-0-0-1-1" data-key="share">{s("copy")} ↗</a>
<span>{s('privacy')}</span></div></section>
<div class="v1-text"><section><h2>{s('check')}</h2>{para('local')}{para('beach')}<blockquote>{s('ask')}</blockquote></section>
<section><h2>{s('method')}</h2>{para('example')}{para('scope')}<p class="v1-meta">{s("limit")}</p></section></div>
<section class="v1-sources"><h2>{s('source')}</h2><ul>{anchors}</ul><p>{files}</p></section>
</article>"""


def publish(page, as_json, org):
    emit()
    check()
    assert list(LOCALES)==list(COPY)
    for w in COPY.values():
        assert set(w)==set(COPY['it'])
        assert len(w["days"])==len(w["special"])==5 and len(w["notices"])==6 and len(w["files"])==3
    tabs = ''.join(f'<a href="#{k}" hreflang="{COPY[k]["lang"]}" lang="{COPY[k]["lang"]}" data-lang="{k}">{n}</a>' for k,n in LOCALES.items())
    body = '<div class="v1-nav" translate="no" role="group" aria-label="Lingua">'+tabs+'</div>'
    body += ''.join(section(k) for k in LOCALES)
    messages = {k: {x:w[x]for x in ['lang','title','nav','next','less','more','equal','nos']} for k,w in COPY.items()}
    body += f'<script type="application/json" id="v1-words">{as_json(messages)}</script><script defer src="montesilvano/compare.js"></script>'
    schema = {"@type":"Article","headline":NOTE["title"],"author":org,"datePublished":STAMP,
              "dateModified":STAMP,"inLanguage":[t['lang'] for t in COPY.values()],
              "citation": SOURCES + ['https://catcasa.io/it/montesilvano'],
              "about":{"@type":"City","name":"Montesilvano","containedInPlace":{"@type":"Country","name":"Italia"}}}
    page(SLUG+'.html',NOTE['title'],NOTE['intro'],body,'it',schema)
