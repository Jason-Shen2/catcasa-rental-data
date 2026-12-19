"""Build the four static and interactive Tokyo stay-length comparisons."""
from pathlib import Path
from html import escape as esc
import json
from verify_stay import BASE, FILES, TYPES, FEES, MONTHS, BANDS, WALK, verify

LABELS = json.loads(Path(__file__).with_name("stay_copy.json").read_text(encoding="utf-8"))
ROOT = 'https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/'
CODE = 'https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_stay.py'
FLOW = 'https://x-house.co.jp/flow/'
EXIT = 'https://x-house.co.jp/faq/cansellation/70/'
ORG = {'@type': 'Organization', 'name': 'CatCasa', 'url': 'https://catcasa.io/'}


def url(tag):
    f = LABELS[tag]['file']
    return ROOT + ('' if f == 'index.html' else f)


def js(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def build(tag, groups, counts, middles):
    tr = LABELS[tag]
    def t(key):
        return esc(tr[key])

    def yen(n):
        return '¥' + format(n, ',').replace(',', '.' if tag == 'it' else ',')

    def select(key, label, values, default):
        options = ''.join('<option value="' + str(key) + '"' + (' selected' if key == default else '')
                          + '>' + esc(str(text)) + '</option>' for key, text in values)
        return f'<label for="{key}">{t(label)}<select id="{key}">{options}</select></label>'

    def amount(key, label, default, minimum):
        hint = ' aria-describedby="reserve-tip warn"' if key == 'extra' else ' aria-describedby="warn"'
        return (f'<label for="{key}">{t(label)}<input{hint} type="number" inputmode="numeric" min="{minimum}" '
                f'max="1000000" step="1" required id="{key}" value="{default}"></label>')

    title = t('title')
    links = []
    alt = []
    nav = []
    for code, tr2 in LABELS.items():
        lang = tr2['lang']
        alt.append(f'<link rel="alternate" hreflang="{lang}" href="{url(code)}">')
        current = ' aria-current="page"' if tag == code else ''
        nav.append(f'<a lang="{lang}" hreflang="{lang}" href="{"./" if tr2["file"] == "index.html" else tr2["file"]}"{current}>{esc(tr2["label"])}</a>')
    alt.append(f'<link rel="alternate" hreflang="x-default" href="{ROOT}">')

    dist = []
    for name, desc in zip(FILES,tr['files']):
        links.append(f'<li><a download href="{name}.csv">{esc(desc)}</a> <small>CSV</small></li>')
        dist.append({'@type':'DataDownload', 'name':desc, 'encodingFormat':'text/csv', 'contentUrl':ROOT+name+'.csv'})
    part = '' if tag == 'zh' else tag + '/'
    guide = 'en/' if tag == 'it' else part
    report = tr['file'] if tag in ['ja','zh'] else ''
    sources = [FLOW, EXIT, '../tokyo/'+report, 'https://catcasa.io/'+part+'guides/rent-comparison',
               'https://catcasa.io/'+guide+'guides/tokyo-rental-budget']
    refs = ''.join('<li><a href="' + link + '">' + t('source'+str(i)) + '</a></li>' for i,link in enumerate(sources))
    dataset = {'@type':'Dataset', '@id':ROOT+'#dataset', 'url':ROOT, 'name':tr['dataset'],
               'description':tr['dataDesc'], 'creator':ORG, 'publisher':ORG, 'temporalCoverage':'2026-12-18',
               'datePublished':'2026-12-18', 'isAccessibleForFree':True,
               'spatialCoverage':{'@type':'Place','name':'Tokyo, Japan'},
               'measurementTechnique':tr['method'], 'citation':[FLOW,EXIT],
               'variableMeasured':['JPY per month','Standard entry fee in JPY','Tax-inclusive exit fee in JPY',
                                   'Advertised walk time in minutes','Ad options within budget'], 'distribution':dist}
    schema = {'@context':'https://schema.org','@type':'Article','headline':tr['title'],
              'description':tr['meta'],'url':url(tag),'mainEntityOfPage':url(tag),
              'inLanguage':tr['lang'], 'datePublished':'2026-12-18','dateModified':'2026-12-18',
              'author': ORG, 'publisher': ORG, 'citation': EXIT,
              'isBasedOn':[x['contentUrl'] for x in dist], 'mainEntity':dataset}
    # The initial HTML uses the same published scenario tables as the independent checks.
    default = ('apartment', 'any', 5, '80000')
    n, *seq = counts[default]
    phases = []
    for index, label in enumerate(['only','entry','both']):
        cells = ''.join(f'<b>{x}</b>' for x in seq[2*index:2*index+2])
        phases.append('<div class="phase"><span>'+t(label)+'</span>'+cells+'</div>')
    steps = ''.join(phases)
    ceiling = 80000 - (FEES['apartment'][0]+FEES['apartment'][2]) // 5
    comparison = []
    for kind in TYPES:
        num, *row = counts[kind,'any',5,'80000']
        median = middles[kind,'any',5][-2]
        chosen = ' class="chosen"' if kind==default[0] else ''
        cells = ''.join(f'<td role="cell" data-col="{esc(label)}">{v}</td>'
                        for label, v in zip(tr['head'][1:], [num, row[-2], row[-1], yen(median)]))
        comparison.append(f'<tr role="row" data-focus="{kind}"{chosen}><th role="rowheader" scope="row">{esc(tr["names"][kind])}</th>'
                          f'{cells}</tr>')
    trend = [counts['apartment','any',m,'80000'][-2] for m in MONTHS]
    bars = []
    for month, v in enumerate(trend,1):
        label = esc(tr['countLabel'].format(m=month,n=v))
        prev = 'true' if month==5 else 'false'
        bars.append(f'<button type="button" data-term="{month}" aria-pressed="{prev}" aria-label="{label}" disabled>'
                    f'<b>{v}</b><span style="--size:{100*v/max(trend):.3f}%"></span><i>{month}</i></button>')
    form1 = select('kind','kind',[(k,tr['names'][k]) for k in TYPES],'apartment')
    form2 = select('months','duration',[(m,m) for m in MONTHS],5)
    form3 = select('walk','walk',[(w,tr['any'] if w=='any' else tr['minutes'].format(n=w))
                                 for w in reversed(WALK)],'any')
    form4 = amount('budget','budget',80000,1) + amount('extra','reserve',0,0)
    body = {k:[] for k in TYPES}
    for k,w,lo,hi,_,_,_,num in groups:
        body[k].append([BANDS[w],int(lo),int(hi),int(num)])
    payload = {'prices':body, 'fees':{k:[FEES[k][0],FEES[k][2]] for k in TYPES},
               'text':{k:tr[k] for k in ['of','gap','cap','button','ok','countLabel']}}
    headings = ''.join('<th role="columnheader" scope="col">'+esc(h)+'</th>' for h in tr['head'])
    return f"""<!doctype html>
<html lang="{tr['lang']}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | CatCasa</title>
<meta name="description" content="{t('meta')}"><meta name="author" content="CatCasa">
<link rel="canonical" href="{url(tag)}">{''.join(alt)}
<meta property="og:url" content="{url(tag)}"><meta property="og:title" content="{title}">
<meta property="og:type" content="article"><meta property="og:description" content="{t('meta')}">
<meta property="og:image" content="{ROOT.rsplit('tokyo-stay/',1)[0]}metro/catcasa.png"><meta name="theme-color" content="#fbfaf6">
<link rel="icon" href="../metro/catcasa.png"><link rel="stylesheet" href="stay.css">
<script type="application/ld+json">{js(schema)}</script>
<script defer src="stay.js"></script></head>
<body id="top" tabindex="-1"><a class="skip" href="#results">{t('jump')}</a>
<header><a href="../" class="brand"><img alt="" width="30" height="30" src="../metro/catcasa.png">CatCasa <span>{t('index')}</span></a>
<nav>{''.join(nav)}</nav></header>
<main><article><div class="title">
<div class="tag"><span>{t('city')} &nbsp; / &nbsp; {t('key')}</span><time datetime="2026-12-18">{t('when')}</time></div>
<h1>{title}</h1><p>{t('lead')}</p></div>
<noscript><p>{t('noscript')}</p></noscript>
<div class="main">
<section id="controls" hidden><h2>{t('abc')}</h2><div class="inputs">{form1}{form2}{form3}{form4}</div>
<p id="reserve-tip">{t('howReserve')}</p>
<p id="warn" role="alert" hidden>{t('bounds')}</p>
<div class="tools"><button id="copy" type="button">{t('button')}</button><button type="button" id="reset">{t('reset')}</button></div>
<input id="manual" type="text" aria-label="{t('linkLabel')}" hidden readonly></section>
<div id="results" tabindex="-1" aria-live="polite" aria-atomic="true">
<div class="summary"><p id="context">{esc(tr['names']['apartment'])} · 5 × {yen(80000)}</p>
<dl><div><dt>{t('base')}</dt><dd id="net">{yen(400000)}</dd></div>
<div><dt>{t('paid1')}</dt><dd id="entry">−{yen(50000)}</dd></div>
<div><dt>{t('paid2')}</dt><dd id="exit">−{yen(55000)}</dd></div></dl>
<div id="allowance"><span>{t('cap')}</span><strong>{yen(ceiling)}</strong></div></div>
<section class="counts"><h2>{t('step')}</h2>
<div class="phase legend"><span id="size">{esc(tr['of'].format(n=n))}</span><span>{t('first')}</span><span>{t('second')}</span></div>
<div id="steps">{steps}</div>
<p>{t('typeCaption')}</p></section></div>
</div>
<section class="activity"><h2>{t('view')}</h2><p>{t('bridge')}</p>
<div id="bars">{''.join(bars)}</div>
<div class="axis">{t('month')}</div></section>
<section class="compare"><h2>{t('tableTitle')}</h2>
<p>{t('tableCap')}</p><div class="table-wrap" tabindex="0"><table role="table" aria-label="{t('tableTitle')}"><thead role="rowgroup"><tr role="row">{headings}</tr></thead>
<tbody role="rowgroup">{''.join(comparison)}</tbody></table></div><p class="hint">{t('foot')}</p></section>
<div class="explain">
<section><h2>{t('staticTitle')}</h2><p>{t('explain')}</p><p>{t('alternative')}</p>
<h3>{t('compareExample')}</h3><p>{t('shorter')}</p>
<h3>{t('scopeTitle')}</h3><p>{t('scope')}</p>
<h3>{t('methodTitle')}</h3><p>{t('method')}</p><p>{t('how')}</p><p>{t('whenText')}</p></section>
<aside><h2>{t('download')}</h2><h3 id="dataset">{t('dataset')}</h3><p>{t('dataDesc')}</p>
<ul>{''.join(links)}<li><a href="{CODE}">{t('code')}</a></li></ul>
<h3>{t('sources')}</h3><ul>{refs}</ul></aside></div>
</article></main><footer><span>{t('credit')} · {t('when')}</span><a href="#top">{t('top')} ↑</a></footer>
<script id="groups" type="application/json">{js(payload)}</script></body></html>
"""


def publish():
    args = verify()
    for tag, q in LABELS.items():
        (BASE/q['file']).write_text(build(tag, *args), encoding='utf-8')
    return [url(tag) for tag in LABELS]


if __name__ == '__main__':
    print(publish())
