"""Build complete first responses even when interactivity is unavailable."""
from html import escape as h
import json
from subscriptions.atom import metadata, footer
from .model import (
    HERE, DOCS, OUT, SLUG, SITE, BASE, TAGS, KEYS, PRESETS, STAMP, DATA, LIMIT,
    part, address, iso, messages, build_message, guides, locale,
)

def js(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def header(k,d):
    url, image = address(k), BASE+k+'.png'
    title = d['title'] + ' | CatCasa'
    schema = {
        '@context':'https://schema.org', '@type':'WebPage', '@id':url+'#page',
        'name':d['title'], 'description':d['intro'], 'url':url, 'inLanguage':iso(k),
        'datePublished':STAMP[:10], 'publisher':{'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'},
        'citation':d['links']['ref'], 'image':{'@type':'ImageObject','url':image,'width':1200,'height':630},
        'mainEntity':{
            '@type':'WebApplication','@id':url+'#composer', 'url':url,
            'name':d['card'],'description':d['intro'],'isAccessibleForFree':True,
            'inLanguage':iso(k),'applicationCategory':'UtilitiesApplication','operatingSystem':'Any',
            'browserRequirements':'JavaScript',
            'author':{'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'},
        },
    }
    hreflang='\n'.join(f'<link rel="alternate" hreflang="{iso(t)}" href="{address(t)}">' for t in TAGS)
    return f'''<!doctype html>
<html lang="{iso(k)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title>
<meta name="description" content="{h(d['intro'])}">
<meta name="referrer" content="no-referrer">
<link rel="canonical" href="{url}">
{hreflang}
<link rel="alternate" hreflang="x-default" href="{BASE}">
{metadata(k)}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CatCasa">
<meta property="og:title" content="{h(d['title'])}">
<meta property="og:description" content="{h(d['intro'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{h(d['plan']+ ' · '+d['bed']+' 12 m² · '+d['home']+' 64 m²')}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{js(schema)}</script>
<link rel="stylesheet" href="{'../' if k!='en' else ''}room.css">
</head>'''

def plot(d):
    # One grid unit = 22 px per metre. The highlighted bedroom is 3 by 4 in an 8 by 8 home.
    return f'''<figure>
<svg aria-hidden="true" focusable="false" viewBox="0 0 208 208" width="208" height="208">
<defs><pattern id="grid" width="22" height="22" x="16" y="16" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#1b524c" opacity=".18" stroke-width="1"/></pattern></defs>
<rect x="16" y="16" width="176" height="176" fill="#e6e9dc"/>
<rect x="16" y="16" width="66" height="88" fill="#ffc481"/>
<rect x="16" y="16" width="176" height="176" fill="url(#grid)"/>
<g fill="none" stroke="#163f39" stroke-width="3" stroke-linecap="square">
 <path d="M95 192H16V16H192V192H119 M16 104H82V97 M82 74V16 M82 61H94 M116 61H149V16 M149 61H162 M183 61H192 M16 143H61V154 M61 176V192 M192 127H149V104"/>
 <path d="M82 74H59A23 23 0 0 0 82 97 M95 192V168A24 24 0 0 1 119 192 M162 61V40A21 21 0 0 1 183 61 M94 61V83A22 22 0 0 0 116 61 M61 176H83A22 22 0 0 0 61 154" stroke-width="1.1"/>
 <g stroke-width="1.25" fill="#fffaf0">
 <rect x="23" y="23" width="32" height="46" rx="2"/><rect x="29" y="27" width="20" height="9" rx="3"/>
 <path d="M23 41H55 M23 45H55"/><rect x="23" y="79" width="22" height="18" rx="1"/>
 <rect x="113" y="76" width="36" height="25" rx="4"/><rect x="120" y="68" width="22" height="7" rx="3"/><rect x="120" y="102" width="22" height="7" rx="3"/>
 <rect x="26" y="149" width="25" height="37" rx="10"/><rect x="94" y="24" width="42" height="18" rx="2"/>
 <rect x="153" y="137" width="29" height="48" rx="4"/><path d="M174 137V185 M153 161H174"/>
 </g>
</g>
<path stroke="#faf8f2" stroke-width="4" d="M31 16H60 M105 16H127 M192 75V103 M141 192H166"/>
<path stroke="#163f39" d="M31 16H60 M105 16H127 M192 75V103 M141 192H166"/>
</svg>
<figcaption><span class="caption-title">{h(d['plan'])}</span><b>{h(d['bed'])}</b><strong>12 m²</strong>
<b>{h(d['home'])}</b><strong>64 m²</strong></figcaption></figure>'''

def navigation(k,d):
    links=''.join(f'<a lang="{iso(t)}" hreflang="{iso(t)}" href="{address(t)}" data-ui="{t}">{h(DATA[t]["id"][1])}</a>' for t in TAGS if t!=k)
    return f'''<header><a class="logo" href="{SITE}"><svg aria-hidden="true" width="29" height="28" viewBox="0 0 29 28"><path d="M2 12 2 2 11 8 18 8 27 2 27 15Q27 26 14.5 26T2 15Z" stroke="currentColor" stroke-linejoin="round" stroke-width="2.6" fill="none"/><path d="M9 13v4m11-4v4" stroke="currentColor" stroke-width="2.7"/></svg> CatCasa</a>
<details class="langs"><summary>{h(d['uiLanguage'])} · {h(d['id'][1])}</summary><nav>{links}</nav></details></header>'''

def controls(k,d,target):
    destinations=[]
    for i,t in enumerate(TAGS):
        word=d['languages'][i]
        local=DATA[t]['id'][1]
        label=word if local.casefold()==word.casefold() else word+' · '+local
        destinations.append(f'<option value="{t}"{" selected" if target==t else ""}>{h(label)}</option>')
    buttons=''.join(f'<button type="button" data-pick="{n}" aria-pressed="{str(n==0).lower()}">{h(v)}</button>' for n,v in enumerate(d['presets']))
    items=''.join(f'<label><input type="checkbox" value="{x}"{" checked" if x in PRESETS[0] else ""}><span>{h(d["questions"][x][0])}</span></label>' for x in KEYS)
    return f'''<section id="options" hidden>
<a id="area" hidden></a>
<label class="lead" for="to">{h(d['destination'])}</label>
<select id="to" autocomplete="off">{''.join(destinations)}</select>
<details id="when"><summary>{h(d['dates'])}</summary>
<div class="dates"><label>{h(d['arrival'])}<input id="from" type="date" autocomplete="off" aria-describedby="problem"></label>
<label>{h(d['leaving'])}<input id="until" type="date" autocomplete="off" aria-describedby="problem"></label></div>
<button type="button" id="clear" class="link">{h(d['clearDates'])}</button>
<p role="alert" id="problem" hidden>{h(d['dateError'])}</p></details>
<fieldset aria-describedby="hint"><legend>{h(d['choice'])}</legend>
<p id="hint">{h(d['hint'])}</p>
<div class="tabs">{buttons}</div>
<div id="list">{items}</div>
<div class="tools"><output id="count" aria-live="polite">3 / {LIMIT}</output>
<a href="#draft" class="jump">{h(d['message'])} ↓</a>
<button type="button" id="restart" class="link">{h(d['reset'])}</button></div>
</fieldset>
</section>'''

def draft(k,d,target):
    return f'''<div id="draft" tabindex="-1">
<div class="paper">
<div class="byline"><h2>{h(d['message'])}</h2><span id="language" lang="{iso(target)}">{h(DATA[target]['id'][1])}</span></div>
<div id="out" lang="{iso(target)}" tabindex="0">{h(build_message(target))}</div>
<div class="actions" id="actions" hidden>
<button type="button" id="copy">{h(d['copy'])}</button>
<button type="button" id="print">{h(d['print'])}</button>
<span role="status" id="result"></span></div>
</div>
<details open id="meaning"><summary>{h(d['translation'])}</summary>
<div id="original">{h(build_message(k))}</div></details>
<p class="hint">{h(d['privacy'])}</p></div>'''

def transcript(k,d,target):
    questions=''.join(f'<div><dt>{h(d["questions"][x][1])}</dt><dd data-key="{x}" lang="{iso(target)}">{h(DATA[target]["questions"][x][1])}</dd></div>' for x in KEYS)
    a=d['links']
    return f'''<section id="reply">
<div><p class="eyebrow">{h(d['example'])}</p><h2>{h(d['situation'])}</h2><p class="small">{h(d['examNote'])}</p>
<a href="{a['ref']}" rel="external">{h(d['source'])} · {h(a['institution'])}</a></div>
<div><blockquote lang="{iso(target)}">{h(d['answer'])}</blockquote><p>{h(d['gloss'])}</p>
<p>{h(d['explain'])}</p>
<blockquote lang="{iso(target)}">{h(d['follow'])}</blockquote><p>{h(d['followGloss'])}</p></div>
</section>
<details id="phrases"><summary>{h(d['sheet'])}</summary><dl>{questions}</dl></details>
<div class="more"><a id="next-area" href="{a['guide']}">{h(d['guideLabel'])} ↗</a>
<a href="{a['compare']}">{h(d['compareLabel'])} ↗</a></div>'''

def practice_link(k):
    if k != 'fr':
        return ''
    return ('<p><a lang="fr" href="../../fle-logement/">S’entraîner en français avec une annonce à Lyon</a>'
            ' · Jeu de rôle A2–B1, fiche à imprimer et corrigé.</p>\n')

def build(k):
    d=DATA[k]
    target=d['links']['target']
    data=dict(page=k,target=target,limit=LIMIT,names={key:DATA[key]['id'][1] for key in TAGS},
              presets=PRESETS,lines=messages(),guide=locale(k)['guide'],areas=guides(k),labels={field:d[field] for field in ('copied','fallback')})
    return f'''{header(k,d)}
<body>{navigation(k,d)}
<main>
<div id="intro"><div><h1>{h(d['heading'])}</h1><p>{h(d['intro'])}</p></div>{plot(d)}</div>
<noscript><p>{h(d['noJS'])}</p></noscript>
<div id="composer">{controls(k,d,target)}{draft(k,d,target)}</div>
{transcript(k,d,target)}
{practice_link(k)}</main>
<footer><a href="{SITE}rent-library/{part(k)}">{h(d['library'])}</a>{footer(k)}<a href="https://catcasa.io/">CatCasa</a></footer>
<script type="application/json" id="phrases-data">{js(data)}</script>
<script defer src="{'../' if k!='en' else ''}room.js"></script></body></html>
'''

def publish():
    OUT.mkdir(exist_ok=True)
    for asset in ('room.css','room.js'):
        (OUT/asset).write_bytes((HERE/asset).read_bytes())
    for k in TAGS:
        path=OUT/part(k)
        path.mkdir(exist_ok=True)
        (path/'index.html').write_text(build(k), encoding='utf8')

if __name__=='__main__':
    publish()
