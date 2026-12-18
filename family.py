"""Cost of repeated beach trips. All amounts and times are hypothetical."""
from pathlib import Path
from html import escape as esc
import json,csv
import bus
ROOT=Path(__file__).resolve().parent
COPY=json.loads((ROOT/'family_copy.json').read_text(encoding='utf-8'))
SLUG='ostuni-appartamenti-famiglie'
STAMP='2026-12-18'
NOTE=dict(COPY['it'],slug=SLUG,updated='2026-12-18T20:51:00Z')
FOLDER='ostuni-famiglie'
PDF='catcasa-ostuni-famiglie.pdf'
BASE='https://jason-shen2.github.io/catcasa-rental-data/'
CODE='https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_family.cjs'
URLS=['https://www.comune.ostuni.br.it/vivere-il-comune/luoghi/villanova/',
      'https://www.comune.ostuni.br.it/novita/parcheggi-sul-litorale-1500-posti-auto-regolamentati-tra-il-pilone-e-torre-pozzelle/',
      'https://www.stpbrindisi.it/index.php/ostuni','https://catcasa.io/it/ostuni']
KEYS=['a','b','days','extra','fuel','park','tripA','tripB']
EXAMPLE=[704,774,5,5,4,4,48,18]


def export():
    folder = ROOT/'docs'/FOLDER
    assert (folder / PDF).read_bytes()[:4] == b'%PDF'
    rows=[]
    for days in range(32):
        for extra in range(days+1):
            for mode in ['once','reentry','per_entry']:
                trips=days if mode=='once' else days+extra
                paid=trips if mode=='per_entry' else days
                driving=4*trips
                park=4*paid
                cost=704+driving+park
                rows.append([days,extra,mode,trips,paid,704,774,driving,park,cost,cost-774,48*trips,18*trips])
    assert len(rows)==1584
    assert [r[9] for r in rows if r[:2]==[5,5]]==[744,764,784]
    with (folder/'scenari.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('beach_days planned_second_outings mode round_trips paid_entries lodging_a_eur total_b_eur driving_eur parking_eur total_a_eur a_minus_b_eur minutes_a minutes_b'.split())
        w.writerows(rows)


def show(k,t):
    def tr(m):
        return esc(t[m])
    def money(n):
        return str(n)+' €' if k=='it' else '€'+str(n)
    def button(b):
        return f'<button data-choice="{b}" type="button" disabled>{tr(b)}</button>'
    def control(i):
        field=KEYS[i]
        kind='decimal' if i in (0,1,4,5) else 'numeric'
        return f'<label><span>{esc(t["labels"][i])}</span><input disabled type="text" autocomplete="off" data-key="{field}" inputmode="{kind}" value="{EXAMPLE[i]}" maxlength="10"></label>'
    def scenario(i):
        trips,entries,cost=[(5,5,744),(10,5,764),(10,10,784)][i]
        better=tr('better').replace('{room}','A' if cost<774 else 'B').replace('{gap}',money(abs(cost-774)))
        tags=''.join('<div><dt>'+tr(key)+'</dt><dd>'+str(v)+'</dd></div>' for key,v in zip(['trips','stops','part'],[trips,entries,money(cost-704)]))
        return f"""<div class="fa-scenario" data-scenario="{i}" data-best="{'A'if cost<774 else 'B'}">
<h3><span>0{i+1}</span>{esc(t['scenarios'][i])}</h3>
<dl>{tags}</dl><div class="fa-sum"><span>{tr('aTotal')}</span><b>{money(cost)}</b></div>
<p class="fa-outcome">{better}</p></div>"""
    fields=[''.join(control(i) for i in range(start,start+2)) for start in range(0,8,2)]
    sources=''.join(f'<li><a href="{u}">{esc(label)}</a></li>' for u,label in zip(URLS,t['links']))
    hours=tr('hours')
    saves=tr('saving').replace('{room}','B').replace('{time}','5 '+hours)
    budget=tr('condition').replace('{gap}',money(70))
    return f"""<article class="fa-page" lang="{tr('lang')}" translate="no" id="{k}" aria-labelledby="fa-title-{k}">
<header><div class="kicker"><strong>{tr('place')}</strong><time datetime="{STAMP}">{tr('date')}</time></div>
<h1 id="fa-title-{k}">{tr('title')}</h1><p class="lede">{tr('intro')}</p>
<div class="fa-download"><a download href="{FOLDER}/{PDF}" class="primary">{tr('file')} ↓</a><span>{tr('fileNote')}</span></div></header>
<section class="fa-inputs"><h2>{tr('head')}</h2><p>{tr('step')}</p>
<div class="fa-pairs"><div>{fields[0]}</div><div>{fields[1]}</div><div>{fields[2]}</div><div>{fields[3]}</div></div>
<div class="fa-choose"><b>{tr('extra')}</b>{button('never')}{button('some')}{button('all')}{button('restore')}</div>
<p class="fa-help">{tr('hint')} {tr('limit')}</p></section>
<noscript><p>{tr('without')}</p></noscript><p class="fa-warn" role="alert" hidden>{tr('alert')}</p>
<section class="fa-results" aria-labelledby="fa-sum-{k}">
<div class="fa-head"><h2 id="fa-sum-{k}">{tr('sum')}</h2>
<p>{tr('btotal')} <b>{money(774)}</b></p></div>
<div class="fa-strip">{''.join(scenario(i)for i in range(3))}</div>
<p class="fa-budget" role="status" aria-atomic="true">{budget}</p>
<div class="fa-time"><div><h3>{tr('time')}</h3><p>{tr('timeline')}</p></div>
<div class="fa-lines">
<div><b>{tr('ac')}</b><i style="--pct:100%"></i><strong>8 {hours}</strong></div>
<div><b>{tr('bc')}</b><i style="--pct:37.5%"></i><strong>3 {hours}</strong></div>
<p>{saves}</p></div></div>
<div class="fa-keep"><p class="fa-help">{tr('safe')}</p>{button('print')}</div></section>
<div class="fa-read"><section><h2>{tr('why')}</h2>
<p>{tr('p1')}</p><p>{tr('p2')}</p><p>{tr('p3')}</p></section>
<section><h2>{tr('walk')}</h2>
<p>{tr('p4')}</p><blockquote>{tr('ask')}</blockquote><p>{tr('p5')}</p></section></div>
<p><a href="{bus.SLUG}.html#{k}">{esc(bus.COPY[k]['toBus'])} →</a></p>
<section class="fa-foot"><h2>{tr('sources')}</h2><div><ul>{sources}</ul><p>{tr('method')}</p></div>
<p><a href="{FOLDER}/scenari.csv" download>{tr('data')} ↓</a> · <a href="{CODE}">{tr('formula')}</a></p></section></article>"""


def publish(page,as_json,org):
    export()
    tabs=''.join(f'<a data-fa="{k}" href="#{k}" hreflang="{t["lang"]}" lang="{t["lang"]}">{t["name"]}</a>'for k,t in COPY.items())
    body='<div class="fa-langs" role="group" aria-label="Lingua" translate="no">'+tabs+'</div>'
    labels={}
    for k,t in COPY.items():
        assert set(t)==set(COPY['it']) and len(t['labels'])==len(EXAMPLE)
        body+=show(k,t)
        labels[k]={field:t[field]for field in ('name','lang','title','mins','hours','saving','timeEq','condition','costlier','equal','better')}
    body+=f'<script type="application/json" id="fa-dict">{as_json(labels)}</script><script defer src="{FOLDER}/calcolo.js"></script>'
    schema={'@type':'Article','headline':NOTE['title'],'author':org,'datePublished':STAMP,'dateModified':STAMP,
            'inLanguage':[t['lang']for t in COPY.values()],'citation':URLS[:3],
            'about':{'@type':'City','name':'Ostuni','containedInPlace':{'@type':'Country','name':'Italia'}},
            'hasPart':{'@type':'DigitalDocument','inLanguage':'it','name':'Ostuni con i bambini',
                       'encodingFormat':'application/pdf','url':BASE+FOLDER+'/'+PDF}}
    page(SLUG+'.html',NOTE['title'],NOTE['intro'],body,'it',schema)
