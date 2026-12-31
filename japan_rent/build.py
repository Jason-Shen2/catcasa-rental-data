"""Static answers and a local budget check. Run python3 -B -m japan_rent.build."""
from html import escape as esc
from .model import (HERE,ROOT,HOST,OUT,SAMPLE,ROWS,CAPS,LABELS,SITE,NAMES,KEYWORD,CASE,JASSO,
                    label, city_name, source, origin, dest, locale, guide_lang,map_lang,
                    hits, guide, example, money, lead, spreadsheet, key, validate)
import json

def payload(d):
    return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e')

def facts(tag):
    t=LABELS[tag]
    return t['about'].format(all=SAMPLE['visibleLongTerm'],units=SAMPLE['sampledFurnished'])

def document(tag):
    t=LABELS[tag]
    main=origin(tag)
    identity=ROOT+'#dataset'
    provider,url=source(tag)
    download=[dict(**{'@type':'DataDownload'},contentUrl=ROOT+'starting-rents.'+kind,encodingFormat=mime)
              for kind,mime in [('csv','text/csv'),('json','application/json')]]
    entry={'@context':'https://schema.org','@graph':[
        {'@type':'WebPage','@id':main+'#page','url':main,'name':t['title'],
         'inLanguage':locale(tag),'description':lead(tag),'dateModified':SAMPLE['endUTC'][:10],
         'mainEntity':{'@id':identity},'image':ROOT+tag+'.png','citation':[url,JASSO]},
        {'@type':'Dataset','@id':identity,'identifier':identity,
         'name':'CatCasa · Japan · Monthly asking rent thresholds for furnished apartments and bedrooms · 2026-12-31',
         'url':ROOT,'description':facts(tag),'distribution':download,'temporalCoverage':'2026-12-31',
         'spatialCoverage':[{'@type':'City','name':n['en']+', Japan'}for n in NAMES.values()],
         'measurementTechnique':'Public long-term ads by XROSS HOUSE on CatCasa. One count per listing ID, using starting rent before extra charges.',
         'variableMeasured':['Monthly starting rent (JPY)','Count of listings at or below each monthly rent ceiling'],
         'creator':{'@type':'Organization','name':'CatCasa','url':HOST+'/'}}]}
    return payload(entry)

def menu(lang,current):
    links=[]
    for tag,t in LABELS.items():
        code=locale(tag)
        name=esc(t['variant'])
        if lang==tag:
            links.append(f'<span aria-current="page" lang="{code}">{name}</span>')
        else:
            links.append(f'<a hreflang="{code}" lang="{code}" href="{origin(tag)}">{name}</a>')
    heading=esc(LABELS[lang]['language']) + ' · ' + esc(current)
    return f'<details class="editions"><summary>{heading}</summary><div>{"".join(links)}</div></details>'

def number(tag, amount):
    return money(tag,amount).replace('¥','').replace('円','').replace('\u00a0JPY','')

def directory(tag):
    headers=''.join(f'<th scope="col">≤ {number(tag,n)}</th>' for n in CAPS)
    t=LABELS[tag]
    rows=[]
    for r in ROWS:
        cells=''.join(f'<td>{n}</td>' for n in r['atMost'])
        url=guide(tag,r)
        name=esc(city_name(tag,r))
        dataset=esc(t[r['type']])
        rows.append(f'<tr id="row-{key(r)}"><th scope="row"><a href="{url}" hreflang="{guide_lang(tag)}">{name}</a><span>{dataset}</span></th>'
                    f'<td>{r["n"]}</td><td>{number(tag,r["medianJPY"])}</td>{cells}</tr>')
    return f'''<section id="counts">
<h2 id="counts-title">{esc(t['table'])}</h2><p>{esc(t['levels'])}</p>
<div class="grid" role="region" tabindex="0" aria-labelledby="counts-title">
<table><caption>2026-12-31 · JPY · XROSS HOUSE</caption>
<thead><tr><th scope="col">{esc(t['perCity'])}</th><th scope="col">{esc(t['sample'])}</th><th scope="col">{esc(t['median'])}</th>{headers}</tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>
<p class="downloads">{esc(t['data'])} <a href="{ROOT}starting-rents.csv" download>CSV</a> <a href="{ROOT}starting-rents.json" download>JSON</a></p>
</section>'''

def panel(tag):
    t=LABELS[tag]
    row,budget,reserve=t['preset']
    d=example(tag)
    r=ROWS[row]
    options=''.join(f'<option value="{key(x)}"{" selected" if x==r else ""}>{esc(label(tag,x))}</option>'for x in ROWS)
    controls=f'''<div id="inputs" hidden>
<label>{esc(t['choose'])}<select id="market">{options}</select></label>
<div class="amounts"><label>{esc(t['budget'])} · JPY<input id="budget" type="text" inputmode="numeric" aria-describedby="invalid" value="{budget}" maxlength="16" autocomplete="off"></label>
<label>{esc(t['extra'])} · JPY<input id="extra" type="text" inputmode="numeric" aria-describedby="invalid" value="{reserve}" maxlength="16" autocomplete="off"></label></div>
<div class="sub"><button type="button" id="reset">{esc(t['reset'])}</button><span>{esc(t['reserve'])}</span></div>
<p id="invalid" role="alert" hidden>{esc(t['invalid'])}</p></div>'''
    initial=hits(tag,r,budget-reserve)
    card=f'''<div id="result" class="output">
<div aria-live="polite" aria-atomic="true"><div class="heading" id="selected">{esc(label(tag,r))}</div>
<div class="cap">{esc(t['limit'])} <strong id="cap">{d['net']}</strong></div>
<p class="metric">{esc(t['figure'])}</p>
<div class="bar"><div>{esc(t['gross'])}<b id="gross">{d['before']}</b></div>
<meter id="g" min="0" max="{r['n']}" value="{d['before']}" aria-hidden="true"></meter></div>
<div class="bar"><div>{esc(t['after'])}<b id="after">{d['after']}</b></div>
<meter id="a" min="0" max="{r['n']}" value="{d['after']}" aria-hidden="true"></meter></div>
<p id="interval" hidden>{esc(t['range'])}</p></div>
<div class="actions">
<a id="search" class="action" href="{esc(initial)}" hreflang="{map_lang(tag)}"><span>{esc(t['map'].format(**d))}</span> <small>{map_lang(tag).upper()} ↗</small></a>
<a id="guide" href="{guide(tag,r)}" hreflang="{guide_lang(tag)}">{esc(t['guide'])} · {guide_lang(tag).upper()} ↗</a>
</div></div>'''
    return f'''<section id="budget-check" aria-labelledby="monthly"><h2 id="monthly">{esc(t['why'])}</h2>
<div class="work"><div>{controls}<noscript><p>{esc(t["reserve"])}</p><p>{d['gross']} − {d['reserve']} = {d['net']}</p></noscript>
<p class="privacy">{esc(t['privacy'])}</p></div>{card}</div></section>'''

def lesson(tag):
    # Same-language explanations for readers who want to practise using the terms.
    titles={
        'en':'Read a Japanese ad and check whether utilities are included',
        'zh':'读日语广告，确认哪些水电燃气费含在租金里',
        'zh-hant':'讀日文租屋廣告，查清楚水電瓦斯費包含哪些項目',
        'id':'Baca iklan sewa Jepang dan periksa biaya yang sudah termasuk',
        'ko':'일본어 임대 광고를 읽고 월세에 포함된 비용 확인하기',
        'ja':'「共益費込み」と「別途」の意味を広告で練習する',
    }
    if tag not in titles:
        return ''
    part='' if tag=='en' else tag+'/'
    return f'<p><a class="read-lesson" href="{SITE}read-rent/{part}" hreflang="{locale(tag)}">{esc(titles[tag])}</a></p>'

def page(tag):
    t=LABELS[tag]
    code=locale(tag)
    here=origin(tag)
    h=esc(t['title'])
    desc=esc(lead(tag))
    alt='\n'.join(f'<link rel="alternate" hreflang="{locale(k)}" href="{origin(k)}">'for k in LABELS)
    sl,url=source(tag)
    atlas = guide_lang(tag) if guide_lang(tag) in ('ja','zh') else 'en'
    cfg=payload({'language':tag,'caps':CAPS,'rows':[{**r,'key':key(r),'title':label(tag,r),'guide':guide(tag,r),
                        'search':hits(tag,r,'VALUE')}for r in ROWS],
                'preset':t['preset'],'map':t['map'],'done':t['done'],'manual':t['manual']})
    return f'''<!doctype html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h} | CatCasa</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{here}">
{alt}
<link rel="alternate" hreflang="x-default" href="{ROOT}">
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml" title="CatCasa Rental Data">
<meta property="og:title" content="{h}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{here}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="CatCasa Rental Data">
<meta property="og:image" content="{ROOT}{tag}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{desc}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{ROOT}{tag}.png">
<meta name="twitter:image:alt" content="{desc}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="stylesheet" href="{ROOT}japan.css">
<script type="application/ld+json">{document(tag)}</script>
<script id="study" type="application/json">{cfg}</script>
<script defer src="{ROOT}japan.js"></script>
</head>
<body>
<header><a class="brand" lang="en" href="{SITE}"><strong>CatCasa</strong> Rental Data</a>{menu(tag,t['variant'])}</header>
<main>
<article>
<div class="intro"><a class="stamp" href="#counts">JP · JPY · <time datetime="{SAMPLE['endUTC']}">2026-12-31 JST</time> ↓</a>
<h1>{h}</h1><p class="lede">{desc}</p>
<p>{esc(t['caution'])}</p></div>
{panel(tag)}
<section class="question" aria-labelledby="words">
<div><h2 id="words">{esc(t['jpQuestion'])}</h2><p>{esc(t['meaning'])}</p>{lesson(tag)}</div>
<div><blockquote id="jp" lang="ja">{CASE}</blockquote><button id="copy" type="button" hidden>{esc(t['copy'])}</button> <span id="receipt" role="status"></span></div></section>
{directory(tag)}
<section class="method" id="dataset">
<h2>{esc(t['source'])}</h2><p>{esc(facts(tag))}</p>
<p>{esc(t['fees'])} <a hreflang="{sl}" href="{url}">XROSS HOUSE · {sl.upper()} ↗</a></p>
<p><a hreflang="en" lang="en" href="{JASSO}">Study in Japan · Accommodation ↗</a></p>{first_pay(tag)}
</section></article>
</main>
<footer><a class="brand" href="{SITE}#studies">CatCasa Rental Data</a><a href="{HOST}/{atlas}/rent-atlas/japan" hreflang="{atlas}">Rent Atlas · JP · {atlas.upper()} ↗</a></footer>
</body></html>
'''

def first_pay(tag):
    if tag!='vi':
        return ''
    return (f'<p><a href="{SITE}first-pay/vi/" hreflang="vi">Tính tiền cần có trước kỳ lương đầu tiên</a>. '
            'Ví dụ tại Saitama minh họa cách ghi hai tháng tiền thuê trả cùng ngày khi ký hợp đồng tư nhân. '
            'Các số tiền trong ví dụ là giả định và tách riêng với bảng giá ở trên.</p>')

def build():
    validate()
    OUT.mkdir(exist_ok=True)
    for f in ('japan.css','japan.js'):
        (OUT/f).write_bytes((HERE/f).read_bytes())
    (OUT/'starting-rents.csv').write_text(spreadsheet(),encoding='utf8')
    (OUT/'starting-rents.json').write_bytes((HERE/'sample.json').read_bytes())
    for lang in LABELS:
        dest(lang).mkdir(exist_ok=True)
        (dest(lang)/'index.html').write_text(page(lang),encoding='utf8')
    print(f'{len(LABELS)} editions, {len(ROWS)} rows, {len(CAPS)} rent ceilings')
if __name__=='__main__':build()
