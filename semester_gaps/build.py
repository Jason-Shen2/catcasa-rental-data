"""Publish five parallel readings of the 2026–27 exchange calendars."""
import csv
from datetime import date
from html import escape
from io import StringIO
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'docs'/'semester-gaps'
HOME='https://jason-shen2.github.io/catcasa-rental-data/'
BASE=HOME+'semester-gaps/'
SOURCE='https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/semester_gaps'
SITE='https://catcasa.io'
LANGS=('en','fr','de','zh-Hans','nl')
SLUGS=('','fr/','de/','zh/','nl/')
NAMES=('English','Français','Deutsch','中文','Nederlands')
LOCALES=('en_GB','fr_BE','de_DE','zh_CN','nl_BE')
COPY=json.loads((HERE/'copy.json').read_bytes())
REFS=json.loads((HERE/'references.json').read_bytes())
CASES=json.loads((HERE/'cases.json').read_bytes())
DEFAULT_RATE=60
DEFAULT_FEE=10
ORIGINAL='2026-12-27'
DATE='2027-01-01'
BILLING='billing-access.csv'
DOWNLOAD='semester-dates.csv'
FIELDS=('start','end','key','check')

def esc(value):
    return escape(str(value),quote=True)
def js(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def canonical(k):return BASE+SLUGS[k]
def iso(when):return when.isoformat()
def gap(dates,night=DEFAULT_RATE,charge=DEFAULT_FEE):
    a,b,c,d=[date.fromisoformat(v) for v in dates]
    assert a<b and c<d and night>=0 and charge>=0
    early=max(0,(min(c,b)-a).days)
    late=max(0,(b-max(d,a)).days)
    covered=max(0,(min(b,d)-max(a,c)).days)
    total=(b-a).days
    assert early+late+covered==total
    uncovered=early+late
    count=int(early>0)+int(late>0)
    return {'all':total,'early':early,'covered':covered,'late':late,'bookings':count,'gaps':uncovered,
            'price':uncovered*night+count*charge}

def source_name(key,k):
    language=('en','fr','de','zh','nl')[k]
    found=REFS['editions'].get(language,{}).get(key)
    return (found or REFS['sources'][key],language if found else REFS['languages'].get(key,'en'))
def show(value,k):
    d=date.fromisoformat(value)
    return (d.strftime('%d %b %Y'),d.strftime('%d/%m/%Y'),d.strftime('%d.%m.%Y'),f'{d.year}年{d.month}月{d.day}日',d.strftime('%d-%m-%Y'))[k]
def link_ref(key,k):
    url,lang=source_name(key,k)
    label=REFS['titles'][key][k]
    suffix=f' ({lang.upper()})' if lang!=LANGS[k] else ''
    return f'<a href="{esc(url)}" hreflang="{lang}">{esc(label+suffix)} ↗</a>'
def amt(x,k):return ('€'+str(x)) if k in (0,3) else ('€ '+str(x) if k==4 else str(x)+' €')
def window(dates,k):
    return ' → '.join(f'<time datetime="{d}">{show(d,k)}</time>' for d in dates)
def csv_export():
    out=StringIO(newline='')
    write=csv.writer(out,lineterminator='\n').writerow
    write(['example','campus','example_arrival','example_departure','room_first_night','room_check_out','room_dates_basis',
           'nights_needed','covered','before','after','extra_nights','extra_bookings','example_nightly_eur','example_per_booking_eur','example_extra_eur','housing_reference','calendar_reference'])
    for case in CASES:
        g=gap(case['dates'])
        write([case['id'],case['campus'],*case['dates'],case['basis'],g['all'],g['covered'],g['early'],g['late'],g['gaps'],g['bookings'],
               DEFAULT_RATE,DEFAULT_FEE,g['price'],*[REFS['sources'][key] for key in case['sources'][:2]]])
    return out.getvalue()

def overlap_charge(case):
    if 'billed' not in case:
        return None
    a,b,c,d=map(date.fromisoformat,case['dates'])
    first,last=map(date.fromisoformat,case['billed'])
    assert first<=c<d<=last
    due=max(0,(min(b,last)-max(a,first)).days)
    result=due-gap(case['dates'])['covered']
    assert 0<=result<=gap(case['dates'])['gaps']
    return result

def access_table(k,t):
    cols=['load','access','gaps','diff']
    head=''.join(f'<th scope="col">{esc(t[key])}</th>' for key in cols)
    body=''
    for case in CASES:
        n=overlap_charge(case)
        dates=case['dates']
        body+=f"""<tr>
<th scope="row"><a href="#{case['id']}">{esc(case['title'][k])}</a></th>
<td><time datetime="{dates[2]}">{show(dates[2],k)}</time></td>
<td>{gap(dates)['gaps']}</td><td>{n if n is not None else '—'}</td></tr>"""
    return f"""<section id="access" aria-labelledby="access-title">
<h2 id="access-title">{esc(t['matrix'])}</h2><p>{esc(t['teaser'])}</p>
<div role="region" tabindex="0" aria-labelledby="access-title" class="scroll-table">
<table aria-labelledby="access-title" aria-describedby="period-hint"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
</div>
<p class="hint" id="period-hint">{esc(t['unpriced'])}</p>
</section>"""

def access_csv():
    out=StringIO(newline='')
    write=csv.writer(out,lineterminator='\n').writerow
    write(['example','location','example_arrival','example_departure','assumed_first_access','assumed_check_out',
           'access_basis','billed_start_if_known','billed_end_if_known','before','after','nights_to_arrange',
           'of_which_within_billed_period_if_known','reference_1','reference_2','reference_3','reference_4','study'])
    for case in CASES:
        g=gap(case['dates'])
        links=[REFS['sources'][key] for key in case['sources']]
        assert 2<=len(links)<=4
        write([case['id'],case['campus'],*case['dates'],case['basis'],*case.get('billed',('','')),
               g['early'],g['late'],g['gaps'],overlap_charge(case),
               *links,*(['']*(4-len(links))),BASE+'#'+case['id']])
    return out.getvalue()

def build(k):
    lang=LANGS[k]
    part=SLUGS[k]
    prefix='../' if part else './'
    url=canonical(k)
    slug=('en','fr','de','zh','nl')[k]
    t={a:b[k] for a,b in COPY.items()}
    first=CASES[0]
    alternate=''.join(f'<link rel="alternate" hreflang="{code}" href="{canonical(j)}">\n' for j,code in enumerate(LANGS))
    nav=''.join(f'<a lang="{code}" hreflang="{code}" href="{canonical(j)}"'+(' aria-current="page"' if j==k else '')+f'>{NAMES[j]}</a>' for j,code in enumerate(LANGS))
    citation_list=list(dict.fromkeys(source_name(key,k)[0] for s in CASES for key in s['sources']))
    image=BASE+'cover-'+slug+'.png'
    ld={'@context':'https://schema.org','@type':'WebPage','name':t['title'],'description':t['summary'],'url':url,'inLanguage':lang,
        'datePublished':DATE if k==4 else ORIGINAL,'dateModified':DATE,'author':{'@type':'Organization','name':'CatCasa','url':SITE+'/'},
        'citation':citation_list,'image':image,
        'mainEntity':{'@type':'WebApplication','name':t['short'],'url':url+'#plan','inLanguage':lang,
                      'applicationCategory':'EducationalApplication','operatingSystem':'Web','isAccessibleForFree':True}}
    presets=''.join(f'<option value="{case["id"]}">{esc(case["title"][k])}</option>' for case in CASES)
    sources=' · '.join(link_ref(key,k) for key in first['sources'][:2])
    def field(id,value,calendar=True):
        attrs='type="date" min="2000-01-01" max="2099-12-31"' if calendar else 'type="text" inputmode="decimal" maxlength="10"'
        return f'<label for="{id}">{esc(t[id])}<input {attrs} id="{id}" value="{value}" required autocomplete="off"></label>'
    def row(case):
        id=case['id']
        dates=case['dates']
        g=gap(dates)
        links=''.join(link_ref(key,k) for key in case['sources'])
        return f'''<article id="{id}">
<div class="id"><p>{esc(case['label'][k])}</p><h3>{esc(case['title'][k])}</h3><p>{esc(case['campus'])}</p></div>
<div class="analysis"><p>{esc(case['facts'][k])}</p>
<dl class="intervals">
<div><dt>{esc(t['calculated'])}</dt><dd>{window(dates[:2],k)}</dd></div>
<div><dt>{esc(t['residence'])}</dt><dd>{window(dates[2:],k)}</dd></div>
</dl>
<p>{esc(case['example'][k])}</p>
<p class="calculation">{esc(t['gaps'])} <b>{g['gaps']}</b> · {g['gaps']} × {amt(60,k)} + {g['bookings']} × {amt(10,k)} = <b>{amt(g['price'],k)}</b></p>
<h4>{esc(t['ask'])} · {case['askLang'].upper()}</h4>
<blockquote lang="{case['askLang']}">{esc(case['ask'])}</blockquote>
<div class="refs">{links}</div>
<div class="pick">{market(case['market'],True)}<button type="button" hidden data-example="{id}">{esc(t['jump'])} ↑</button><a href="{url}#{id}">{esc(t['copy'])}</a></div></div>
</article>'''
    cities={
        'bruxelles':('Brussels','Bruxelles','Brüssel','布鲁塞尔','Brussel'),
        'munich':('Munich','Munich','München','慕尼黑','München'),
        'leuven':('Leuven','Louvain (Leuven)','Leuven','鲁汶','Leuven'),
        'dresden':('Dresden','Dresde','Dresden','德累斯顿','Dresden'),
        'lille':('Lille','Lille','Lille','里尔','Rijsel (Lille)'),
        'vienna':('Vienna','Vienne','Wien','维也纳','Wenen'),
        'madrid':('Madrid','Madrid','Madrid','马德里','Madrid'),
        'lisbon':('Lisbon','Lisbonne','Lissabon','里斯本','Lissabon'),
        'padua':('Padua','Padoue','Padua','帕多瓦','Padua')
    }
    def destination(code):
        locale='en' if k==4 or (k==2 and code not in ('vienna','munich','dresden')) else slug
        return dict(href=f'{SITE}/{locale}/{code}',name=cities[code][k]+(' (EN)' if locale!=slug else ''),
                    lang='zh-Hans' if locale=='zh' else locale)
    def market(code,action=False):
        dest=destination(code)
        return f'<a href="{esc(dest["href"])}" hreflang="{dest["lang"]}">{esc(t["see"]+" · " if action else "")}{esc(dest["name"])}</a>'
    data={'labels':{key:t[key] for key in ('outside','sample','changed','clear','bad','more','less','equal')},
          'night':DEFAULT_RATE,'fee':DEFAULT_FEE,
          'cases':[{'id':v['id'],'title':v['title'][k],'label':v['label'][k],'dates':v['dates'],
                    'market':destination(v['market']),'earlier':v.get('earlier',v['dates'][0])} for v in CASES]}
    labels=('early','covered','late')
    result=gap(first['dates'])
    bars=''.join(f'<i style="width:{100*result[key]/result["all"]:.4f}%"></i>' for key in labels)
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(t['title'])}</title><meta name="description" content="{esc(t['summary'])}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{url}">{alternate}<link rel="alternate" hreflang="x-default" href="{BASE}">
<link rel="alternate" type="text/csv" href="{BASE}{DOWNLOAD}" title="{esc(t['download'])}">
<link rel="alternate" type="text/csv" href="{BASE}{BILLING}" title="{esc(t['ledger'])}">
<link rel="alternate" type="application/atom+xml" href="{HOME}studies.xml" title="CatCasa">
<meta property="og:site_name" content="CatCasa"><meta property="og:type" content="article">
<meta property="og:url" content="{url}"><meta property="og:locale" content="{LOCALES[k]}">
<meta property="og:title" content="{esc(t['h1'])}"><meta property="og:description" content="{esc(t['summary'])}">
<meta property="og:image" content="{image}"><meta property="og:image:alt" content="{esc(t['intro'])}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{prefix}plan.css">
<script type="application/ld+json">{js(ld)}</script>
<script src="{prefix}plan.js" defer></script>
</head><body>
<a href="#plan" class="skip">{esc(t['compare'])}</a>
<header class="box"><a class="brand" href="{HOME}">CatCasa</a><a href="{HOME}">{esc(t['research'])}</a>
<nav aria-label="Language">{nav}</nav></header>
<main class="box">
<div class="lead">
<p class="kicker">{esc(t['period'])}</p>
<h1>{esc(t['h1'])}</h1>
<p>{esc(t['intro'])}</p><p class="refs">{sources}</p>
</div>
<section id="plan" class="plan" tabindex="-1" aria-labelledby="main-label">
<div class="left">
<h2 id="main-label">{esc(t['dates'])}</h2>
<p>{esc(t['note'])}</p>
<div class="fields" hidden>
<label for="school">{esc(t['load'])}<select id="school">{presets}</select></label>
<div class="pair"><h3>{esc(t['yourStay'])}</h3>{field('start',first['dates'][0])}{field('end',first['dates'][1])}</div>
<div class="pair"><h3>{esc(t['home'])}</h3>{field('key',first['dates'][2])}{field('check',first['dates'][3])}</div>
<div class="pair cost">{field('night',60,False)}{field('fee',10,False)}</div>
<p class="hint">{esc(t['hint'])}</p>
<div class="tools"><button type="button" id="reset">{esc(t['reset'])}</button>
<button type="button" id="print">{esc(t['print'])}</button></div>
<p class="hint">{esc(t['private'])}</p>
</div>
<p id="nojs">{esc(t['nojs'])}</p>
</div>
<div class="right">
<div class="receipt" aria-live="polite" aria-atomic="true">
<p class="kicker" id="caption">{esc(t['sample'])}</p>
<h3 id="chosen">{esc(first['title'][k])}</h3><p id="notice">{esc(first['label'][k])}</p>
<p id="error" hidden>{esc(t['bad'])}</p>
<div id="outcome">
<div class="major"><p>{esc(t['gaps'])}<strong id="gaps">1</strong></p>
<p>{esc(t['price'])}<strong id="price">{amt(70,k)}</strong></p></div>
<p id="bill">1 × {amt(60,k)} + 1 × {amt(10,k)}</p>
<p class="hint">{esc(t['formula'])}</p>
<div class="bar" aria-hidden="true">{bars}</div>
<dl class="breakdown">{''.join(f'<div><dt>{esc(t[key])}</dt><dd id="{key}">{result[key]}</dd></div>' for key in labels+('all',))}</dl>
<div id="ranges"><h4>{esc(t['range'])}</h4>
<p id="early-gap" hidden></p><p id="late-gap">{window(['2027-06-25','2027-06-26'],k)}</p></div>
<p id="warning" hidden></p>
</div></div>
<section id="early-offer" aria-labelledby="offer-heading" hidden>
<h3 id="offer-heading">{esc(t['bring'])}</h3>
<p class="hint" id="quote-hint">{esc(t['quoteHint'])}</p>
<div class="pair">
<label for="proposed">{esc(t['proposed'])}<input type="date" id="proposed" autocomplete="off" aria-describedby="quote-hint quote-error"></label>
<label for="premium">{esc(t['premium'])}<input type="text" id="premium" value="0" inputmode="decimal" maxlength="10" autocomplete="off" aria-describedby="quote-hint quote-error"></label>
</div>
<p id="quote-error" role="alert" hidden>{esc(t['quoteBad'])}</p>
<div id="quote-result" role="status" aria-atomic="true">
<dl class="intervals">
<div><dt>{esc(t['remain'])}</dt><dd id="remaining"></dd></div>
<div><dt>{esc(t['cutoff'])}</dt><dd id="break-even"></dd></div>
<div><dt>{esc(t['totalOffer'])}</dt><dd id="final-cost"></dd></div>
<div><dt id="difference-label"></dt><dd id="difference"></dd></div>
</dl></div>
<p class="hint">{esc(t['explain'])}</p>
</section>
<div class="next-city" hidden id="city-line"><a id="city-href" href="{destination(first['market'])['href']}">{esc(t['see'])} · <span id="city-name"></span> ↗</a></div>
<a id="data-link" href="#brussels-june">{esc(t['read'])} ↓</a>
<p class="hint">{esc(t['endnote'])}</p>
</div>
</section>
{access_table(k,t)}
<section id="examples"><h2>{esc(t['cases'])}</h2><p>{esc(t['endnote'])}</p>
{''.join(row(case) for case in CASES)}</section>
<section id="method">
<div><h2>{esc(t['method'])}</h2>
<div class="downloads"><a href="{prefix}{DOWNLOAD}" download>{esc(t['download'])}</a>
<a href="{prefix}{BILLING}" download>{esc(t['ledger'])}</a>
<a href="{SOURCE}">{esc(t['sourcecode'])} ↗</a></div></div>
<div><p>{esc(t['how'])}</p><p>{esc(t['limit'])}</p>
<p class="credit"><b>{esc(t['cite'])}</b><br>CatCasa, <cite>{esc(t['short'])}</cite>, <time datetime="{DATE}">{esc(t['date'])}</time>. <a href="{url}">{url}</a></p></div>
</section>
<section id="next"><h2>{esc(t['links'])}</h2><p>{esc(t['cityHint'])}</p>
<div class="refs">{''.join(market(code) for code in cities)}
<a href="{SITE}{'/en' if k==4 else '/'+slug if k!=3 else ''}/guides/rent-comparison">{esc(t['budget'])}{' (EN)' if k==4 else ''}</a>
<a href="{HOME}exam-rent/{part}">{esc(t['exam'])}</a></div></section>
</main>
<footer class="box"><a class="brand" href="{HOME}">CatCasa</a><a href="#plan">{esc(t['compare'])} ↑</a>
<a href="#method">{esc(t['method'])}</a></footer>
<script type="application/json" id="config">{js(data)}</script>
</body></html>
'''

def publish():
    assert len({case['id'] for case in CASES})==14
    assert all(len(v)==len(LANGS) for v in COPY.values())
    assert [gap(c['dates'])['gaps'] for c in CASES]==[1,1,2,3,4,7,35,28,8,8,26,5,10,8]
    OUT.mkdir(exist_ok=True,parents=True)
    for k,slug in enumerate(SLUGS):
        path=OUT/slug
        path.mkdir(exist_ok=True)
        (path/'index.html').write_text(build(k),encoding='utf8')
    (OUT/DOWNLOAD).write_text(csv_export(),encoding='utf8')
    (OUT/BILLING).write_text(access_csv(),encoding='utf8')
    return [canonical(i) for i in range(len(LANGS))]

if __name__=='__main__':
    print(*publish(),sep='\n')
