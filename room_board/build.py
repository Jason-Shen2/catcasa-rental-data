"""Server-readable examples and a local-only gross-cost comparison."""
from .model import *
from .cards import labels
from shutil import copyfile

def write_example(k,key,i):
    w=words[k]
    v=cases[key]
    c=v['currency']
    r=compute(v)
    amt=lambda x:label(x,c,k)
    table=[
        ('fees',amt(v['package']),str(v['months'])+' × '+amt(v['monthly'])+' + '+amt(v['kept'])),
        ('food',str(v['weeks'])+' × '+amt(v['afood']),str(v['weeks'])+' × '+amt(v['bfood'])),
        ('extras',amt(v['aextra']),amt(v['bextra'])),('totals',amt(r['hall']),amt(r['rent']))]
    answer=w['left' if r['difference']>0 else 'right']+' '+amt(r['difference'])
    if key=='generic':
        paragraph=w['roomExample']
    else:
        index,copy={'valencia':(0,'valenciaInfo'),'oviedo':(1,'sanInfo'),'tokyo':(3,'tokyoInfo')}[key]
        paragraph=h(w[copy])+' <a href="'+h(refs[index])+'">'+h(names[index])+' ↗</a>'
    rows=''.join(f'<tr><th scope="row">{h(w[t])}</th><td>{a}</td><td>{b}</td></tr>'for t,a,b in table)
    subtitle=h(w[key+'Note'])
    return f'''<article id="{key}">
<div class="notes"><h3><a href="#{key}"><span>{i:02}</span> {h(w[key])}</a></h3>
<p>{subtitle}</p><p>{paragraph}</p></div>
<div class="worked">
<table><caption class="sr">{h(w[key])} · {h(w['calc'])}</caption>
<thead><tr><td></td><th scope="col">{h(w['hall'])}</th><th scope="col">{h(w['rent'])}</th></tr></thead>
<tbody>{rows}</tbody></table>
<div class="line"><strong>{h(answer)}</strong><span>{h(w['ceiling'])} <b>{amt(r['ceiling'])}</b></span></div>
<button type="button" class="apply" data-apply="{key}" hidden>{h(w['select'])} ↑</button></div>
</article>'''

def build_html(k):
    w=text(k)
    base=origin('en')
    p='../' if k!='en' else ''
    path=origin(k)
    i18n='\n'.join(f'<link rel="alternate" hreflang="{language(tag)}" href="{origin(tag)}">'for tag in words)
    languages=''.join(f'<a lang="{language(tag)}" hreflang="{language(tag)}" '+('aria-current="page" ' if tag==k else '')+f'href="{origin(tag)}">{value}</a>'for tag,value in name.items())
    comparison='https://catcasa.io'+('' if k=='zh'else'/'+('en' if k=='nl' else k))+'/guides/rent-comparison'
    photo=base+k+'.png'
    img=' · '.join(labels(k)[0])
    title=h(w['title'])+' | CatCasa'
    desc=h(w['intro'])
    ld={'@context':'https://schema.org','@type':'WebApplication','name':w['title'],'url':path,
        'inLanguage':language(k),'description':w['intro'],'image':photo,'operatingSystem':'Web',
        'applicationCategory':'EducationalApplication','isAccessibleForFree':True,'datePublished':stamp[:10],
        'publisher':{'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'},
        'citation':refs,'isPartOf':{'@type':'WebSite','name':'CatCasa Rental Data','url':SITE}}
    js=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    custom=["My figures","我填写的金额","I miei importi","Mis cifras","Os meus valores","Mes montants","Eigene Angaben","Eigen bedragen","自分の金額"][list(name).index(k)]
    opts='<option value="custom" disabled hidden>'+custom+'</option>'+''.join(f'<option value="{a}">{h(w[a])}</option>'for a in cases)
    currencies=''.join(f'<option>{c}</option>'for c in codes)
    snap=cases['generic']
    ans=compute(snap)
    show=lambda n:label(n,'EUR',k)
    def input_field(field):
        amount=field in money
        mode='decimal' if amount else 'numeric'
        val=num(snap[field],2 if amount else 0)
        if k not in ('en','ja','zh'):val=val.replace('.',',')
        help_id=('keptHelp ' if field=='kept' else '')+('units'if amount else 'limits')
        return f'''<label for="{field}"><span>{h(w[field])}</span>
<input id="{field}" required autocomplete="off" inputmode="{mode}" type="text" value="{val}" aria-describedby="{help_id}"></label>'''
    def summary_row(key,i):
        a=show(ans['a'][i])if i<3 else show(ans['hall'])
        b=show(ans['b'][i])if i<3 else show(ans['rent'])
        return f'<tr><th scope="row">{h(w[key])}</th><td id="a{i}">{a}</td><td id="b{i}">{b}</td></tr>'
    a_rows=''.join(summary_row(field,i)for i,field in enumerate(('fees','food','extras','totals')))
    examples='\n'.join(write_example(k,key,i)for i,key in enumerate(cases,1))
    return f'''<!doctype html>
<html lang="{language(k)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b2542">
<meta name="referrer" content="no-referrer">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{path}">
{i18n}
<link rel="alternate" hreflang="x-default" href="{base}">
<link rel="alternate" type="application/atom+xml" title="CatCasa" href="{SITE}studies.xml">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{path}">
<meta property="og:image" content="{photo}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{h(img)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{p}board.css">
<script type="application/ld+json">{js(ld)}</script>
<script type="application/json" id="data">{js({'w':w,'cases':cases,'money':money,'csv':csvtext().splitlines()[0]})}</script>
<script src="{p}board.js" defer></script>
</head>
<body>
<header><div class="wrap">
<a class="brand" href="{SITE}">CatCasa</a>
<nav aria-label="{h(w['language'])}">{languages}</nav></div></header>
<main class="wrap">
<div class="mast"><div class="over">{h(w['study'])} <span> / </span> <time datetime="{stamp[:10]}">{h(w['date'])}</time></div>
<h1>{h(w['heading'])}</h1>
<p>{desc}</p>
<div class="links"><a href="#compare">{h(w['lab'])} ↓</a><a href="#worked">{h(w['lessons'])}</a><a href="#method">{h(w['sources'])}</a></div>
</div>
<section id="compare" aria-labelledby="title" tabindex="-1">
<h2 id="title">{h(w['lab'])}</h2>
<a class="jump" href="#totals">{h(w['calc'])} ↓</a>
<noscript><p>{h(w['fallback'])}</p></noscript>
<div class="layout">
<div>
<fieldset id="fields" disabled><legend class="sr">{h(w['lab'])}</legend>
<div class="row">
<label for="scenario"><span>{h(w['pick'])}</span><select id="scenario" aria-describedby="notice">{opts}</select></label>
<label for="currency"><span>{h(w['currency'])}</span><select id="currency" aria-describedby="changeCurrency">{currencies}</select></label></div>
<p id="notice">{h(w['clearNote'])}</p>
<p id="example-note">{h(w['genericNote'])}</p>
<div class="row">{input_field('weeks')}{input_field('months')}</div>
<p id="limits"><span>1–104</span><span>1–24</span></p>
<p class="tip"><span id="changeCurrency">{h(w['currencyNote'])}</span> <span id="units">{h(w['decimal'])}</span></p>
<div class="row offers">
<fieldset><legend>{h(w['hall'])}</legend>{input_field('package')}{input_field('afood')}{input_field('aextra')}</fieldset>
<fieldset><legend>{h(w['rent'])}</legend>{input_field('monthly')}{input_field('bfood')}{input_field('bextra')}</fieldset>
</div>
<div class="kept">
{input_field('kept')}
<p id="keptHelp">{h(w['keptHelp'])}</p>
<button type="button" id="retain">{h(w['tryKept'])}</button>
</div>
<p>{h(w['bills'])}</p></fieldset>
</div>
<div class="pane" id="totals" tabindex="-1">
<p role="alert" id="error" hidden>{h(w['mistake'])}</p>
<div id="result">
<div class="lead" role="status" aria-atomic="true">
<div>{h(w['ceiling'])}</div>
<strong id="ceiling">{show(ans['ceiling'])}</strong>
<p id="reason">{h(w['threshold'])}</p>
<p id="verdict">{h(w['left'])} {show(ans['difference'])}</p>
</div>
<div class="sheet">
<table><caption>{h(w['calc'])}</caption>
<thead><tr><td></td><th scope="col">{h(w['hall'])}</th><th scope="col">{h(w['rent'])}</th></tr></thead>
<tbody>{a_rows}</tbody>
</table>
<p id="pre"><span>{h(w['other'])} · {h(w['rent'])}</span> <b id="before">{show(ans['hall']-ans['numerator'])}</b></p>
<p id="floor">{h(w['floor'])}</p>
<div class="links actions" hidden><button type="button" id="save">{h(w['save'])} ↓</button><button type="button" id="print">{h(w['print'])}</button></div>
</div></div>
<div class="links actions" hidden><a href="#compare" class="jump">↑ {h(w['back'])}</a><button type="button" id="reset">{h(w['clear'])}</button><a href="#method">{h(w['sources'])} ↓</a></div>
</div>
</div>
</section>
<section id="method" aria-labelledby="how">
<div><h2 id="how">{h(w['method'])}</h2><p>{h(w['rules'])}</p><p>{h(w['math'])}</p>
<p><a href="{src}">GitHub ↗</a> · <a href="{p}examples.csv" download>{h(w['examples'])} ↓</a></p></div>
<div class="office"><h3>{h(w['waive'])}</h3><p>{h(w['pomonaInfo'])} <a href="{h(refs[2])}">{h(names[2])} ↗</a></p><h3>{h(w['ask'])}</h3>
<blockquote>{h(w['sample'])}</blockquote></div></section>
<section id="worked" aria-labelledby="four">
<h2 id="four">{h(w['lessons'])}</h2>
<p>{h(w['keptTag'])} {h(w['warning'])}</p>
{examples}
</section>
<div class="links related">
<a href="#compare">↑ {h(w['back'])}</a>
<a href="{SITE}first-pay/{loc(k)}">{h(w['first'])} →</a>
<a href="{comparison}">{h(w['catalog'])} →</a>
</div>
</main>
<footer><div class="wrap"><a href="https://catcasa.io/">CatCasa</a> · <a href="{SITE}">CatCasa Rental Data</a> · <a href="{SITE}studies.xml">Atom</a></div></footer></body></html>
'''
def build():
    out.mkdir(parents=True,exist_ok=True)
    for file in ('board.css','board.js'):
        copyfile(root/file,out/file)
    (out/'examples.csv').write_text(csvtext())
    for k in words:
        target=sound(k)
        target.parent.mkdir(exist_ok=True)
        assert (out/(k+'.png')).stat().st_size>0
        target.write_text(build_html(k))

if __name__=='__main__':build()
