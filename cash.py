"""Publish a self-contained worked example and a cash-flow comparison."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parent
COPY = json.loads((ROOT / 'cash_copy.json').read_text(encoding='utf-8'))
SLUG = 'milan-room-comparison-calculator'
STAMP = '2026-12-18'
NOTE = dict(COPY['en'], slug=SLUG, updated=STAMP+'T20:36:00Z')
BASE = 'https://jason-shen2.github.io/catcasa-rental-data/'
CODE = 'https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_cash.cjs'
FIELDS = ['rent','bills','travel','fees','deposit','advance','out','back']
AB = ['A','B']
EXAMPLE = dict(months=5,days=16,cap=2400)
for room, offer in zip(AB, [[650,75,30,200,1300,1,35,40],[700,40,20,50,700,3,20,25]]):
    EXAMPLE.update({key+room:n for key,n in zip(FIELDS,offer)})


def section(k):
    t = COPY[k]
    def s(key):
        return escape(t[key])
    def eur(x):
        amount = f'{abs(x):,}'
        if k == 'it':
            amount = amount.replace(',','.')
        if k == 'fr':
            amount = amount.replace(',',' ')
        symbol = amount + ' €' if k in ('fr','it') else '€' + amount
        return ('−' if x<0 else '') + symbol
    def field(key, title):
        mode = 'numeric' if key.rstrip('AB') in ('months','days','advance','out','back') else 'decimal'
        return f'<input disabled value="{EXAMPLE[key]}" type="text" inputmode="{mode}" autocomplete="off" aria-label="{escape(title)}" data-input="{key}" maxlength="12">'
    def button(key):
        return f'<button disabled type="button" data-act="{key}">{s(key)}</button>'
    def th(name):
        return '<th scope="col">'+escape(name)+'</th>'
    def pair(name, a, b, key=''):
        attr = f' data-total="{key}"' if key else ''
        return f'<tr{attr}><th scope="row">{escape(name)}</th><td>{a}</td><td>{b}</td></tr>'
    def fixed(name,x,y):
        return pair(name,eur(x),eur(y))
    def bar(r, val, gap):
        state = 'fit' if gap >= 0 else 'over'
        word = s('spare' if gap>=0 else 'short')
        rest = word + ' ' + eur(abs(gap)) if k=='zh' else eur(abs(gap)) + ' ' + word
        return f"""<div class="mc-bar" data-room="{r}" data-state="{state}">
<div><b>{s('room')} {r}</b><strong>{eur(val)}</strong><span>{rest}</span></div>
<div class="mc-track" aria-hidden="true"><i style="width:{100*val/2910:.4f}%"></i></div></div>"""
    fields = ''.join(f'<label><span>{escape(n)}</span>{field(f,n)}</label>' for f,n in zip(('months','days','cap'),t['shared']))
    charges = ''.join(pair(n,*[field(f+r,t['room']+' '+r+' · '+n) for r in AB]) for f,n in zip(FIELDS,t['fields']))
    headings = ''.join(th(t['room']+' '+r)for r in AB)
    comparison = [(eur(2255),eur(2910)),(eur(145),eur(-510)),(eur(3975),eur(3850)),
                  ('100 '+s('h'), '60 '+s('h')),(eur(755),eur(760)),(eur(5275),eur(4550)),('1','2')]
    rows = ''.join(pair(n,*v,f)for n,v,f in zip(t['rows'],comparison,['start','gap','cost','minutes','monthly','gross','limit']))
    def month(i):
        return '第 '+str(i)+' 月' if k=='zh' else t['month']+' '+str(i)
    payments = ''.join(fixed(month(i+1),a,b)for i,(a,b)in enumerate(zip([2255,755,755,755,755],[2910,60,60,760,760])))
    payments += fixed(t['refund'],-1300,-700)
    message = s('saves').replace('{room}','B').replace('{sum}',eur(125))+' '+s('faster').replace('{room}','B').replace('{time}','40 '+s('h'))
    scenarios = ''.join(f'<tr><th scope="row">{i}</th><td>{eur(810+i*700)}</td><td>{eur(3850)}</td><td>{eur(1590-i*700)}</td></tr>' for i in range(1,6))
    prefix = '' if k=='zh' else k+'/'
    loc = {'it':'it.html','zh':'zh.html'}.get(k,'')
    source = ['https://catcasa.io/'+prefix+'guides/rent-comparison','catcasa-student-rental-workbook.pdf','metro/'+loc]
    links = ''.join(f'<li><a href="{url}">{escape(label)}</a></li>' for url,label in zip(source,t['sources']))
    return f"""<article id="{k}" lang="{s('lang')}" class="mc-page" translate="no" aria-labelledby="mc-{k}">
<header><div class="kicker"><strong>{s('place')}</strong><time datetime="{STAMP}">{s('date')}</time></div>
<h1 id="mc-{k}">{s('title')}</h1><p>{s('intro')}</p><div class="mc-jump">{button('jump')}</div></header>
<div class="mc-work">
<section class="mc-edit"><h2>{s('settings')}</h2>
<div class="mc-shared">{fields}</div>
<table class="mc-fields"><thead><tr>{th(t['head'])}{headings}</tr></thead><tbody>{charges}</tbody></table>
<p class="mc-help">{s('hint')}</p>
<div class="mc-actions">{button('one')}{button('two')}{button('reset')}</div></section>
<section class="mc-panel"><h2 tabindex="-1">{s('result')}</h2>
<div class="mc-alert" role="alert" hidden><strong>{s('errorTitle')}</strong><p>{s('help')}</p></div>
<noscript><p>{s('nostate')}</p></noscript>
<div class="mc-output">
<div class="mc-chart" style="--cap:82.4742%" role="group" aria-label="{s('bars')}">
<p class="mc-answer" role="status" aria-atomic="true">{s('aOnly')}</p>
{bar('A',2255,145)}{bar('B',2910,-510)}
<p class="mc-mark"><i aria-hidden="true"></i>{escape(t['shared'][2].replace(' (€)','').replace('（€）',''))} <strong>{eur(2400)}</strong></p>
<p class="mc-diff">{message}</p></div>
<table class="mc-results"><thead><tr>{th(t['head'])}{headings}</tr></thead><tbody>{rows}</tbody></table>
<p class="mc-help">{s('foot')}</p></div><div class="mc-jump">{button('edit')}</div></section>
</div>
<section class="mc-pay"><div><h2>{s('ledger')}</h2><p>{s('local')}</p>
<div class="mc-actions">{button('export')}{button('print')}</div></div>
<table class="mc-flows"><thead><tr>{th(t['ledger'])}{headings}</tr></thead>
<tbody>{payments}</tbody><tfoot>{fixed(t['net'],3975,3850)}</tfoot></table></section>
<div class="mc-report">
<section><p class="kicker"><strong>{s('example')}</strong></p><h2>{s('story')}</h2>
<p>{s('story1')}</p><p>{s('story2')}</p>
<h3>{s('worked')}</h3>
<table class="mc-cases"><thead><tr>{''.join(th(x)for x in t['scenario'])}</tr></thead><tbody>{scenarios}</tbody></table>
<p class="mc-help">{s('limit')}</p></section>
<section><h2>{s('method')}</h2><p>{s('method1')}</p><p>{s('method2')}</p><p>{s('method3')}</p>
<h3>{s('links')}</h3><ul>{links}</ul>
<p>{s('extra')} <a href="{CODE}">{s('source')}</a></p></section>
</div></article>"""


def publish(page, as_json, org):
    nav = ''.join(f'<a lang="{t["lang"]}" hreflang="{t["lang"]}" href="#{k}" data-locale="{k}">{t["name"]}</a>' for k,t in COPY.items())
    body = f'<div class="mc-langs" role="group" aria-label="Language" translate="no">{nav}</div>'
    messages = {}
    for k,t in COPY.items():
        assert set(t)==set(COPY['en']) and len(t['fields'])==len(FIELDS) and len(t['rows'])==7
        body += section(k)
        messages[k] = {n:t[n] for n in ('title','lang','month','min','h','aOnly','bOnly','both','none','same','spare','short','even','saves','faster','equalTime','refund','net')}
    body += f'<script type="application/json" id="mc-messages">{as_json(messages)}</script>'
    body += '<script defer src="milan-cash/model.js"></script><script defer src="milan-cash/cash.js"></script>'
    languages = [t['lang'] for t in COPY.values()]
    schema = {"@type":"Article","headline":NOTE["title"],"author":org,"datePublished":STAMP,
              "dateModified":STAMP,"inLanguage":languages,
              "citation": [BASE+'workbook.html','https://catcasa.io/en/guides/rent-comparison',CODE],
              "about":{"@type":"WebApplication","name":NOTE['title'],"url":BASE+SLUG+'.html',
                       "applicationCategory":"UtilitiesApplication","operatingSystem":"Any","inLanguage":languages,
                       "offers":{"@type":"Offer","price":"0","priceCurrency":"EUR"}}}
    page(SLUG+'.html',NOTE['title'],NOTE['intro'],body,'en',schema)
