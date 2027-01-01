"""Render each academic calendar in the first response. Selection is optional."""
from datetime import date
from html import escape as esc
import json, shutil
from subscriptions.atom import footer as feed_link, metadata as feed_metadata
from .model import (HERE, OUT, CASES, CHECKED, EDITION, EDITIONS, BASE, SITE, HOST, START, REQUEST,
                    MESSAGES, source_text, path, language, canonical, label_date, route, entries,
                    table, digest)

def text(tag):
    t=source_text(tag)
    en=source_text('en')
    assert set(en)==set(t) and all(t.values())
    for field in ('cities','notes'):
        assert list(t[field])==[r['id']for r in CASES]
    assert set(en['calendarFile'])==set(t['calendarFile']) and all(t['calendarFile'].values())
    return t

def inline(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def data(tag,t):
    for r in entries():
        target, lang = route(tag,r)
        first, last = r['exam_start'],r['exam_end']
        before=(date.fromisoformat(first)-date.fromisoformat(r['teaching_end'])).days-1
        during=r['nights']-before
        assert before>=0 and during>0
        yield dict(r, name=t['cities'][r['id']],note=t['notes'][r['id']],target=target,lang=lang,
                   browse=t['find']+' · '+lang.split('-')[0].upper(),
                   reviewed=label_date(tag,r['checked']),
                   oldOut=label_date(tag,r['checkout_after_teaching']),
                   newOut=label_date(tag,r['checkout_after_exams']),
                   ask='nl' if r['id']=='leuven' else REQUEST[r['country']],before=before,during=during,
                   preparation=round(before/r['nights']*100,3),
                   classLabel=label_date(tag,r['teaching_end']),
                   examLabel=label_date(tag,first)+' – '+label_date(tag,last))

def linked_data(tag,t,rows):
    site=canonical(tag)
    author={'@type':'Organization','name':'CatCasa','url':HOST+'/'}
    lang=language(tag)
    dataset={
        '@type':'Dataset','@id':BASE+'#calendar-data',
        'name':t['title'],'description':t['rules']+' '+t['help'],
        'url':BASE,'identifier':'catcasa-exam-rent-2026-27-20261229','version':EDITION,'dateModified':EDITION,
        'creator':author,'datePublished':CHECKED,'inLanguage':[language(k)for k in EDITIONS],
        'measurementTechnique':t['rules'],'variableMeasured':['teaching_end','exam_start','exam_end','nights'],
        'temporalCoverage':'2027-01-12/2027-08-06','spatialCoverage':[
            {'@type':'Place','name':s['name']+', '+s['country']} for s in rows],
        'isBasedOn':[s['source']for s in rows],
        'distribution':{'@type':'DataDownload','contentUrl':BASE+'calendar.csv','encodingFormat':'text/csv'}}
    page={'@type':'WebPage','@id':site+'#page','url':site,'name':t['title'],'description':t['desc'],
          'author':author,'inLanguage':lang,'mainEntity':{'@id':site+'#tool'},
          'about':{'@id':dataset['@id']},'datePublished':CHECKED,'dateModified':EDITION}
    tool={'@type':'WebApplication','@id':site+'#tool','url':site,'name':t['heading'],
          'description':t['intro'],'inLanguage':lang,'isAccessibleForFree':True,
          'featureList':[t['change'],t['compare'],t['calendarFile']['save']],
          'applicationCategory':'UtilitiesApplication','operatingSystem':'Web','creator':author}
    return {'@context':'https://schema.org','@graph':[page,tool,dataset]}

def school_row(r,t):
    h=lambda key: esc(r[key])
    link=esc(t['open'])
    return f'''<tr id="row-{r['id']}" data-city="{r['id']}">
<th scope="row"><strong><a class="permalink" href="#row-{r['id']}">{h('name')}</a></strong><span>{h('institution')}</span>
<small>{h('programme')}</small><a class="source" href="{h('source')}">{esc(t['source'])} ↗</a>
<small>{esc(t['reviewed'])} <time datetime="{h('checked')}">{h('reviewed')}</time></small></th>
<td data-label="{esc(t['classes'])}"><time datetime="{h('teaching_end')}">{h('classLabel')}</time></td>
<td data-label="{esc(t['exams'])}">{h('examLabel')}</td>
<td data-label="{esc(t['nextDay'])}"><b>{r['nights']}</b></td>
<td class="choices"><p class="checkout">{esc(t['checkout'])} · <time datetime="{h('checkout_after_teaching')}">{h('oldOut')}</time> → <time datetime="{h('checkout_after_exams')}">{h('newOut')}</time></p>
<p>{h('note')}</p>
<button data-key="{r['id']}" type="button" class="action under" aria-label="{link} · {h('name')}">{link} ↑</button>
<a href="{h('target')}" hreflang="{h('lang')}">{h('browse')} ↗</a></td>
</tr>'''

def amount(field,t,mark):
    return f'''<label>{esc(t[field])}<span class="money"><i id="{field}-unit" aria-hidden="true">{mark}</i>
<input id="{field}" type="text" maxlength="12" inputmode="decimal" autocomplete="off" spellcheck="false" autocapitalize="off"></span></label>'''

def page(tag):
    t=text(tag)
    l=lambda key: esc(t[key])
    rows=list(data(tag,t))
    r=next(z for z in rows if z['id']==START[tag])
    h=lambda key: esc(r[key])
    mark='¥'if r['country']=='JP'else'€'
    site=canonical(tag)
    lang=language(tag)
    dates=[f'<link rel="alternate" hreflang="{language(k)}" href="{canonical(k)}">'for k in EDITIONS]
    dates.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}">')
    links=''.join(f'<option value="{z["id"]}"'+(' selected'if r['id']==z['id']else'')+
                  '>'+esc(z['name']+' · '+z['institution']+' · '+z['programme'])+'</option>'for z in rows)
    editions=''.join(f'<a data-edition lang="{language(k)}" hreflang="{language(k)}" href="{canonical(k)}"'+
                     (' aria-current="page"'if k==tag else'')+'>'+esc(edition[1])+'</a>'for k,edition in EDITIONS.items())
    js_t={k:t[k]for k in ('single','numbers','oneCost','cost','invalid','saving','tie','lose','noSaving',
                         'stay','other','done','choose','find')}
    payload=dict(calendars=rows,t=js_t,messages=MESSAGES,file=t['calendarFile'],canonical=site,locale=lang,initial=r['id'])
    head='\n'.join(dates)
    list_html='\n'.join(school_row(z,t) for z in rows)
    prefix='../' if tag!='en' else './'
    cover=site+'calendar.png'
    chart=esc(r['name']+' · '+t['chart']+' · '+t['numbers'].format(n=r['nights']))
    langlib=SITE+'rent-library/'+path(tag)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#102e36">
<title>{l('title')} | CatCasa</title>
<meta name="description" content="{l('desc')}">
<link rel="canonical" href="{site}">
{head}
{feed_metadata(tag)}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa">
<link rel="alternate" type="text/csv" href="{BASE}calendar.csv" title="{l('data')}">
<link rel="stylesheet" href="{prefix}exam.css?v=20270101a">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CatCasa">
<meta property="og:title" content="{l('title')}">
<meta property="og:description" content="{l('desc')}">
<meta property="og:url" content="{site}">
<meta property="og:image" content="{cover}">
<meta property="og:image:alt" content="{chart}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{cover}">
<meta name="twitter:image:alt" content="{chart}">
<script type="application/ld+json">{inline(linked_data(tag,t,rows))}</script>
<script id="cases" type="application/json">{inline(payload)}</script>
<script defer src="{prefix}exam.js?v=20270101a"></script>
</head>
<body>
<header>
<a href="{SITE}" class="brand" lang="en"><svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" d="M4 14L17 4L30 14M8 11V29H26V11M14 29V19H20V29"/></svg>CatCasa</a>
<nav><a href="#calendars">{l('more')} ↓</a><a href="{langlib}">{l('linked')} ↗</a>
<details><summary>{esc(EDITIONS[tag][1])}</summary><div>{editions}</div></details></nav>
</header>
<main>
<section class="intro">
<div><p class="kicker">{l('profile')}</p><h1>{l('heading')}</h1></div><p>{l('intro')}</p>
</section>
<section class="tool" aria-label="{l('change')}">
<div class="calendar">
<label class="action">{l('city')}<select id="school" autocomplete="off">{links}</select></label>
<h2 id="school-name">{h('institution')}</h2><p id="programme">{h('programme')}</p>
<dl class="strip"><div><dt>{l('classes')}</dt><dd id="teach">{h('classLabel')}</dd></div>
<div><dt>{l('exams')}</dt><dd id="exam-range">{h('examLabel')}</dd></div></dl>
<figure>
<figcaption><span>{l('sample')}</span><strong id="sample-nights">{esc(t['numbers'].format(n=r['nights']))}</strong></figcaption>
<div class="scale" id="proportion" aria-hidden="true" style="--study:{r['preparation']}%"></div>
<div class="key"><span>{l('before')} <b id="pre-count">{r['before']}</b></span><span>{l('during')} <b id="exam-count">{r['during']}</b></span></div>
</figure>
<p class="small">{l('help')}</p>
<p id="exception">{h('note')}</p>
<div class="row"><a id="official" href="{h('source')}">{l('source')} ↗</a>
<a id="homes" href="{h('target')}" hreflang="{h('lang')}">{h('name')} · {h('browse')} ↗</a></div>
<div class="action share"><button id="share" type="button" class="under">{l('share')}</button><span id="share-status" role="status"></span>
<p>{l('badLink')}</p><code hidden id="share-url"></code></div>
</div>
<div class="action calc">
<div class="cap"><h2>{l('change')}</h2>
<button type="button" id="reset" class="under">{l('reset')} ↺</button></div>
<div class="pair"><label>{l('planned')}<input type="date" autocomplete="off" id="out" value="{h('checkout_after_teaching')}"></label>
<label>{l('required')}<input type="date" autocomplete="off" id="exam" value="{h('exam_end')}"></label></div>
<p class="small">{l('dayPattern')}</p>
<div class="answer" role="status"><span>{l('actual')}<b id="new-date">{h('checkout_after_exams')}</b></span><strong id="answer">{esc(t['numbers'].format(n=r['nights']))}</strong></div>
<div class="file-action">
<button type="button" class="under" id="save-dates" aria-describedby="file-hint" disabled><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4M17 3v4M3 10h18M12 13v5m-2-2 2 2 2-2"/></svg>{esc(t['calendarFile']['save'])}</button>
<p class="small" id="file-hint">{esc(t['calendarFile']['scope'])}</p>
<p class="small" role="status" id="save-status"></p>
</div>
<div class="cap compare"><h3>{l('compare')}</h3>
<select id="currency" aria-label="{l('currency')}" autocomplete="off"><option value="EUR">€ EUR</option><option value="JPY">¥ JPY</option></select></div>
<p class="small">{l('introCost')}</p>
<div class="pair">{amount('night',t,mark)}{amount('once',t,mark)}</div>
{amount('extension',t,mark)}
<div class="estimate" role="status"><span id="alternative"></span><b id="difference"></b></div>
<p class="small">{l('discard')}</p>
<div id="ask-block"><h3>{l('ask')}</h3><p class="small">{l('messageNote')}</p>
<blockquote id="note"></blockquote><button id="copy" class="solid" type="button">{l('copy')}</button>
<span id="copied" role="status"></span></div>
</div>
<noscript><p>{l('rules')} <a href="#calendars">{l('more')} ↓</a></p></noscript>
</section>
<p class="privacy">{l('privacy')}</p>
<section id="calendars">
<div class="cap"><h2>{l('more')}</h2>
<a class="download" href="{prefix}calendar.csv" download>{l('data')} · CSV ↓</a></div>
<p class="small">{l('checked')} · {l('notice')}</p>
<table>
<caption>{l('chart')}</caption>
<thead><tr><th scope="col">{l('city')}</th><th scope="col">{l('classes')}</th><th scope="col">{l('exams')}</th><th scope="col">{l('nextDay')}</th><th scope="col">{l('guide')}</th></tr></thead>
<tbody>{list_html}</tbody></table>
</section>
<section id="calendar-data"><h2>{l('guide')}</h2><p>{l('rules')}</p><p>{l('tip')}</p>
<p>{l('cite')}</p>
<p class="small">CSV · SHA-256 <code>{digest(table())}</code></p></section>
</main>
<footer><a href="{SITE}">CatCasa ↗</a><a href="{langlib}">{l('linked')} ↗</a>{feed_link(tag)}<a href="#calendars">{l('more')} ↑</a></footer>
</body></html>
'''

def publish():
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'calendar.csv').write_text(table(),encoding='utf8')
    for f in ('exam.js','exam.css'):
        shutil.copyfile(HERE/f,OUT/f)
    files=[]
    for tag in EDITIONS:
        page_file=OUT/path(tag)/'index.html'
        page_file.parent.mkdir(exist_ok=True)
        page_file.write_text(page(tag),encoding='utf8')
        files.append(page_file)
    return files
