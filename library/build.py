"""Render the public library. Tables remain on their original hosts."""
from html import escape as e
import csv
import io
import json
from exam_dates.model import source_text as exam_copy
from subscriptions.atom import footer as feed_link, metadata as feed_metadata
from . import references
from .model import (HERE, REVISED, OUT, EDITIONS, DATA_LABELS, FIRST, GROUPS, SITE, URL,
                    DATE, SOURCE, STAMP, landing, language, canonical, path, atlas_lang, PUBLISHER, distance_edition,
                    create_row, atlas, format_num, file_catalog, source_catalog)

FALLBACK_NAMES = {'id':'Inggris','zh-hant':'简体中文','es':'inglés','pt':'inglês',
                  'ja':'英語','de':'Englisch','nl':'Engels','ko':'영어'}

def text(tag):
    return json.loads((HERE/'locales'/f'{tag}.json').read_bytes())

def as_json(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<','\\u003c')

def icon(name):
    shapes = {
        'mark':'M2 11 12 3l10 8M5 9v12h14V9M9 12h2v2H9zm5 0h1v2h-1zm-5 5h6',
        'down':'M12 3v13m-6-6 6 6 6-6M4 17v4h16v-4',
        'copy':'M8 8h12v13H8zM4 16V3h11',
        'link':'m9 15 6-6m-5-2 2-2a5 5 0 0 1 7 7l-2 2m-3 3-2 2a5 5 0 0 1-7-7l2-2',
        'book':'M12 6c-4-3-9-2-10-2v15c3-1 7-1 10 1 3-2 6-2 10-1V4c-3-1-7 0-10 2v14',
        'exit':'M5 19 18 6M6 6h12v12',
        'jump':'M12 3v18m-7-7 7 7 7-7'
    }
    return ('<svg width="20" height="20" aria-hidden="true" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{shapes[name]}"/></svg>')

def options(values, selected):
    return ''.join(f'<option value="{e(v)}"{" selected" if v == selected else ""}>{e(t)}</option>'
                   for v,t in values.items())

def alternatives(tag):
    return '\n'.join([f'<link rel="alternate" hreflang="{language(t)}" href="{canonical(t)}">'
                       for t in EDITIONS]+[f'<link rel="alternate" hreflang="x-default" href="{URL}">'])

def language_menu(tag):
    return ''.join(f'<a lang="{language(t)}" hreflang="{language(t)}" data-base="{canonical(t)}" '
                   f'href="{canonical(t)}"'+(' aria-current="page"' if tag==t else '')+
                   f'>{e(v[1])}</a>' for t,v in EDITIONS.items())

def publisher(tag,t):
    heading, note, about, help_label = map(e, t['publisher'])
    info = atlas_lang(tag)
    # The Chinese publisher page has an unprefixed canonical URL.
    about_path = '/about' if info == 'zh' else '/' + info + '/about'
    code = EDITIONS[tag][-1] if tag!='zh-hant' else 'zh'
    support = 'https://catcasa.io/support' + ('' if code=='zh' else '?lang='+code)
    return f'''<section class="credit" id="publisher" aria-labelledby="publisher-title">
<h2 id="publisher-title">{heading}</h2>
<p>{note}</p>
<p><a href="https://catcasa.io{about_path}" hreflang="{info}">{about}</a> · <a href="{support}" hreflang="{code}">{help_label}</a></p>
</section>'''

def metadata(tag,t):
    # The data descriptions use one permanent identifier per study, shared by all translations.
    here=canonical(tag)
    page_id=here+'#page'
    graph=[
      {'@type':'CollectionPage','@id':page_id,'url':here,'name':t['title'],
       'description':t['summary'],'inLanguage':language(tag),'datePublished':STAMP,'dateModified':REVISED,
       'mainEntity':{'@id':URL+'#catalog'},'image':here+'rent.png',
       'publisher':PUBLISHER},
      {'@type':'DataCatalog','@id':URL+'#catalog','url':URL,'name':t['browse'],'publisher':PUBLISHER,
       'dataset':source_catalog(tag)['dataset']}
    ]
    return as_json({'@context':'https://schema.org','@graph':graph})

def file_row(f, tag, t):
    name=e(f['url'].split('/')[-1])
    fields=''.join(f'<li><code>{e(s)}</code></li>' for s in f['columns'])
    return f'''<div class="file">
<div class="file-info"><a href="{e(f['url'])}" type="text/csv">{icon('down')}<span>{name}</span></a>
<span>{e(t['rows'])} · {format_num(tag,f['rows'])}</span></div>
<details><summary>{e(t['checksum'])}</summary>
<ul class="columns">{fields}</ul>
<p>SHA-256 · {format_num(tag,f['bytes'])} B</p><code>{f['sha256']}</code></details></div>'''

def study(key, tag, t):
    when, codes, topic, _, _ = DATA_LABELS[key]
    title, description = map(e,t['studies'][key])
    if key=='distance' and distance_edition(tag)!=tag:
        target=distance_edition(tag)
        title+=' · <span lang="'+language(target)+'">'+e(EDITIONS[target][1])+'</span>'
    files=GROUPS[key]
    regions=' · '.join(e(t['countries'][code]) for code in codes)
    content='\n'.join(file_row(f,tag,t) for f in files)
    return f'''<article id="{key}" data-topic="{topic}" data-countries="{' '.join(codes)}">
<div class="dates"><time datetime="{when}">{when}</time><span>{e(t[topic])}</span></div>
<div class="study"><p class="region">{regions}</p>
<h3><a href="{e(landing(key,tag))}">{title} {icon('exit')}</a></h3>
<p>{description}</p>{references.panel(key,tag,t)}</div>
<details class="files"><summary>{e(t['csv'])} · {len(files)}</summary>{content}</details>
</article>'''

def csv_file(r):
    # The values come from the fixed publication, never from the address bar.
    fields=tuple(r)
    assert all(v and v[0] not in '=+-@ \r\n\t' for v in r.values())
    out=io.StringIO(newline='')
    c=csv.writer(out)
    c.writerow(fields)
    c.writerow([r[k] for k in fields])
    return out.getvalue()

def reader_data(tag,t,rows):
    raw=[create_row(tag,r) for r in rows]
    values={'first':FIRST,'lang':tag,'page':canonical(tag),'source':landing('atlas',tag),
            'csv':SOURCE+'.csv','types':t['types'],'countries':t['countries'],
            'labels':{k:t[k] for k in ('quote','marketing','allTokyo','manual','copied','update','results','block')}}
    # Freeze a verbatim column set instead of converting localised amounts back to numbers.
    values['header']=csv_file(rows[0]).split('\r\n',1)[0]
    for r,v in zip(rows,raw):
        header,v['line'],tail=csv_file(r).split('\r\n')
        assert header==values['header'] and not tail
    values['data']=raw
    return values

def quote(row,t):
    return t['quote'].format(country=t['countries'][row['country']],area=row['label'],
                             unit=t['types'][row['unit']],n=row['count'],
                             lo=row['prices'][0],mid=row['prices'][1],hi=row['prices'][2])

def default_row(tag,values):
    a,u=EDITIONS[tag][2:4]
    return next(r for r in values['data'] if (r['area'],r['unit'])==(a,u))

def page(tag,rows):
    t=text(tag)
    def l(k):return e(t[k])
    iso=language(tag)
    here=canonical(tag)
    assets='../' if tag!='en' else './'
    d=reader_data(tag,t,rows)
    r=default_row(tag,d)
    c,a,u=r['country'],r['area'],r['unit']
    lo,mid,hi=r['prices']
    choices={v['area']:v['label'] for v in d['data'] if v['country']==c}
    units={v['unit']:t['types'][v['unit']] for v in d['data'] if v['area']==a}
    site_note=''
    if tag in FALLBACK_NAMES:
        site_note=f'<span class="sub">{e(t["unsupported"].format(lang=FALLBACK_NAMES[tag]))}</span>'
    filter_choices={'':t['anyCountry'],**t['countries']}
    topics={'':t['all'],**{k:t[k] for k in ('price','cash','transit')}}
    papers='\n'.join(study(key,tag,t) for key in GROUPS)
    return f'''<!doctype html>
<html lang="{iso}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{l('title')}</title>
<meta name="description" content="{l('summary')}">
<link rel="canonical" href="{here}">
{alternatives(tag)}
<link rel="alternate" type="application/ld+json" href="{URL}catalog.jsonld" title="{l('index')}">
{feed_metadata(tag)}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CatCasa">
<meta property="og:url" content="{here}">
<meta property="og:title" content="{l('title')}">
<meta property="og:description" content="{l('summary')}">
<meta property="og:image" content="{here}rent.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(quote(r,t))}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#faf9f4">
<link rel="stylesheet" href="{assets}library.css?v=2">
<script type="application/ld+json">{metadata(tag,t)}</script>
<script src="{assets}library.js?v=2" defer></script>
</head>
<body>
<a class="skip" href="#tables">{l('browseData')}</a>
<header><div class="wrap bar">
<a class="brand" href="{SITE}">{icon('mark')}CatCasa</a>
<a class="home" href="{SITE}">{l('research')}</a>
<a class="jump" href="#tables">{l('browseData')}{icon('jump')}</a>
<details class="language" id="languages"><summary aria-label="{l('language')} · {e(EDITIONS[tag][1])}">{e(EDITIONS[tag][1])}</summary>
<nav aria-label="{l('language')}">{language_menu(tag)}</nav></details>
</div></header>
<main class="wrap">
<div class="hero">
<div><div class="eyebrow">{icon('book')} {l('browse')}</div><h1>{l('headline')}</h1></div>
<p>{l('summary')}</p>
</div>
<noscript><p>{l('load')}</p></noscript>
<section class="reader" id="reader" aria-labelledby="selection">
<div class="finder">
<h2 id="selection">{l('select')}</h2>
<div id="picks" hidden>
<label for="country">{l('country')}</label><select id="country">{options(t['countries'],c)}</select>
<label for="area-select">{l('area')}</label><select id="area-select">{options(choices,a)}</select>
<label for="unit">{l('unit')}</label><select id="unit">{options(units,u)}</select>
<p class="sub">{l('switch')}</p>
</div>
<div class="go"><a href="{e(r['search'])}" id="listings"><span id="cta">{l('allTokyo' if c=='JP' else 'marketing')}</span> {icon('exit')}</a>
{site_note}</div>
</div>
<div class="result">
<div class="slab" aria-live="polite" aria-atomic="true">
<div class="slab-top"><span>{l('stat')}</span><time datetime="{DATE}">{DATE}</time></div>
<h3><span id="place">{e(r['label'])}</span> <span id="type-title">{e(t['types'][u])}</span></h3>
<div class="metric"><strong id="q2">{mid}</strong><span>{l('median')}</span></div>
<div id="plot" class="plot{' equal' if r['equal'] else ''}" style="--point:{r['mark']}%" aria-hidden="true"><i></i></div>
<div class="limits"><div><b id="q1">{lo}</b>{l('lower')}</div><div><b id="q3">{hi}</b>{l('upper')}</div></div>
<div class="footline"><span>{l('count')} · <b id="number">{r['count']}</b></span>
<code id="key">{c}/{a}/{u}</code></div>
</div>
<div class="citation">
<p id="statement">{e(quote(r,t))}</p>
<div class="by"><span>{l('sourcelink')}</span><a href="{d['source']}">CatCasa · {l('block')}</a>
<a href="{SOURCE}.csv">CSV</a><a href="{SOURCE}.meta.json">JSON</a></div>
<div class="actions" id="actions" hidden>
<button id="cite" type="button">{icon('copy')}{l('cite')}</button>
<button id="share" type="button" title="{l('permalink')}" aria-describedby="preview">{icon('link')}{l('share')}</button>
<a id="download" download>{icon('down')}{l('download')}</a>
</div>
<p class="sub" id="preview" hidden>{l('preview')}</p>
<div role="status" id="message"></div>
<textarea id="manual" rows="5" aria-label="{l('manual')}" readonly hidden></textarea>
</div></div>
</section>
<div class="notes">
<p id="tokyo"{' hidden' if c!='JP' else ''}>{l('jp')}</p>
<p>{l('note')} {l('limits')}</p>
<p><a href="{SITE}exam-rent/{path(tag)}">{e(exam_copy(tag)['heading'])} →</a></p>
<details><summary>{l('methods')}</summary><p>{l('method')}</p><a href="{SOURCE}.meta.json">{l('raw')} · JSON</a></details>
</div>
<section id="tables" aria-labelledby="data-title">
<div class="table-top"><h2 id="data-title">{l('browseData')}</h2>
<div class="format"><span>{l('index')}</span><a href="{assets}tables.csv" download>CSV</a>
<a href="{assets}catalog.jsonld" download>JSON-LD</a></div></div>
<p>{l('menu')} {l('notice')}</p>
{references.toolbar(tag,t)}
<div class="tools" id="tools" hidden>
<label>{l('country')}<select id="places">{options(filter_choices,'')}</select></label>
<label>{l('topic')}<select id="topics">{options(topics,'')}</select></label>
<button type="button" id="reset">{l('clear')}</button>
<output id="matched" for="places topics">{e(t['results'].format(n=len(GROUPS)))}</output>
</div>
<p id="none" hidden>{l('noResults')}</p>
{papers}
</section>
{publisher(tag,t)}
</main>
<footer><div class="wrap bar"><a class="brand" href="{SITE}">{icon('mark')}CatCasa</a>
<p>{l('policy')}</p>{feed_link(tag)}<a href="#reader">{l('select')} ↑</a></div></footer>
<script id="samples" type="application/json">{as_json(d)}</script>
</body>
</html>
'''

def publish():
    rows=atlas()
    OUT.mkdir(parents=True,exist_ok=True)
    references.publish()
    (OUT/'catalog.jsonld').write_text(json.dumps(source_catalog(),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (OUT/'tables.csv').write_bytes(file_catalog().encode('utf8'))
    for f in ('library.css','library.js'):
        (OUT/f).write_bytes((HERE/f).read_bytes())
    for tag in EDITIONS:
        folder=OUT/path(tag)
        folder.mkdir(exist_ok=True)
        (folder/'index.html').write_text(page(tag,rows),encoding='utf8')
        if not (folder/'rent.png').exists():
            raise FileNotFoundError('Generate the library cards first. See library/README.md')
    return [canonical(t) for t in EDITIONS]
