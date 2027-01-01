"""Static exchange housing study. Scripts only recalculate numbers on the device."""
from .model import *
from .cards import alt
from collections import Counter

def data(item):
    return json.dumps(item,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def tag(name_,value):return '<'+name_+'>'+h(value)+'</'+name_+'>'
def lines(t):return SITE+'tokyo-lines/'+path(reader(t))+'#compare'
def listings(t):return HOST+'/cities/tokyo?term=long&lang='+({'zh-hant':'zh','ko':'en','ja':'en'}.get(t,t))
def img(t):return base+'waseda-'+t+'.png'
def pct(n,scale=120000):return f'{100*n/scale:.6f}%'
def nav(t,v):
    return ''.join(f'<a href="{origin(k)}" lang="{language(k)}" hreflang="{language(k)}"'+(' aria-current="page"'if t==k else '')+'>'+h(label)+'</a>' for k,label in name.items())
def item(label,v,field=''):
    live=f' data-value="{field}"' if field else ''
    return f'<div><dt>{h(label)}</dt><dd{live}>{h(v)}</dd></div>'
def breakdown(w,k,r):
    b=w['detail']
    p=prices[k]
    monthly=item(b[1],span(p['rent']))+item(b[2],fmt(p['utilities']))
    if 'service'in p:monthly+=item(b[3],fmt(p['service']))
    if 'power'in p:monthly+=item(b[4],fmt(power),'electricity')
    fees=''.join(item(b[i],fmt(p[key])) for i,key in enumerate(fixed,5) if key in p)
    return f'''<dl>{monthly}{item(b[9],span(r['monthly']),'monthly')}</dl>
<dl>{fees}{item(b[10],fmt(r['other']))}</dl>'''
def report(w):
    n=Counter(numbers(k)['category'] for k in keys)
    b=w['report']
    return ''.join(item(b[i],str(n[cat]),cat)for i,cat in enumerate(('under','partial','over'),2))
def residence(t,w,i):
    group=keys[i*2:i*2+2]
    m=max(numbers(k)['monthly'][1] for k in group)
    e=w['caps']
    comparison=e[1 if m<budget else 2]+' '+fmt(abs(m-budget))if m!=budget else e[3]
    parts=[]
    for j,k in enumerate(group):
        n=numbers(k)
        lo,hi=n['monthly']
        kind=n['category']
        state=w['report'][{'under':2,'partial':3,'over':4}[kind]]
        parts.append(f'''<div class="price" data-code="{k}" data-state="{kind}">
<div class="room"><h4>{h(w['rooms'][i*2+j])}</h4><span class="state">{h(state)}</span></div>
<div class="meter" aria-hidden="true"><i style="left:{pct(lo)};width:{pct(hi-lo)}"></i></div>
<strong data-value="monthly">{span(n['monthly'])}</strong>
</div>''')
    return f'''<section class="hall" data-hall="{i}" aria-labelledby="name-{i}">
<div class="hall-name"><h3 id="name-{i}">{h(w['dorms'][i])}</h3>
<div class="maximum">{h(e[0])} <b>{fmt(m)}</b></div>
<div class="margin">{h(comparison)}</div></div>
<div class="points">{''.join(parts)}</div></section>'''
def row(w,i):
    k=keys[i]
    n=numbers(k)
    label=h(w['dorms'][i//2])+' · '+h(w['rooms'][i])
    b=w['detail']
    return f'''<details data-code="{k}"><summary>
<span class="pair">{label}<span class="cue">{h(b[12])}</span></span>
<span><span class="cue">{h(b[10])}</span>{fmt(n['other'])}</span>
<span><span class="cue">{h(b[11])}</span><b data-value="four">{span(n['four'])}</b></span>
</summary><div class="inside">{breakdown(w,k,n)}</div></details>'''
def page(t):
    w=text(t)
    title=h(w['title'])+' | CatCasa'
    intro=h(w['intro'])
    url=origin(t)
    public=links(t)
    lang=language(t)
    ogalt=h(alt(t))
    hreflangs=''.join(f'<link rel="alternate" hreflang="{language(k)}" href="{origin(k)}">\n'for k in tags)
    article={'@context':'https://schema.org','@type':'Article','@id':url+'#article',
             'url':url,'headline':w['h1'],'description':w['intro'],'mainEntityOfPage':url,
             'author':PUBLISHER,'publisher':PUBLISHER,'image':img(t),'inLanguage':lang,
             'datePublished':stamp,'dateModified':stamp,'citation':public}
    b,d,s,f=w['dates'],w['detail'],w['sources'],w['form']
    chunks=zip(('budget','fees','dates','method'),w['nav'][1:])
    jump=''.join(f'<a href="#{i}">{h(label)}</a>'for i,label in chunks)
    menu=''.join(residence(t,w,i)for i in range(3))
    fee_rows=''.join(row(w,i)for i in range(6))
    refs=''.join(f'<li><a href="{h(address)}">{h(label)}</a></li>'for address,label in zip(public,[s[2],*w['dorms'],*s[3:6]]))
    options={'prices':prices,'labels':w['report'],'diff':w['caps']}
    result=f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{intro}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#142949">
<link rel="canonical" href="{url}">
{hreflangs}<link rel="alternate" hreflang="x-default" href="{base}">
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="CatCasa">
<meta property="og:description" content="{intro}">
<meta property="og:image" content="{img(t)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{ogalt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img(t)}">
<meta name="twitter:image:alt" content="{ogalt}">
<link rel="stylesheet" href="{prefix(t)}dorms.css">
<script type="application/ld+json">{data(article)}</script>
<script id="scenario" type="application/json">{data(options)}</script>
<script defer src="{prefix(t)}dorms.js"></script>
</head>
<body>
<header><div class="mast"><a class="logo" href="{SITE}">CatCasa</a>
<nav class="languages" aria-label="{h(w['nav'][0])}">{nav(t,w)}</nav></div></header>
<main>
<div class="intro"><div class="lead">
<p class="date">{h(w['kicker'])}</p>
<h1>{h(w['h1'])}</h1>
<p class="answer">{intro}</p>
<div class="jumps">{jump}</div>
</div>
<aside><span aria-hidden="true">¥</span><p>{h(w['hook'])}</p></aside></div>
<section class="compare" id="budget" aria-labelledby="month">
<h2 id="month">{h(f[0])}</h2>
<p>{h(w['hint'])}</p>
<div class="inputs" hidden>
<div class="fields"><label>{h(f[1])}<input id="cap" inputmode="numeric" autocomplete="off" value="{budget}" aria-describedby="invalid"></label>
<label>{h(f[2])}<input id="power" inputmode="numeric" autocomplete="off" value="{power}" aria-describedby="invalid"></label>
<button type="button" id="reset">{h(f[3])}</button></div>
<p class="cue">{h(f[5])}</p><p role="alert" id="invalid" hidden>{h(f[4])}</p>
</div>
<div id="results">
<div role="status" aria-live="polite" aria-atomic="true">
<p class="running">{h(w['report'][0])} <b data-value="cap">{fmt(budget)}</b> <span>·</span> {h(w['report'][5])} <b data-value="electricity">{fmt(power)}</b></p>
<dl class="summary">{report(w)}</dl></div>
<p class="cue">{h(w['caps'][4])}</p>
{menu}
</div>
<p class="explainer">{h(w['assume'])} <a href="{public[0]}">{h(s[2])}</a></p>
</section>
<section id="fees" aria-labelledby="fee-title"><h2 id="fee-title">{h(d[0])}</h2>
<p>{h(w['example'])}</p><div id="breakdown">{fee_rows}</div></section>
<section id="dates" aria-labelledby="when"><h2 id="when">{h(b[0])}</h2>
<dl class="window"><div><dt>{h(b[1])}</dt><dd><time datetime="2027-01-25T10:00:00+09:00">{h(w['day'][0])} <b>10:00</b></time></dd></div>
<div><dt>{h(b[2])}</dt><dd><time datetime="2027-02-05T10:00:00+09:00">{h(w['day'][1])} <b>10:00</b></time></dd></div></dl>
<p>{h(b[3])}</p>
<div class="actions"><a href="{public[4]}">{h(b[5])}</a><a download href="application.ics">{h(b[4])}</a></div>
<p>{h(w['eligibility'])} <a href="{public[5]}">{h(s[4])}</a></p>
<p>{h(w['result'])} <a href="{public[6]}#anc_73">{h(s[5])}</a></p>
<h3 id="august">{h(w['last'][0])}</h3>
<p>{h(w['last'][1])}</p>
<h3>{h(b[6])}</h3>
<blockquote>{h(w['ask'])}</blockquote>
{'' if t=='ja'else '<blockquote lang="ja">'+h(text('ja')['ask'])+'</blockquote>'}
</section>
<section class="plan" aria-labelledby="other"><h2 id="other">{h(w['more'][0])}</h2>
<p>{h(w['more'][4])}</p>
<div class="actions"><a href="{market(t)}#waseda-application">{h(w['more'][1])}</a>
<a href="{h(listings(t))}">{h(w['more'][2])}</a><a href="{lines(t)}">{h(w['more'][3])}</a></div></section>
<section id="method" aria-labelledby="notes"><h2 id="notes">{h(s[0])}</h2>
<p>{h(s[1])}</p><ul>{refs}</ul>
<p>{h(s[9])}</p><div class="actions files"><a download href="{prefix(t)}waseda-example.csv">{h(s[6])}</a>
<a href="{PROJECT}/tree/main/waseda_exchange">{h(s[7])}</a></div>
</section>
</main>
<footer><a href="{SITE}">{h(s[8])}</a> <span>·</span> <time datetime="{checked}">{checked}</time></footer>
</body>
</html>
'''
    return display(t,result)
def build():
    out.mkdir(exist_ok=True)
    for asset in ('dorms.css','dorms.js'):
        (out/asset).write_bytes((HERE/asset).read_bytes())
    (out/'waseda-example.csv').write_text(csvdata())
    for t in tags:
        assert (out/('waseda-'+t+'.png')).is_file()
        target=sound(t)
        target.parent.mkdir(exist_ok=True)
        target.write_text(page(t))
        (target.parent/'application.ics').write_bytes(ics(t,text(t)).encode())
    return len(tags)
if __name__=='__main__':print(build())
