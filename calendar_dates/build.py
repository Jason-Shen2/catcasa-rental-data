"""Build an HTML report for each readership. All figures are available without scripts."""
from html import escape as h
import json
from .model import (out, base, EDITIONS, HOST, SITE, DIGESTS, origin, sound, stamp, repo, words, name,
    safe, inputs, fmt, label, location, ordering, keys, areas, grid, change, period, edition, guide, calculator,
    COUNTRIES, STARTS, DURATIONS, language, PUBLISHER, OBSERVED, HERE)
from .audit import read
from .cards import alt
from subscriptions.atom import metadata as feed_tag

def ld(t):
    w=words[t]
    dataset=base+'#data'
    origin_t=origin(t)
    distribution=[]
    for f in DIGESTS:
        distribution.append({'@type':'DataDownload','name':f,'contentUrl':base+f,'encodingFormat':'text/csv',
           'contentSize':str((HERE/f).stat().st_size)+' B'})
    return safe({'@context':'https://schema.org','@graph':[
        PUBLISHER,{'@type':'WebPage','@id':origin_t+'#page','url':origin_t,'name':w['title'],
         'description':w['intro'],'inLanguage':language(t),'isBasedOn':{'@id':dataset},
         'datePublished':stamp,'image':base+'spring-'+t+'.png','publisher':{'@id':PUBLISHER['@id']},'mainEntity':{'@id':dataset}},
        {'@type':'Dataset','@id':dataset,'identifier':dataset,
         'name':'CatCasa · '+w['title'],'description':' '.join(w[v]for v in ('setup','scope','rule','caution')),
         'inLanguage':'en','url':base,'datePublished':stamp,'temporalCoverage':OBSERVED[:10],
         'spatialCoverage':[{'@type':'Country','name':label(t,c),'identifier':c} for c in COUNTRIES],
         'measurementTechnique':w['rule'],'creator':{'@id':PUBLISHER['@id']},'distribution':distribution,
         'variableMeasured':[w[k]for k in ('sample','short','late','mid','clear','paired','first','next','none','five','six')],
         'isAccessibleForFree':True}
    ]})

def select(text,key,entries,active,extra=''):
    opts=''.join('<option value="'+h(str(code))+'"'+(' selected'if code==active else '')+'>'+h(value)+'</option>'for code,value in entries)
    return f'<label><span>{h(text)}</span><select id="{key}" disabled>{opts}{extra}</select></label>'
def language_links(t):
    return ''.join(f'<a href="{origin(x)}" lang="{language(x)}" hreflang="{language(x)}" data-i18n="{x}"'+(' aria-current="page"' if x==t else '')+f'>{h(name[x])}</a>'for x in words)
def controls(t):
    w=words[t]
    sorted_keys=ordering(t)
    more=''
    for country in COUNTRIES:
        more+='<optgroup label="'+h(label(t,country))+'">'
        more+=''.join(f'<option value="{k}">{h(location(t,k))}</option>' for k in sorted_keys if areas[k]==country)
        more+='</optgroup>'
    where=select(w['place'],'where',[(k,location(t,k))for k in ['all',*COUNTRIES]],'all',more)
    start=select(w['start'],'start',[(m,period(m))for m in STARTS],3)
    length=select(w['length'],'months',[(d,str(d))for d in DURATIONS],5)
    return f'{where}{start}{length}<p><span>{h(w["leave"])}</span><time id="end">{period(8)}</time></p>'
def number(t,kind,i):
    return f'<b data-field="{kind}" data-n="{i}">{fmt(t,(grid["all",3,5] if kind=="g"else change["all",3][1:])[i])}</b>'
def segment(t,title,style,items):
    w=words[t]
    v=grid['all',3,5]
    bars,rows='',''
    for idx,(i,k)in enumerate(items):
        bars+=f'<i class="s{idx}" data-bar="{i}" style="flex-grow:{v[i]}"></i>'
        rows+=f'<div><dt><i class="s{idx}"></i>{h(w[k])}</dt><dd>{number(t,"g",i)}</dd></div>'
    return f'<div class="meter {style}"><h3>{h(w[title])}</h3><div class="track" aria-hidden="true">{bars}</div><dl>{rows}</dl></div>'
def table(t,ids):
    w=words[t]
    cols=(0,4,6,7,8,9)
    heads=''.join(f'<th scope="col">{h(w[key])}</th>'for key in ('place','count','clear','paired','first','next','none'))
    body=''
    for k in ids:
        local=location(t,k)
        values=grid[k,3,5]
        cells=''.join(f'<td data-col="{i}">{fmt(t,values[i])}</td>'for i in cols)
        body+=f'<tr data-key="{k}"><th scope="row"><span>{h(local)}</span><button type="button" hidden>{h(local)}</button></th>{cells}</tr>'
    caption=w['table']if len(ids)>7 else w['country']
    return f'''<div class="scroll" tabindex="0" role="region" aria-label="{h(caption)}">
<table><caption>{h(caption)} · <span data-range>{period(3)} → {period(8)}</span></caption>
<thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table></div>'''
examples=json.loads((HERE/'examples.json').read_bytes())
assert set(examples)==set(words)

def example(t):
    k,title,body=examples[t]
    v=grid[k,3,5]
    fields=dict(zip(('size','short','late','mid','clear','alone','paired','first','later','none'),v))
    fields.update(zip(('both','five','six','neither'),change[k,3][1:]))
    if t=='en':assert fields['five']==0 and fields['six']==61
    if t=='fr':assert fields['five']==0 and fields['six']==1
    if t=='nl':assert fields['clear']==1 and not fields['paired']
    line=body.format(**{k:fmt(t,x)for k,x in fields.items()})
    link=guide(t,k)
    return f'''<article id="example">
<p>{h(location(t,k))} · <time>2027-03-01</time> → <time>2027-08-01</time></p>
<h2>{h(title)}</h2><p>{h(line)}</p>
<div class="links"><button type="button" id="preset" data-city="{k}" hidden>{h(words[t]["choose"])}</button>
<a href="{link}" hreflang="{language(edition(t,k))}">{h(label(t,k))} · {h(name[edition(t,k)])} ↗</a></div>
</article>'''

def build_page(t):
    w=words[t]
    iso=language(t)
    lang_links=''.join(f'<link rel="alternate" hreflang="{language(k)}" href="{origin(k)}">\n' for k in words)
    title=h(w['title'])+' | CatCasa'
    desc=h(w['intro'])
    link=f'<a href="{calculator(t)}" hreflang="{language(t)if t in ("zh","en","it","fr","es","ja","pt","de")else "zh-Hans" if t=="zh-hant" else "en"}">{h(w["compare"])} ↗</a>'
    towns=ordering(t)
    guide_links=''.join(f'<a data-guide="{k}" href="{guide(t,k)}" hreflang="{language(edition(t,k))}">{h(label(t,k))} <small lang="{language(edition(t,k))}">{h(name[edition(t,k)])}</small> ↗</a>'for k in towns)
    choices=segment(t,'head','cheaper',[(7,'first'),(8,'next'),(9,'none')])
    origin_table=segment(t,'firststep','source',[(1,'short'),(2,'late'),(3,'mid'),(4,'clear')])
    balance=''.join(f'<div><dt>{h(w[x])}</dt><dd>{number(t,"p",i)}</dd></div>'for i,x in enumerate(('both','five','six','neither')))
    overview=''.join(f'<div><dt>{h(w[x])}</dt><dd>{number(t,"g",i)}</dd></div>'for i,x in ((0,'sample'),(4,'clear'),(6,'paired')))
    methods=''.join('<p>'+h(w[k])+'</p>'for k in ('setup','scope','rule','caution'))
    files=''.join(f'<a href="{base+fn}" download>{h(fn)} ↓</a>'for fn in DIGESTS)
    date=stamp[:10]
    return f'''<!doctype html>
<html lang="{iso}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="canonical" href="{origin(t)}">
{lang_links}<link rel="alternate" hreflang="x-default" href="{origin('en')}">
{feed_tag(t)}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml">
<meta property="og:type" content="article">
<meta property="og:site_name" content="CatCasa">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{origin(t)}">
<meta property="article:published_time" content="{stamp}">
<meta property="og:image" content="{base}spring-{t}.png">
<meta property="og:image:alt" content="{h(alt(t))}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:type" content="image/png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{base}spring-{t}.png">
<meta name="twitter:image:alt" content="{h(alt(t))}">
<link rel="stylesheet" href="{base}dates.css">
<script type="application/ld+json">{ld(t)}</script>
<script src="{base}dates.js" defer></script>
</head>
<body>
<header>
<div class="mast"><a href="{SITE}" lang="en"><span aria-hidden="true">⌂</span> CatCasa <em>Research</em></a>
<p>{h(w["date"])} <time>{date}</time></p></div>
<nav>{language_links(t)}</nav>
</header>
<main>
<h1>{h(w['title'])}</h1>
<p class="intro">{desc}</p>
<div id="pick" tabindex="-1">
<div class="filters">{controls(t)}</div>
<noscript><p>{h(w['nojs'])}</p></noscript>
</div>
<section id="result" aria-labelledby="selected">
<div class="line"><h2 id="selected" aria-live="polite" aria-atomic="true"><span id="scope">{h(w['all'])}</span> <small data-range>{period(3)} → {period(8)}</small></h2>
<div><button type="button" id="share" hidden>{h(w['share'])}</button><span role="status" id="message"></span></div></div>
<label id="manual" hidden>{h(w['manual'])}<input id="link" readonly type="text"></label>
<dl class="top">{overview}</dl>
<div class="split"><div>{origin_table}<p class="note">{h(w['unlinked'])} · {number(t,'g',5)}</p></div>
<div class="second">{choices}<p id="few" class="note" hidden>{h(w['small'])}</p>
<p id="empty" hidden>{h(w['empty'])}</p><p class="note">{h(w['caveat'])}</p></div></div>
<p class="warning">{h(w['setup'])} {h(w['caution'])}</p>
</section>
<section id="pair" aria-labelledby="second-title">
<div><h2 id="second-title">{h(w['pairtitle'])}</h2>
<p>{h(w['pairdesc'])}</p><p class="chosen"><span data-scope>{h(w['all'])}</span> · <time id="five-date">{period(3)}</time></p></div>
<dl>{balance}</dl>
</section>
<section id="contact" aria-labelledby="ask-title">
<h2 id="ask-title">{h(w['contact'])}</h2>
<blockquote id="ask">{h(w['ask'].format(**{'from':period(3),'to':period(8)}))}</blockquote>
<div class="links">{link}<a id="guide" hidden>{h(w['links'])} ↗</a></div>
</section>
{example(t)}
<section id="areas" aria-labelledby="table-title">
<h2 id="table-title">{h(w['table'])}</h2>
<p>{h(w['tabletip'])}</p>
{table(t,COUNTRIES)}
{table(t,towns)}
<details id="towns"><summary>{h(w['links'])}</summary><div>{guide_links}</div></details>
</section>
<section id="data" aria-labelledby="methods">
<div><h2 id="methods">{h(w['method'])}</h2>{methods}</div>
<aside><h3>{h(w['files'])}</h3>{files}<a href="{repo}" hreflang="en">{h(w['checks'])} ↗</a>
<p>CatCasa Research · {date}</p><a href="{origin(t)}">{origin(t)}</a></aside>
</section>
</main>
<footer><a href="{SITE}">CatCasa Research</a><a href="{HOST}/">catcasa.io</a></footer>
<script type="application/json" id="counts">{safe(inputs(t))}</script>
</body>
</html>
'''
def build():
    out.mkdir(exist_ok=True)
    for f in DIGESTS:
        (out/f).write_bytes((HERE/f).read_bytes())
    read(out)
    for k in words:
        f=sound(k)
        f.parent.mkdir(exist_ok=True)
        f.write_text(build_page(k),encoding='utf8')
    return [origin(k)for k in words]
if __name__=='__main__':print('Published files',len(build()))
