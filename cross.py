"""Generate the lookup and the readable appendices from 227 aggregate records."""
import json
from pathlib import Path
from html import escape as e
from verify_cross import LINES,CAMPUS,DATE,NEW,PRICES,METRO,verify
COPY=json.loads(Path(__file__).with_name("cross_copy.json").read_text(encoding="utf-8"))
EN=COPY["en"]
SLUG="milan-campus-after-metro"
STAMP="2026-12-18"
NOTE=dict(EN,slug=SLUG,updated=STAMP+"T21:01:00Z")
BASE="https://jason-shen2.github.io/catcasa-rental-data/"
LINKS=["metro/","data/line-sets.csv","milan-campus-map.html","methods.html",
       "https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_cross.py",
       "https://catcasa.io/en/guides/milan-metro-room-rents"]
DATA=["milan-cross/"+n for n in [NEW,PRICES,METRO]]
SOURCES=["data/campus-and-line.csv","metro/milan-filters.csv","metro/line-groups.csv"]
ORIGINAL=["https://catcasa.io/rental-data/"+n for n in [PRICES,METRO]]


def s(key):
    a,_,b=key.partition(".")
    value=EN[a] if not b else EN[a][int(b)]
    return f'<span data-tr="{key}">{e(value)}</span>'


def select(name,data,active):
    opts=''.join(f'<option value="{k}"{" selected" if k==active else ""}>{e(v)}</option>'for k,v in data.items())
    return f'<label>{s(name)}<select data-{name} disabled>{opts}</select></label>'


def downloads():
    return ''.join(f'<a download href="{p}">{s("downloads."+str(i))} <b>CSV ↓</b></a>'for i,p in enumerate(DATA))


def table(cases):
    rows=[]
    for code,name in CAMPUS.items():
        cells=[]
        for line in LINES:
            row=cases[(code,line)]
            size,both,extra=row[5],row[7],row[8]
            cls="none" if extra==0 else "all" if extra==size else "some"
            selected=' aria-current="true"' if (code,line)==("bocconi","M2") else ''
            label=f'{e(name)} + {line} · {extra} / {size}'
            cells.append(f'<td><a href="#en/{code}/{line}" class="cr-{cls}" data-code="{code}" data-route="{line}" data-in="{both}" data-size="{size}" data-line-n="{row[6]}" aria-label="{label}"{selected}>{extra}</a></td>')
        rows.append(f'<tr><th scope="row">{e(name)}</th><td>{size}</td>{"".join(cells)}</tr>')
    heads=''.join(f'<th scope="col">{k}</th>'for k in LINES)
    return f"""<table class="cr-grid"><caption>{s('matrix')}</caption><thead><tr><th scope="col">{s('scope')}</th><th scope="col">{s('count')}</th>{heads}</tr></thead><tbody>{''.join(rows)}</tbody></table>"""


def rent_table(rows):
    names={'room':'rooms','studio':'studios','apartment':'flats'}
    parts=[]
    for kind,key in names.items():
        data=[(r["area"],r["ads"],r["min_ask"]+'–'+r["max_ask"],r["median_ask"] or '—') for r in rows if r["listing_type"]==kind]
        body=''.join('<tr><th scope="row">'+e(a)+'</th><td>'+n+'</td><td>'+v+'</td><td>'+m+'</td></tr>'for a,n,v,m in data)
        heads=''.join(f'<th scope="col">{s(q)}</th>'for q in ['area','count','range','median'])
        parts.append(f'<table class="cr-rents" data-kind="{kind}"><caption>{s(key)}</caption><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table>')
    return ''.join(parts)


def line_table(rows):
    body=[]
    for r in rows:
        limit=r["ceiling_eur"]
        pair=r['line_a']+' + '+r['line_b']
        cells=''.join('<td>'+v+'</td>'for v in list(r.values())[4:])
        body.append(f'<tr><th scope="row">{s("unlimited")if limit=="all"else limit}</th><th scope="row">{pair}</th>{cells}</tr>')
    heads=''.join('<th scope="col">'+s(key)+'</th>'for key in ['cap']+['cols.'+str(i)for i in range(9)])
    return f"""<div class="cr-scroll" tabindex="0" role="region" aria-labelledby="cr-line-label">
<table class="cr-lines"><caption>{s('lineTitle')}</caption><thead><tr>{heads}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"""


def publish(page,as_json,org):
    samples,cases,rents,pairs=verify(emit=True)
    assert all(w.keys()==EN.keys()for w in COPY.values())
    tabs=''.join(f'<a href="#{k}" data-view="{k}" lang="{t["lang"]}" hreflang="{t["lang"]}">{t["name"]}</a>'for k,t in COPY.items())
    parts=''.join(f'<div><dt>{e(name.replace("{line}","M2"))}</dt><dd>{number}</dd></div>'for name,number in zip(EN["parts"],[9,7,2,38]))
    counts=[9,7,2,38]
    cells=''.join(f'<i data-kind="{i}"></i>' for i,n in enumerate(counts) for _ in range(n))
    legend=''.join(f'<span class="cr-{q}">{s(q)}</span>'for q in ["none","some","all"])
    sources=''.join(f'<li><a href="{link}" data-source="{i}">{s("sources."+str(i))}</a></li>'for i,link in enumerate(LINKS))
    original=' · '.join(f'<a href="{url}">{n}</a>' for url,n in zip(ORIGINAL,[PRICES,METRO]))
    body=f"""<div role="group" class="cr-lang" aria-label="Language">{tabs}</div>
<article class="cr-page" translate="no">
<header><p class="kicker"><strong>{s('place')}</strong><time datetime="{DATE}">{s("sample")}</time></p>
<h1>{s("title")}</h1><p class="lede">{s('intro')}</p>
<p class="cr-sub">{s('limit')}</p></header>
<div class="cr-files">{downloads()}</div>
<section class="cr-app" id="compare">
<div><h2>{s('pick')}</h2>
<div class="cr-select">{select("line",dict(zip(LINES,LINES)),"M2")}{select("campus",CAMPUS,"bocconi")}</div>
<p>{s("context")}</p><a href="#en/bocconi/M2" class="cr-here">{s("copied")} ↗</a></div>
<div class="cr-answer">
<div role="status" aria-atomic="true"><h3>Bocconi adds 2 after M2</h3><p class="cr-math">16 on M2 + 9 near Bocconi − 7 in both = 18 distinct IDs.</p></div>
<div class="cr-dots" aria-hidden="true">{cells}</div><dl>{parts}</dl>
<p class="cr-reverse">Start with Bocconi instead and M2 adds 9.</p></div>
</section>
<section class="cr-center"><h2>{s('table')}</h2><p>{s('key')}</p><div class="cr-legend">{legend}</div>{table(cases)}
<div class="cr-explain"><p>{s("cases")}</p><p>{s("explain")}</p><p>{s("note")}</p></div></section>
<section class="cr-appendix"><p class="kicker"><strong>{s("calc")}</strong>{s("dateFull")}</p>
<h2 id="rents">{s("rentTitle")}</h2>
<p>{s("rentNote")}</p>
<details class="cr-price" open><summary>{s("price")}</summary>{rent_table(rents)}</details>
<h2 id="lines">{s("lineTitle")}</h2><p>{s("lineNote")}</p>
<details class="cr-pairs"><summary id="cr-line-label">{s("lineMore")}</summary>{line_table(pairs)}</details></section>
<section class="cr-method" id="data"><h2>{s('from')}</h2><p>{s('why')}</p><p>{s('why2')}</p>
<div class="cr-files">{downloads()}</div><ul>{sources}</ul>
<p class="cr-sub">CatCasa · {original}</p></section>
</article><script type="application/json" id="cr-copy">{as_json(COPY)}</script><script defer src="milan-cross/read.js"></script>"""
    dataset={"@type":"Dataset","name":EN["downloads"][0]+" in Milan on 17 December 2026",
             "description":"Room-ad ID counts shared by a Milan campus search and a metro search. The 65 pairs give both directions of search, the union and the complement. No price ceiling.",
             "url":BASE+SLUG+'.html#compare',"creator":org,"datePublished":STAMP,"temporalCoverage":DATE,
             "spatialCoverage":{"@type":"Place","name":"Milan, Italy"},
             "isBasedOn":[BASE+name for name in SOURCES],
             "distribution":{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":BASE+DATA[0]}}
    schema={"@type":"Article","headline":NOTE["title"],"author":org,"datePublished":STAMP,"dateModified":STAMP,
            "inLanguage":[w['lang']for w in COPY.values()],"citation":ORIGINAL+[BASE+name for name in SOURCES],
            "about":dataset}
    page(SLUG+'.html',NOTE['title'],NOTE['intro'],body,'en',schema)
