"""Build multilingual, readable-first editions and machine-readable tables."""
from html import escape as h
from pathlib import Path
from hashlib import sha256
import json
from .data import (KEYS, BASE, ROOT, SITE, CODE, TYPES, DATE, OBS, HASHES, PROFILES, REFERENCES, HERE, OUT,
                   TERRITORIES, calc, localized, canonical, link, observation, show)
EXAMPLES=json.loads((HERE/'examples.json').read_bytes())
COPY=json.loads((HERE/'copy.json').read_bytes())
ASK=json.loads((HERE/'questions.json').read_bytes())
SPEECH={'AT':'de-AT','DE':'de','BE':'fr-BE','FR':'fr','ES':'es','IT':'it','PT':'pt-PT'}
FILES=('pairs.csv','coverage.csv')
LOCALES={'en':'en_GB','fr':'fr_FR','pt-PT':'pt_PT','it':'it_IT','es':'es_ES','de':'de_DE','ja':'ja_JP','zh-Hans':'zh_CN','nl':'nl_NL'}
ISOLANG={'AT':'de','DE':'de','FR':'fr','ES':'es','IT':'it','PT':'pt','BE':'fr','JP':'en'}


def encode(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')


def option(value,label,current):
    return '<option value="'+h(value)+'"'+(' selected' if current else '')+'>'+h(label)+'</option>'


def pct(a,n):
    return format(a*100/n,'.4f')+'%'


def active_link(url,label,lang):
    return '<a href="'+h(url)+'" hreflang="'+lang+'">'+h(label)+'</a>'


def render(profile,source,coverage):
    p=profile
    lang=p['lang']
    slug=p['slug']
    t={**COPY[lang],**EXAMPLES['text'][lang]}
    names=t['names']
    here=canonical(p)
    prefix='../' if slug else ''
    local=slug if slug not in ('','nl') else 'en'
    rows=localized(p,source)
    assert set(EXAMPLES['pages'])==set(rows) and set(EXAMPLES['text'])==set(COPY)
    requested=lang.split('-')[0]
    for group,values in rows.items():
        route=EXAMPLES['pages'][group]
        available=route['languages']
        assert set(('zh','en','it','fr'))<=set(available)<=set(('zh','en','fr','it','de','pt','es'))
        assert type(route['page'])==int and 1<=route['page']<=150
        edition=requested if requested in available else 'en'
        values['example']=f"{SITE}/{edition}/{values['id']}/by-price/{route['page']}#move-in"
    r=rows[p['id']+'/room']
    unit=r['type']
    cc=r['country']
    alt=next((rows[p['contrast']+'/'+typ]for typ in TYPES if p['contrast']+'/'+typ in rows))
    def euro(v):
        return show(v,'en' if lang=='ja' else lang)
    def own(k):return h(t[k])
    def result(k,v):
        return '<div><dt>'+own(k)+'</dt><dd id="'+k+'-val">'+euro(v)+'</dd></div>'
    def chart(g,suffix):
        el=[]
        values=(g['within_rent'],g['within_both'])
        for i,key in enumerate(['met_rent','met_both']):
            amt=values[i]
            el.append(f'<div class="bar"><span>{own(key)}</span><b id="{suffix}{i}">{amt}</b></div>'
                f'<div class="rail" aria-hidden="true"><i id="{suffix}bar{i}" style="width:{pct(amt,g["matched"])}"></i></div>')
        return ''.join(el)
    def limit(g):return h(t['limit'].format(cap=euro(g['cap']),twice=euro(g['cap']*2)))
    def note(g):return h(t['missed'].format(lost=g['within_rent']-g['within_both']))
    def ref(c):
        return f'<a href="{h(REFERENCES[c]["url"])}" hreflang="{ISOLANG[c]}">{h(REFERENCES[c]["name"])}</a>'
    alternates='\n'.join(f'<link rel="alternate" hreflang="{v["lang"]}" href="{canonical(v)}">'for v in PROFILES)
    nav=''.join(f'<a href="{canonical(v)}" lang="{v["lang"]}" hreflang="{v["lang"]}"'+
                (' aria-current="page"'if v==p else '')+'>'+h(v['name'])+'</a>'for v in PROFILES)
    choices={v['id']:v for v in rows.values()}
    zones=sorted(choices.values(),key=lambda e:(names[e['country']],e['display'].casefold(),e['id']))
    options=[]
    for c in sorted(TERRITORIES,key=lambda k:names[k]):
        details=''.join(option(z['id'],z['choice'],r['id']==z['id'])for z in zones if z['country']==c)
        options.append('<optgroup label="'+h(names[c])+'">'+details+'</optgroup>')
    available=''.join(option(x,t[x],x==unit)for x in TYPES if r['id']+'/'+x in rows)
    bands=[r['pair_q1'],r['pair_mid'],r['pair_q3']]
    over=t['above'].format(over=r['above_one'],n=r['matched']) if r['above_one'] is not None else t['masked']
    show_more=r['all_pairs_mid']!=r['pair_mid']
    sample=[amt*100 for amt in p['sample']]
    pair,total,rest,later=calc(sample)
    fields=''.join(f'<label for="v-{k}">{own(k)}<span class="cash"><span aria-hidden="true">€</span>'
        f'<input id="v-{k}" type="text" value="{amt}" maxlength="14" inputmode="decimal" autocomplete="off" spellcheck="false"></span></label>'
        for k,amt in zip(KEYS,p['sample']))
    gap='left' if rest>0 else 'short' if rest<0 else 'exact'
    trows=[]
    caps=[]
    caveats=[]
    for z in zones:
        for typ in TYPES:
            v=rows.get(z['id']+'/'+typ)
            if v is None:continue
            title=h(v['display'])+' · '+v['country']
            ident=v['id']+'-'+typ
            notes=[]
            if v['concentrated']:notes.append(own('concentrated'))
            if v['pair_mid']!=v['all_pairs_mid']:notes.append(h(t['alternate'].format(alt=euro(v['all_pairs_mid']))))
            warning=''
            if notes:
                tag='check-'+ident
                warning='<sup><a href="#'+tag+'">['+str(len(caveats)+1)+']</a></sup>'
                caveats.append('<li id="'+tag+'"><b>'+title+' · '+own(typ)+'</b> '+ ' '.join(notes)+'</li>')
            if v['cap'] is not None:
                caps.append(f'<tr id="limits-{ident}"><th scope="row"><a href="{h(link(v))}" data-pick>{title}</a><small>{h(v["id"])}</small></th>'
                    f'<td>{own(typ)}</td><td>{v["matched"]}</td><td>{euro(v["cap"])}</td><td>{euro(2*v["cap"])}</td>'
                    f'<td>{v["within_rent"]}</td><td><b>{v["within_both"]}</b></td><td>{v["within_rent"]-v["within_both"]}</td></tr>')
            trows.append(f'<tr id="{h(link(v)[1:])}"><th scope="row"><a href="{h(link(v))}" data-pick>{title}</a>'
                        f'<small>{h(v["id"])}</small></th><td>{own(typ)}</td>'
                        f'<td>{v["matched"]}/{v["listed"]}</td><td>{euro(v["rent_mid"])}</td><td>{euro(v["deposit_mid"])}</td>'
                        f'<td><b>{euro(v["pair_mid"])}</b>{warning}</td><td>{euro(v["pair_q1"])} – {euro(v["pair_q3"])}</td>'
                        f'<td><a href="{h(v["guide"])}" hreflang="{v["guide"].split("/")[3]}">{own("guide")}</a></td></tr>')
    assert len(caps)==31
    limit_fields=('area','unit','matched','rent_limit','pair_limit','met_rent','met_both','above_limit')
    cap_headers=''.join('<th scope="col">'+own(k)+'</th>'for k in limit_fields)
    # Country and type counts are printed without requiring JavaScript.
    cols=('all_long','clean_pairs','published_groups','listed_in_groups','matched_in_groups')
    covrows=''.join('<tr><th scope="row">'+h(names[x['country']])+'</th>'+''.join('<td>'+x[k]+'</td>'for k in cols)+'</tr>'for x in coverage)
    labels=''.join('<th scope="col">'+own(k)+'</th>'for k in ('country','all_long','clean_pairs','groups','listed','matched'))
    aside=''.join('<li><strong>'+h(names[c])+'</strong> '+h(t['notes'][c])+' '+ref(c)+'</li>'for c in TERRITORIES)
    paragraphs=''.join('<p>'+own(f'method{i}')+'</p>'for i in range(1,7))
    # The application state contains only group aggregates and labels. No entered amounts are sent or persisted.
    payload=dict(active=r['id'],types=list(TYPES),ui=t,rows=rows,ask=ASK,speech=SPEECH,sources=REFERENCES,base=here)
    card=BASE+'limits-'+p['id']+'.png'
    cta=SITE+('' if local=='zh' else '/'+local)+'/guides/rent-comparison'
    atlas=SITE+'/'+local+'/rent-atlas'
    fit=ROOT+'rent-fit/'+('zh/' if local=='zh' else '')
    dates=ROOT+'term-budget/'+(slug+'/'if slug else '')
    other=canonical(next(v for v in PROFILES if v['lang']=='en'))
    siteid=ROOT+'#publisher'
    dataset_id=BASE+'pairs.csv#2026-12-28'
    title=t['title'] if 'CatCasa'in t['title']else t['title']+' · CatCasa'
    graph={'@context':'https://schema.org','@graph':[
      {'@type':'Organization','@id':siteid,'name':'CatCasa','url':SITE+'/'},
      {'@type':'WebPage','@id':here+'#page','name':title,'inLanguage':lang,'description':t['desc'],'url':here,
       'mainEntity':{'@id':dataset_id},'publisher':{'@id':siteid},'image':card,'datePublished':DATE},
      {'@type':'Dataset','@id':dataset_id,'identifier':'CatCasa rent-deposit 2026-12-28',
        'name':t['dataset'],'description':' '.join(t['method'+str(i)] for i in [1,3,6]),
        'url':here,'creator':{'@id':siteid},'datePublished':DATE,'temporalCoverage':DATE,
        'spatialCoverage':[{'@type':'Country','name':names[c]}for c in TERRITORIES],
        'measurementTechnique':t['method4'],'variableMeasured':[t['rent_mid'],t['deposit_mid'],t['pair'],t['middle']],
        'distribution':[{'@type':'DataDownload','name':t[k],'contentUrl':BASE+f,'encodingFormat':'text/csv',
            'contentSize':str((HERE/f).stat().st_size)+' bytes','sha256':HASHES[f]} for k,f in zip(['total_csv','coverage_csv'],FILES)]}]}
    citation=f'CatCasa ({DATE}). {t["dataset"]}. {here}'
    capText=t['sample'].format(n=r['matched'],all=r['listed'])
    warning=t['alternate'].format(alt=euro(r['all_pairs_mid']))
    note7=own('method7')
    langcap=lambda url: url.split('/')[3]
    linked=f'<a class="primary" id="listings" href="{h(r["listings"])}" hreflang="{p["site"]}">{own("listings")} · {p["site"].upper()} ↗</a>'
    cssver=sha256((HERE/'cash.css').read_bytes()).hexdigest()[:12]
    jsver=sha256((HERE/'cash.js').read_bytes()).hexdigest()[:12]
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title>
<meta name="description" content="{own('desc')}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="canonical" href="{here}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{other}">
<link rel="alternate" type="application/atom+xml" href="{ROOT}studies.xml" title="CatCasa Rental Data">
<link rel="alternate" type="text/csv" href="{BASE}pairs.csv" title="{own('total_csv')}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="CatCasa">
<meta property="og:locale" content="{LOCALES[lang]}">
<meta property="og:url" content="{here}">
<meta property="og:title" content="{h(title)}">
<meta property="og:description" content="{own('desc')}">
<meta property="og:image" content="{card}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{own('desc')}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{prefix}cash.css?v={cssver}">
<script type="application/ld+json">{encode(graph)}</script>
<script type="application/json" id="frozen">{encode(payload)}</script>
<script defer src="{prefix}cash.js?v={jsver}"></script>
</head>
<body>
<a class="skip" href="#compare">{own('area')}</a>
<header><div class="wrap top"><a class="word" href="{ROOT}"><img width="34" height="34" alt="" src="{ROOT}studio-or-room/mark.svg">{own('research')}</a>
<nav aria-label="{own('language')}">{nav}</nav></div></header>
<main class="wrap">
<section class="splash" aria-labelledby="title">
<div><div class="flag"><span>{own('series')}</span> · <time datetime="{OBS}">{own('date')}</time></div>
<h1 id="title">{own('h1')}</h1><p class="summary">{own('desc')}</p>
<p class="row"><a class="primary jslink" href="#compare">{own('area')} ↓</a><a href="#data">{own('details')}</a><a href="#two">{own('dual')}</a></p>
</div>
<figure class="slip">
<figcaption><span>{h(r['display'])} · {cc}</span><span>{own('room')}</span></figcaption>
<p>{limit(r)}</p>
{chart(r,'story')}
<p class="rule">{note(r)}</p><small>{h(capText)} <a href="#method">{own('method')} ↓</a></small>
</figure>
</section>
<noscript><style>.controls,#mail,.another,.spread fieldset,.spread .row{{display:none}}</style><p class="callout">{own('no_js')}</p></noscript>
<section class="compare" id="compare" aria-labelledby="typeHead">
<div class="flag">{own('tag')}</div>
<h2 id="typeHead">{own('headline')}</h2>
<div class="controls"><label>{own('area')}<select id="area" autocomplete="off">{''.join(options)}</select></label>
<label>{own('unit')}<select id="unit" autocomplete="off">{available}</select></label>
<button id="share" type="button" class="line">{own('copy')} ↗</button></div>
<div id="perma" class="feedback" role="status"></div>
<article class="measure" aria-labelledby="place">
<div class="side">
<div class="flag" id="groupName">{own(unit)} · {h(names[cc])}</div>
<h3 id="place" tabindex="-1">{h(r['display'])}</h3>
<p id="sample">{h(capText)}</p>
<div class="receipt" role="status" aria-atomic="true">
<div><div class="quiet">{own('pair')}</div><strong id="sum">{euro(r['pair_mid'])}</strong></div>
<div><div class="quiet">{own('middle')}</div><b id="range">{euro(bands[0])} – {euro(bands[2])}</b></div></div>
<dl class="costs">{result('rent_mid',r['rent_mid'])}{result('deposit_mid',r['deposit_mid'])}</dl>
<p>{own('note')}</p>
<p id="over">{h(over)}</p>
<p id="sensitivity" class="callout"{''if show_more else ' hidden'}>{h(warning)if show_more else ''}</p>
<p id="frequent" class="callout"{''if r['concentrated'] else ' hidden'}>{own('concentrated')if r['concentrated'] else ''}</p>
</div>
<div class="side right">
<h3>{own('caps')}</h3>
<div id="caps"><p id="limit">{limit(r)}</p>{chart(r,'active')}<p id="gap">{note(r)}</p></div>
<p id="withheld" hidden></p>
<p class="warning">{own('warning')}</p>
<div class="row paths">{linked}
<a id="guide" hreflang="{langcap(r['guide'])}" href="{h(r['guide'])}">{own('guide')} · {langcap(r['guide']).upper()}</a></div>
<div class="row paths">
<a class="line" id="example" aria-describedby="example-scope" hreflang="{langcap(r['example'])}" href="{h(r['example'])}">{own('compareLimit')} · {langcap(r['example']).upper()} ↗</a>
<span class="warning" id="example-scope">{own('scopeLimit')}</span>
</div>
</div>
</article>
<div class="words"><div><h3 id="placeRule">{h(names[cc])}</h3><p id="localNote">{h(t['notes'][cc])}</p>
<a id="ref" href="{h(REFERENCES[cc]['url'])}" hreflang="{ISOLANG[cc]}">{h(REFERENCES[cc]['name'])}</a></div>
<div><h3>{own('ask')}</h3>
<blockquote id="ask" lang="{SPEECH[cc]}">{h(ASK[cc])}</blockquote>
<button id="mail" class="line" type="button">{own('copy_ask')}</button><span class="feedback" id="askFeedback" role="status"></span>
</div></div>
<p class="another">{own('more')} · <a href="{h(link(alt))}" data-pick>{h(alt['display'])} · {own(alt['type'])}</a></p>
</section>
<section class="bill" id="pay" aria-labelledby="formTitle">
<p class="flag">{own('sample_label')} · {h(r['display'])}</p><h2 id="formTitle">{own('your_quote')}</h2>
<p class="lede">{own('intro')}</p>
<div class="spread"><div><p class="explain">{own('cash_intro')}</p>
<fieldset><legend>{own('schedule')}</legend>{fields}</fieldset>
<div class="row"><button id="restore" type="button" class="line">{own('reset')}</button><button id="clear" type="button" class="soft">{own('clear')}</button></div>
</div>
<aside class="paid">
<div class="flag">{own('time')}</div><p>{own('time_note')}</p>
<p id="err" role="status" hidden></p>
<dl id="outputs" aria-live="polite" aria-atomic="true">
{result('total',pair)}{result('now',total)}{result('later',later)}
<div class="balance" data-kind="{gap}"><dt id="balance-label">{own(gap)}</dt><dd id="balance">{euro(abs(rest))}</dd></div>
</dl><p class="micro">{own('private')}</p>
<a href="{cta}" hreflang="{local}">{own('exchange')} ↗</a>
</aside></div>
</section>
<section id="data" aria-labelledby="allTitle">
<div class="flag">{own('dataset')}</div>
<h2 id="allTitle">{own('all')}</h2>
<p>{own('groups_label')} <a href="{prefix}pairs.csv" download>{own('total_csv')} · CSV ↓</a></p>
<div class="scroll body-table" tabindex="0" role="region" aria-label="{own('all')}">
<table><thead><tr><th scope="col">{own('area')}</th><th scope="col">{own('unit')}</th>
<th scope="col">{own('matched')} / {own('listed')}</th><th scope="col">{own('rent_mid')}</th><th scope="col">{own('deposit_mid')}</th>
<th scope="col">{own('pair')}</th><th scope="col">{own('middle')}</th><th scope="col">{own('guide')}</th></tr></thead>
<tbody>{''.join(trows)}</tbody></table></div>
<ol id="checks">{''.join(caveats)}</ol>
</section>
<section id="two" aria-labelledby="twoTitle">
<div class="flag">{own('tag')}</div>
<h2 id="twoTitle">{own('dual')}</h2>
<p>{own('dual_help')} <a href="#method">{own('method')} ↓</a></p>
<div class="scroll body-table" tabindex="0" role="region" aria-label="{own('dual')}">
<table><thead><tr>{cap_headers}</tr></thead><tbody>{''.join(caps)}</tbody></table></div>
</section>
<section id="method">
<div class="flag"><time datetime="{OBS}">{own('date')}</time></div>
<h2>{own('method')}</h2>
<div class="methodText">{paragraphs}<p>{note7} {ref('JP')}</p></div>
<div class="scroll" tabindex="0" role="region" aria-label="{own('coverage_csv')}">
<table><caption>{own('coverage_csv')}</caption>
<thead><tr>{labels}</tr></thead><tbody>{covrows}</tbody></table></div>
<p class="row"><a href="{prefix}coverage.csv" download>{own('coverage_csv')} · CSV ↓</a><a href="{CODE}">{own('code')}</a></p>
<details id="refs"><summary>{own('refs')}</summary><ul>{aside}</ul></details>
<div class="cite"><strong>{own('cite')}</strong><p>{h(citation)}</p></div>
</section>
</main>
<footer><div class="wrap row"><a href="{ROOT}">{own('home')}</a>
<a href="{atlas}">{own('from_atlas')}</a><a href="{fit}">{own('related')}</a><a href="{dates}">{own('exchange')}</a></div></footer>
</body></html>
'''


def build():
    group,coverage=observation()
    OUT.mkdir(parents=True,exist_ok=True)
    for file in ('cash.css','cash.js',*FILES):
        (OUT/file).write_bytes((HERE/file).read_bytes())
    for p in PROFILES:
        folder=OUT/p['slug']
        folder.mkdir(exist_ok=True)
        html=render(p,group,coverage)
        assert '{alt}' not in html.split('</head>')[1]
        (folder/'index.html').write_bytes(html.encode('utf-8'))


if __name__=='__main__':build()
