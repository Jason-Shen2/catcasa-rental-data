"""Render self-contained term budgets from immutable, aggregate inputs. No network."""
import csv
from decimal import Decimal
from fractions import Fraction
from html import escape
from io import StringIO
import json
from pathlib import Path
from urllib.parse import urlencode
from lease_bridge import anchor as rent_example
from rent_fit.build import read, OBS, SOURCE, SITE, TYPES, NAMES as CITIES

HERE = Path(__file__).resolve().parent
OUT = HERE.parent/'docs'/'term-budget'
HOME = 'https://jason-shen2.github.io/catcasa-rental-data/'
BASE = HOME+'term-budget/'
CODE = 'https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/term_budget'
DATE = '2026-12-28'
STAMP = DATE + 'T06:54:00Z'
EXAMPLES = json.loads((HERE/'examples.json').read_bytes())
LANGS = tuple(c['lang'] for c in EXAMPLES)
COPY = json.loads((HERE/'copy.json').read_bytes())
ECB = json.loads((HERE/'eur-reference.json').read_bytes())
RATES = dict(EUR='1', **ECB['units_per_euro'])
ZERO = ('JPY', 'KRW', 'ISK', 'IDR')
FIELDS = ('unit','a','ma','b','mb','w','fx')
NUMBERS = {
    'en': (',','.'), 'zh-Hans': (',','.'), 'zh-Hant': (',','.'),
    'fr': ('\u202f',','), 'de': ('’','.'), 'it': ('.',','), 'es': (',','.'),
    'pt-PT': ('\u00a0',','), 'ja': (',','.'), 'ko': (',','.'), 'id': ('.',','), 'nl': ('.',',')
}
LOCAL_MARKETS = {'es': ('valencia','madrid','barcelona','bilbao','seville'),
                 'de': ('munich','vienna','berlin','hamburg','dusseldorf','frankfurt-am-main','paris'),
                 'ja': ('tokyo','osaka','yokohama','fukuoka'), 'pt': ('lisbon','porto')}


def canonical(k):
    slug = EXAMPLES[k]['slug']
    return BASE + (slug+'/' if slug else '')


def esc(s):
    return escape(str(s), quote=True)


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')


def rows():
    r = read()
    # Same snapshot as rent_fit/eur.csv. The remaining 21 Tokyo ads are shared bedrooms.
    r['room','tokyo'] = dict(id='tokyo',country='JP',label='東京',type='room',n=73,
                             low=4100000,mid=4700000,high=5000000)
    assert len(r)==266 and sum(x['n'] for x in r.values())==32506
    assert len({v['id'] for v in r.values()})==194
    for row in r.values():
        row['currency'] = 'JPY' if row['country']=='JP' else 'EUR'
    return r


def precision(fx):
    return 0 if fx in ZERO else 2


def quantized(q,fx):
    # Exact ratio, nearest display unit with half ties up. No intermediate rounding.
    dec = precision(fx)
    n, d = (q.numerator*10**dec, q.denominator)
    units = (2*n+d)//(2*d)
    return f'{Decimal(units).scaleb(-dec):.{dec}f}'


def translated(amount,fx,lang):
    whole,point,frac = quantized(amount,fx).partition('.')
    group,sep = NUMBERS[lang]
    return f'{fx}\u00a0{int(whole):,}'.replace(',',group)+(sep+frac if point else '')


def spot(row,months,fx):
    return Fraction(row['mid']*months,100) * Fraction(RATES[fx])/Fraction(RATES[row['currency']])


def workbook(all_rows):
    out=StringIO()
    fields=['page','lang','unit','weeks','display_currency','rent_snapshot_utc','fx_date',
            'fx_per_eur','area_id','country','side','n','rent_currency','rent_currency_per_eur',
            'median_per_month','payments','total','per_study_week','absolute_difference','atlas','ecb']
    w=csv.writer(out,lineterminator='\n')
    w.writerow(fields)
    for k,c in enumerate(EXAMPLES):
        fx=c['fx']
        amounts=[spot(all_rows[c['unit'],c[t]],c['m'+t],fx) for t in 'ab']
        for j,t in enumerate('ab'):
            row=all_rows[c['unit'],c[t]]
            w.writerow([canonical(k),c['lang'],c['unit'],c['w'],fx,OBS,ECB['date'],RATES[fx],row['id'],
                        row['country'],t.upper(),row['n'],row['currency'],RATES[row['currency']],
                        quantized(Fraction(row['mid'],100),row['currency']),c['m'+t],quantized(amounts[j],fx),
                        quantized(amounts[j]/c['w'],fx),quantized(abs(amounts[0]-amounts[1]),fx),SOURCE+'.csv',ECB['pdf']])
    return out.getvalue()


def compact(row,lang,site,names):
    zone = row['id']
    label = row['label']
    display = names.get(zone, label)
    choice = (display+' · '+label if display!=label else label)+' · '+row['country']
    country = row['country']
    market = lang.split('-')[0] if zone in LOCAL_MARKETS.get(lang.split('-')[0],()) else site
    path = {'milan':'/explore','paris':'/paris'}.get(zone,'/cities/'+zone)
    q = {'term':'long'}
    if country!='JP':
        q['types'] = 'one-bedroom,multi-bedroom' if row['type']=='apartment' else row['type']
    q['lang'] = site
    return dict(**row,display=display,choice=choice,guide=SITE+'/'+market+'/'+zone,
                listings=SITE+path+'?'+urlencode(q))


def width(num,both):
    return str(round(10000*num/max(both))/100).rstrip('0').rstrip('.')+'%'


def build(k, all_rows):
    c = EXAMPLES[k]
    slug,lang,site,fx = (c[x] for x in ('slug','lang','site','fx'))
    target = lang.split('-')[0] if lang.split('-')[0] in ('zh','fr','it','es','pt','de','ja') else 'en'
    ui = COPY[lang]
    url = canonical(k)
    prefix = '../' if slug else ''
    names = {z:v[int(lang=='zh-Hans')] for z,v in CITIES.items()} if lang in ('en','zh-Hans') else {}
    if lang=='en':names['tokyo']='Tokyo'
    if lang=='zh-Hans':names['tokyo']='东京'
    names.update({c['a']:c['nameA'], c['b']:c['nameB']})
    data = [compact(row,lang,site,names) for row in all_rows.values()]
    data.sort(key=lambda r:(r['label'].casefold(),r['id']))
    chosen = {s:next(r for r in data if r['type']==c['unit'] and r['id']==c[s]) for s in 'ab'}
    amounts = {s:spot(chosen[s],c['m'+s],fx) for s in 'ab'}
    amt = lambda q,code=fx: translated(q,code,lang)
    quote = lambda r,p:amt(Fraction(r[p],100),r['currency'])
    def option(v,n,val):
        return '<option value="'+esc(v)+'"'+(' selected' if v==val else '')+'>'+esc(n)+'</option>'
    def select(field,options,value):
        return f'<select id="{field}">'+''.join(option(v,n,value) for v,n in options)+'</select>'
    def number(field,value,cap):
        return f'<input id="{field}" type="number" min="1" step="1" max="{cap}" value="{value}" required inputmode="numeric">'
    def make_card(s):
        r=chosen[s]
        cost=amounts[s]
        items=((x['id'],x['choice']) for x in data if x['type']==c['unit'])
        caption=ui['tokyo'] if r['country']=='JP' else ui['search']
        return f"""<section id="panel-{s}" aria-labelledby="label-{s}">
<div class="pick"><span class="tag" aria-hidden="true">{s.upper()}</span><label id="label-{s}" for="{s}">{s.upper()} · {ui['area']}</label>
{select(s,items,r['id'])}<label for="m{s}">{ui['months']}</label>{number('m'+s,c['m'+s],24)}</div>
<div class="sample"><span data-code>{esc(r['id'])}</span> · {ui['sample']} <span data-n>{r['n']}</span></div>
<dl class="meta"><dt>{ui['mid']}</dt><dd data-mid>{quote(r,'mid')}</dd>
<dt>{ui['range']}</dt><dd data-range>{quote(r,'low')} – {quote(r,'high')}</dd></dl>
<div class="charge"><span>{ui['total']}</span><strong data-total>{amt(cost)}</strong>
<div class="meter" aria-hidden="true"><span data-bar style="width:{width(cost,amounts.values())}"></span></div>
<div class="week"><span>{ui['weekly']}</span><b data-week>{amt(cost/c['w'])}</b></div></div>
<div class="links">{rent_example(lang,r["guide"],r["type"],c["m"+s],place=r["display"])}<a data-homes href="{esc(r['listings'])}" hreflang="{site}">{caption} ↗</a><a data-city href="{esc(r['guide'])}">{ui['city']} ↗</a></div>
</section>"""
    inputs={i:c[i] for i in FIELDS}
    # The client builds links only from the fixed origin and validated area/type keys.
    payload={'rows':data,'ui':{key:ui[key] for key in ('tokyo','search','error','warning','lower','equal','copied')},
             'rates':RATES,'zero':ZERO,'numbers':NUMBERS[lang],'defaults':inputs,
             'canonical':url,'snapshot':OBS,'fxDate':ECB['date'],'source':SOURCE+'.csv','ecb':ECB['pdf']}
    alternate='\n'.join(f'<link rel="alternate" hreflang="{x}" href="{canonical(i)}">' for i,x in enumerate(LANGS))
    locales=''.join(f'<a lang="{v["lang"]}" hreflang="{v["lang"]}" href="{canonical(i)}"'+(' aria-current="page"' if i==k else '')+'>'+v['name']+'</a>' for i,v in enumerate(EXAMPLES))
    winner=min(amounts,key=amounts.get)
    result=' · '.join((ui['lower'],winner.upper(),chosen[winner]['display']))
    short=ui['title']+' | CatCasa'
    image=url+'comparison.png'
    description=ui['intro']
    schema={'@context':'https://schema.org','@type':'WebPage','name':ui['h1'],'description':description,
            'url':url,'inLanguage':lang,'datePublished':DATE,'image':image,
            'author':{'@type':'Organization','name':'CatCasa','url':SITE+'/'},
            'isPartOf':{'@type':'WebSite','name':'CatCasa Rental Data','url':HOME},
            'citation':[SOURCE+'.csv',ECB['pdf']],'relatedLink':[chosen[t]['guide'] for t in 'ab']}
    extra=''
    if lang=='en':
        extra="""<div class="extra"><h3>What if my grant is £180 a week?</h3>
<p>Over 18 weeks that gives you £3,240. Five Milan payments use £3,076.64, leaving £163.36 before bills. Six Madrid payments cost £3,491.04, a shortfall of £251.04 on rent alone.</p>
<a href="#unit=room&amp;a=milan&amp;ma=5&amp;b=madrid&amp;mb=6&amp;w=18&amp;fx=GBP" data-gbp>Run the example in pounds ↑</a></div>"""
    atlas=SITE+'/'+target+'/rent-atlas'
    grant_lang,grant_label,grant_path={
        'en': ('en','Compare Erasmus+ grants and rent',''),
        'fr': ('fr','Bourse Erasmus+ et loyer','fr/'),
        'it': ('it','Borsa Erasmus+ e affitto','it/'),
        'nl': ('nl','Erasmus+ en kamerhuur','nl/'),
        'de': ('de','Erasmus+ Zuschuss und Miete','de/'),
        'zh-Hans': ('zh-Hans','Erasmus+ 交换补助和房租','zh/'),
        'es': ('es','Ayuda Erasmus+ y alquiler','es/'),
        'pt-PT': ('pt-PT','Bolsa Erasmus+ e renda','pt/'),
        'zh-Hant': ('zh-Hans','Erasmus+ 交換補助與房租（簡體中文）','zh/'),
        'ja': ('en','Erasmus+ 奨学金と家賃の比較（英語）',''),
        'ko': ('en','Erasmus+ 지원금과 월세 비교 (영어)',''),
        'id': ('en','Bandingkan dana Erasmus+ dan sewa (bahasa Inggris)','')
    }[lang]
    actual=SITE+('' if target=='zh' else '/'+target)+'/guides/rent-comparison'
    currencies=(set([fx])|{r['currency'] for r in chosen.values()})-{'EUR'}
    rate_text=' · '.join([f'{v} {RATES[v]}' for v in sorted(currencies)])
    if rate_text: rate_text = '1 EUR = '+rate_text
    else: rate_text = 'EUR → EUR'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(short)}</title>
<meta name="description" content="{esc(description)}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#073f36">
<link rel="canonical" href="{url}">
{alternate}
<link rel="alternate" hreflang="x-default" href="{BASE}">
<link rel="alternate" type="text/csv" href="{BASE}comparisons.csv" title="{ui['example']}">
<link rel="icon" href="{HOME}studio-or-room/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}term.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CatCasa">
<meta property="og:locale" content="{c['locale']}">
<meta property="og:title" content="{esc(ui['h1'])}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(description)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image}">
<meta name="twitter:image:alt" content="{esc(description)}">
<script type="application/ld+json">{js(schema)}</script>
<script type="application/json" id="data">{js(payload)}</script>
<script src="{prefix}term.js?v=rent1" defer></script>
</head>
<body>
<a class="skip" href="#compare">{ui['tools']} ↓</a>
<header><div class="wrap top"><a class="wordmark" href="{HOME}"><img src="{HOME}studio-or-room/mark.svg" width="34" height="34" alt="">CatCasa <span>{ui['mast']}</span></a>
<nav aria-label="{ui['language']}">{locales}</nav></div></header>
<main class="wrap">
<div class="intro">
<div class="overline">{ui['example']} <i></i> {c['nameA']} <span>×</span> {c['nameB']}</div>
<h1>{ui['h1']}</h1><p>{description}</p>
<a class="footnote" href="#method">{ui['snapshots']} · <time datetime="{OBS}">2026-12-26</time> <span> / </span> {ui['rates']} · 2026-12-24 ↓</a>
</div>
<div class="sheet" id="compare">
<div class="title"><h2>{ui['tools']}</h2><button type="button" id="reset" hidden>{ui['reset']} ↺</button></div>
<p class="settings">{ui['settings']}</p>
<noscript><p>{ui['nojs']}</p></noscript>
<fieldset id="fields" disabled aria-label="{ui['tools']}">
<div class="common">
<label>{ui['unit']}{select('unit',[(typ,ui[typ]) for typ in TYPES],c['unit'])}</label>
<label>{ui['fx']}{select('fx',[(v,v) for v in sorted(RATES)],fx)}</label>
<label>{ui['weeks']}{number('w',c['w'],104)}</label>
</div>
<div id="error" role="alert"></div>
<div id="warning" role="status"></div>
<div class="panels">
{make_card('a')}
{make_card('b')}
</div>
</fieldset>
<div id="summary" aria-live="polite" aria-atomic="true">
<span id="winner">{result}</span>
<div><span>{ui['diff']}</span><strong id="gap">{amt(abs(amounts['a']-amounts['b']))}</strong></div></div>
<div class="tail"><p class="limits">{ui['limits']}</p>
<p id="fx-line">{ui['rates']} · 2026-12-24 · <span>{rate_text}</span></p>
<div id="actions" hidden><button type="button" id="share">{ui['share']} ↗</button>
<button type="button" id="download">{ui['csv']} · CSV ↓</button><button type="button" id="print">{ui['print']}</button></div>
<div id="message" role="status"></div><label id="manual" hidden>{ui['manual']}<input type="text" readonly></label></div>
</div>
<article id="example"><div class="column">
<div class="overline">{ui['example']} <i></i> {c['nameA']} × {c['nameB']}</div>
<h2>{ui['lesson']}</h2>
<p>{ui['body']}</p><p>{ui['takeaway']}</p>
{extra}</div><div class="aside"><h3>{ui['prompt']}</h3>
<blockquote>{ui['ask']}</blockquote>
<a href="{actual}" hreflang="{target}">{ui['calc']} ↗</a>
</div></article>
<section id="method"><div><h2>{ui['method']}</h2><p>{ui['scope']}</p><p>{ui['math']}</p></div>
<div class="sources"><h3>{ui['raw']}</h3>
<p><a href="{atlas}" hreflang="{target}">CatCasa Rent Atlas</a> · 2026-12-26 UTC<br>
<a href="{SOURCE}.csv">{ui['snapshots']} · CSV</a> / <a href="{SOURCE}.meta.json">JSON</a></p>
<p><a href="{ECB['pdf']}">European Central Bank · {ui['rates']} · PDF</a><br>2026-12-24 · <a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html">ECB</a></p>
<p><a href="{HOME}erasmus-rent/{grant_path}" hreflang="{grant_lang}">{grant_label} · 2026/27 ↗</a></p>
<p><a href="{prefix}comparisons.csv" download>12 × {ui['example']} · CSV ↓</a><br>
<a href="{CODE}">GitHub · Python / JavaScript</a>
</p></div></section>
</main><footer><div class="wrap">
<p>{ui['cite']} · CatCasa, <a href="{url}"><cite>{ui['title']}</cite></a>, <time datetime="{DATE}">{DATE}</time>.</p>
<a href="#compare">{ui['tools']} ↑</a></div></footer>
</body>
</html>
"""


def publish():
    all_rows=rows()
    assert len(LANGS)==len(set(LANGS))==len(COPY)==12
    assert len({canonical(i) for i in range(12)})==12
    assert len(RATES)==30 and ECB['base']=='EUR' and ECB['date']=='2026-12-24'
    for c in EXAMPLES:
        assert all(0<c['m'+s]<=24 and (c['unit'],c[s]) in all_rows for s in 'ab')
        assert c['a']!=c['b'] and c['fx'] in RATES and 1<=c['w']<=104
        assert COPY[c['lang']].keys()==COPY['en'].keys()
    OUT.mkdir(exist_ok=True,parents=True)
    for k,c in enumerate(EXAMPLES):
        folder=OUT/c['slug']
        folder.mkdir(exist_ok=True)
        (folder/'index.html').write_text(build(k,all_rows),encoding='utf8')
    (OUT/'comparisons.csv').write_text(workbook(all_rows),encoding='utf8')
    return [canonical(i) for i in range(len(EXAMPLES))]


if __name__=='__main__':
    print(*publish(),sep='\n')
