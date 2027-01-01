"""Build the two multilingual, printable quote workbooks with static examples."""
from pathlib import Path
from html import escape as esc
import json
import quote_cases as data

ROOT=Path(__file__).resolve().parent
LANGS={'it':'Italiano','es':'Español','en':'English','zh':'中文'}
CITY='https://catcasa.io/'
OFFICIAL={
    'annual':['https://www.comune.ostuni.br.it/vivere-il-comune/luoghi/villanova/','https://www.comune.ostuni.br.it/novita/nuovo-servizio-urbano-stp/'],
    'moving':['https://www.upv.es/entidades/OPII/infoweb/pi/info/1213255normalc.html','https://www.upv.es/perfiles/estudiante/alojamientos/']}
ENG='https://www.upv.es/entidades/OPII/infoweb/pi/info/1213255normali.html'
FILES={'annual':['ostuni/canoni-2027.csv','ostuni/annual-costs.csv'],
       'moving':['valencia-dates/rent.csv','valencia-dates/minimum.csv','valencia-dates/moves.csv']}
def unique(items):
    result=dict(items)
    if len(result)!=len(items):raise ValueError('Duplicate translation')
    return result
def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'),object_pairs_hook=unique)
COMMON=read('quote_labels.json')

def euro(n,key):
    assert n>=0 and type(n)is int
    number=f'{n//100:,}'+(f'.{n%100:02d}'if n%100 else '')
    if key in ('it','es'):
        return number.translate(str.maketrans(',.','.,'))+'\xa0€'
    return '€'+number

def links(urls,labels,download=False):
    if len(urls)!=len(labels):raise ValueError('Link or label missing')
    opts=' download'if download else ' rel="external"'
    return ''.join(f'<a href="{esc(u)}"{opts}>{esc(t)} <span aria-hidden="true">{"↓" if download else "↗"}</span></a>'for u,t in zip(urls,labels))

def single(key,copy,kind,question):
    t={**COMMON[key],**copy}
    text=lambda k:esc(t[k])
    season=kind=='annual'
    src=data.ANNUAL if season else data.MOVING
    v=data.cents(src)
    r=(data.annual if season else data.moving)(v)
    money=lambda n:euro(n,key)
    title=text('heading' if season else 'title')
    tag=t['lang']
    static='h1' if key=='it'else 'h2'
    nav=''.join(f'<a class="qw-tab" href="#{l}" lang="{COMMON[l]["lang"]}"'+
                (' aria-current="true"' if l==key else '')+f'>{LANGS[l]}</a>'
                for l in LANGS if l!='es' or not season)
    local='it' if season else 'es'
    direct=CITY+key+('/ostuni'if season else '/valencia')
    related='ostuni-villanova-autobus-famiglie.html#'+key if season else CITY+(''if key=='zh'else key+'/')+'guides/rent-comparison'
    urls=list(OFFICIAL[kind])
    if not season and key=='en':urls[0]=ENG
    def field(k,caption=None):
        title=esc(caption or t[k])
        if k in data.DATES:
            fmt='type="date" min="1900-01-01" max="2100-12-31"'
        elif k=='extra':
            fmt='type="number" step="1" min="0" max="31" inputmode="numeric" aria-describedby="nights-'+key+'"'
        else:
            fmt='type="text" maxlength="9" inputmode="decimal" aria-describedby="limits-'+key+'"'
        return (f'<label class="qw-field" for="{key}-{k}">{title}'
             f'<input {fmt} id="{key}-{k}" required autocomplete="off" data-field="{k}" value="{src[k]}" disabled>'
             f'<span class="qw-error" id="{key}-{k}-error" hidden></span></label>')
    def group(heading,fields,style=''):
        return f'<fieldset class="qw-group {style}"><legend>{heading}</legend><div class="qw-grid">{fields}</div></fieldset>'
    def result(k):
        value=r[k] if k in ('stayA','stayB','nights') else money(r[k])
        return f'<span data-out="{k}">{value}</span>'
    def row(label,pair,strong=False):
        label_class=' class="qw-key"'if strong else ''
        return (f'<tr{label_class}><th scope="row">{text(label)}</th>'
                +''.join(f'<td>{result(pair+opt)}</td>'for opt in 'AB')+'</tr>')
    if season:
        names=t['months'].split()
        assert len(set(names))==12
        maximum=max([src['fixed'],*data.MONTHS,1])
        bars=''.join(f'<span style="height:{100*x/maximum:.4f}%"></span>'for x in data.MONTHS)
        ticks=''.join(f'<span>{i:02}</span>'for i in range(1,13))
        graphic=(f'<div data-chart><div class="qw-annual" aria-hidden="true">{bars}'
                 f'<i style="bottom:{100*src["fixed"]/maximum:.4f}%"></i></div>'
                 f'<div aria-hidden="true" class="qw-ticks">{ticks}</div></div>')
        fields=group(text('planA'),''.join(field('m'+str(i),n)for i,n in enumerate(names,1)),'qw-months')
        fixed=group(text('planB'),field('fixed'))
        fields+=fixed+group(text('after'),''.join(field(k)for k in ('extra','nightA','nightB')))
        fields+=f'<p class="qw-help" id="nights-{key}">{text("unit")}</p>'
        chart=f'<div class="qw-figure"><h3>{text("chart")}</h3><p>{text("legend")}</p>{graphic}</div>'
    else:
        fields=group(text('period'),''.join(field(k) for k in data.DATES))
        fields+=f'<p class="qw-help">{text("endWord")}</p><p class="qw-dates" hidden>{text("edited")}</p>'
        fields+=group(text('rent'),field('rentA')+field('rentB'),'qw-double')
        fields+=group(text('other'),field('nightly')+field('once'),'qw-double')
        pct=100*r['nights']/r['stayA']
        chart=(f'<div class="qw-figure"><h3>{text("bridge")} <span class="qw-badge" data-out="nights">{r["nights"]}</span></h3>'
               f'<p>{text("bridgeNote")}</p><div data-chart aria-hidden="true" class="qw-strip"><span style="width:{pct:.4f}%"></span></div>'
               f'<div class="qw-range" data-range><span>{v["startA"]}</span><span>{v["end"]}</span></div></div>')
    fields+=group(text('held'),field('depositA')+field('depositB'),'qw-double')
    pairs=([row('stay','stay')]if not season else [])+[row('rent','rent'),row('other','extra'),row('sum','total',True)]
    pairs.append('<tr><th scope="row">'+text('held')+'</th>'+''.join(f'<td data-out="deposit{x}">{money(v["deposit"+x])}</td>' for x in 'AB')+'</tr>')
    if season:pairs.append(row('start','day'))
    pairs.append(row('paid','paid'))
    savings=text('save').replace('{plan}','B').replace('{sum}',money(r['gap']))
    default_fields=['save','equal','impossible','invalid','dateError','nightError','order','copied','copyError','model','edits']
    config=esc(json.dumps({k:t[k]for k in default_fields},ensure_ascii=False))
    return f"""<section id="{key}" class="qw" lang="{tag}" data-ui="{config}" aria-labelledby="title-{key}">
<div class="qw-head"><div class="qw-tabs" role="group" aria-label="{text('switcher')}">{nav}</div>
<span>{text('date')}</span></div>
<div class="qw-old" role="status" hidden>{text('legacy')}</div>
<p class="qw-eyebrow">{text('model')} <span aria-hidden="true">/</span> {text('period')}</p>
<{static} class="qw-heading" id="title-{key}">{title}</{static}>
<p class="qw-intro">{text('intro')}</p><p class="qw-scope">{text('scope')}</p>
<noscript><p class="qw-note">{text('nojs')}</p></noscript>
<div class="qw-layout">
<div class="qw-summary">
<div class="qw-banner"><div class="qw-line"><span data-kind>{text('model')}</span><a href="#fields-{key}" data-active hidden>{text('edit')} ↓</a></div>
<p data-saving role="status" aria-live="polite" aria-atomic="true">{savings}</p>
<div class="qw-cap"><span>{text('cap')}</span><strong data-out="cap">{money(r['cap'])}</strong></div></div>
<div class="qw-detail" data-totals>
<table><caption>{text('cash')}</caption><thead><tr><th scope="col">{text('variable')}</th><th scope="col">A</th><th scope="col">B</th></tr></thead>
<tbody>{''.join(pairs)}</tbody></table><p class="qw-help">{text('liquid')}</p></div>
<div class="qw-actions" data-active hidden><button type="button" data-export>{text('download')} ↓</button>
<button type="button" class="qw-plain" data-print>{text('print')}</button></div>
<p class="qw-help" data-active hidden>{text('private')}</p>
</div>
<div id="fields-{key}" class="qw-fields" tabindex="-1">
<div class="qw-line"><h2>{text('inputs')}</h2><button type="button" class="qw-plain" data-active hidden data-reset>{text('clear')}</button></div>
<p class="qw-help" id="limits-{key}">{text('terms')} · {text('restricted')} {text('charges')}</p>
{chart}{fields}
<a data-jump href="#{key}" data-active hidden>{text('cash')} ↑</a>
</div></div>
<div class="qw-notes"><section><h2>{text('demo')}</h2><p>{text('worked')}</p><p>{text('method')}</p></section>
<section><h2>{text('check')}</h2><p>{text('body')}</p><div class="qw-links">{links(urls,t['sources'])}</div></section></div>
<section class="qw-letter"><h2>{text('ask')}</h2><blockquote lang="{local}" data-question>{esc(question)}</blockquote>
{'' if key==local else '<p>'+text('prompt')+'</p>'}
<button type="button" data-active hidden data-copy>{text('copy')}</button><span role="status" data-confirm></span></section>
<section class="qw-follow"><h2>{text('more')}</h2>
<div class="qw-links"><a href="{esc(direct)}">{text('city')} ↗</a><a href="{esc(related)}">{text('related')} ↗</a></div>
<h3>{esc(COMMON[key]['files'])}</h3><div class="qw-links">{links(FILES[kind],t['files'],True)}</div><p class="qw-help">{text('notice')}</p></section>
</section>"""

def edition(page,org,note,copies,kind):
    season=kind=='annual'
    question=copies['it'if season else 'es']['prompt']
    assert list(copies)==(['it','en','zh']if season else ['it','es','en','zh'])
    parts=''.join(single(lang,copy,kind,question)for lang,copy in copies.items())
    script='ostuni/annuale.js'if season else 'valencia-dates/compare.js'
    doc=f'<article id="{kind}" lang="it" data-workbook>{parts}</article><script defer src="{script}"></script><script defer src="quote-workbook.js"></script>'
    city,country=('Ostuni','Italia')if season else ('València','España')
    schema={'@type':'Article','headline':note['title'],'author':org,
        'datePublished':note['updated'],'dateModified':note['revised'],
        'inLanguage':[COMMON[k]['lang']for k in copies],
        'citation':OFFICIAL[kind]+([]if season else [ENG]),
        'about':{'@type':'City','name':city,'containedInPlace':{'@type':'Country','name':country}}}
    page(note['slug']+'.html',note['title'],note['intro'],doc,'it',schema)
