"""Static, language-specific entry points for the Milan and Paris search comparison."""
from html import escape as esc
import shutil
from .data import (DAY, STAMP, EDITION, HERE, ROOT, SITE, OUT, PLANNERS, SERVICE, LAYOUT, HASHES,
                   guide, choices, path, url, link, token, build_data, examples, options, find)
import json

def packed(d):
    return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def text(language):
    return json.loads((HERE/'locales'/(language+'.json')).read_text('utf8'))
def area_url(lang,c,k):
    return 'https://catcasa.io/'+guide(lang)+'/'+c+'/near-'+k+'#zone-rents'
def calculator(lang):
    local='en' if lang=='nl' else lang
    return 'https://catcasa.io/'+(''if local=='zh'else local+'/')+'guides/rent-comparison'
def code_name(lang,entry):return entry['zh'] if lang=='zh'else entry['name']
def ask(city):
    if city=='milan':
        return 'it','Mi indica la fermata e l’ingresso che usa di solito a piedi da casa? La sera il percorso di ritorno è lo stesso?'
    return 'fr','Quelle station et quelle entrée utilisez-vous à pied depuis le logement ? Le chemin du retour est-il le même le soir ?'
def city_name(t,c):return t['types'][0 if c=='milan'else 1]
def layout(t,code):return t['types'][2+list(LAYOUT).index(code)]
def amount(t,v):return f'€{v}'if v else t['results'][1]
def alternates():
    return '\n'.join(f'<link rel="alternate" hreflang="{meta[0]}" href="{url(k)}">'for k,meta in EDITION.items())+f'\n<link rel="alternate" hreflang="x-default" href="{ROOT}">'
def language_links(lang):
    labels=[]
    for k,(tag,label,_) in EDITION.items():
        current=' aria-current="page"'if k==lang else''
        labels.append(f'<a href="{url(k)}" lang="{tag}" hreflang="{tag}" data-locale="{k}"{current}>{label}</a>')
    return ''.join(labels)
def schema(lang,t):
    source='https://catcasa.io/rent-atlas-data/2026-12-29/milan-paris-areas.meta.json'
    org={'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'}
    def file(k):
        raw=(HERE/k).read_bytes()
        return {'@type':'DataDownload','contentUrl':ROOT+k,'name':k,'encodingFormat':'text/csv'if k.endswith('.csv')else'application/json',
                'contentSize':str(len(raw))+' bytes','sha256':HASHES[k]}
    dataset={'@type':'Dataset','@id':ROOT+'#data-2026-12-29','name':'Campus and transit line rental search overlap in Milan and Paris, 29 December 2026',
     'description':'Count of distinct long-term ads in each campus search and their overlap between pairs of line filters. Four disjoint counts are zero or at least ten in each comparison. Lines do not imply direct service.',
     'creator':org,'temporalCoverage':DAY,'dateModified':STAMP,'inLanguage':'en','url':ROOT+'#data','measurementTechnique':'Set intersection by public listing identifier within each 2 km search, housing type and inclusive EUR rent ceiling.',
     'spatialCoverage':[{'@type':'City','name':x}for x in ['Milan','Paris']],
     'variableMeasured':['Advertised monthly rent limit in EUR','Distinct ad count','Matching either line','Matching both lines','Added by the second line'],
     'distribution':[file(k)for k in HASHES],'citation':source}
    info={'image':ROOT+'charts/'+lang+'.png','@type':'WebPage','@id':url(lang)+'#comparison','url':url(lang),'name':t['title'],'description':t['description'],
        'inLanguage':EDITION[lang][0],'dateModified':STAMP,'publisher':org,'mainEntity':{'@id':dataset['@id']}}
    return {'@context':'https://schema.org','@graph':[info,dataset]}
def section_examples(lang,t,demos,centres):
    examples=[]
    for v in demos:
        c,k=v['city'],v['school']
        school=esc(code_name(lang,centres[k]))
        high=amount(t,v['limit'])
        unit=esc(layout(t,v['t']))
        examples.append(f'''<tr><th scope="row"><a class="pick" href="{esc(link(v,lang))}" data-state="{token(v)}">{school}</a><span>{city_name(t,c)}</span></th>
<td>{unit}<span>{high}</span></td><td>{v['a']} → {v['b']}</td><td data-label="{esc(t['ranking'][2])}">+{v['extra']}</td>
<td><a class="destination" href="{esc(area_url(lang,c,k))}" hreflang="{guide(lang)}">{esc(t['go'][4])} ↗</a></td></tr>''')
    return ''.join(examples)
def render(lang,centres,samples,demos):
    t=text(lang)
    key,unit,limit,first,second=choices(lang)
    site=centres[key]
    city=site['city']
    v=find(samples,city,key,unit,limit,first,second)
    attr=EDITION[lang][0]
    name=esc(code_name(lang,site))
    title=esc(t['title'])
    desc=esc(t['description'])
    head=t['fields']+[t['results'][0]]
    filters=''.join(f'<label for="sel-{k}">{esc(head[i])}<select id="sel-{k}" data-choice="{k}"></select></label>'
                    for i,k in enumerate(('city','campus','layout','limit','a','b')))
    counts=[v[k]for k in ['one','both','extra','other']]
    marks=[]
    for i,n in enumerate(counts):
        marks.append(f'''<div><dt><i class="tone{i}"></i><span id="part-{i}">{esc(t['pieces'][i].format(**v))}</span></dt><dd id="n-{i}">{n}</dd></div>''')
    bars=''.join(f'<span class="tone{i}" style="width:{100*n/v["total"]:.8f}%"></span>'for i,n in enumerate(counts))
    p,question=ask(city)
    menu=language_links(lang)
    script={'lang':lang,'guide':guide(lang),'locale':attr,'words':t,'centres':centres,'groups':options(samples),
           'initial':token(v),'questions':{c:ask(c)for c in SERVICE},'planners':PLANNERS,'operator':SERVICE,
           'types':LAYOUT,'url':url(lang)}
    from .charts import dataset
    alt=esc(next(e['alt']for e in dataset()if e['lang']==lang))
    og_image=ROOT+'charts/'+lang+'.png'
    meta=packed(schema(lang,t))
    back=esc(SITE)
    asset='' if lang=='en'else '../'
    demo=section_examples(lang,t,demos,centres)
    dlinks=''.join(f'<li><a download href="{asset}{file}">{file} ↓</a></li>'for file in ('samples.csv','routes.csv','pairs.csv','campuses.json','metadata.json'))
    union=t['go'][0]
    city_word=city_name(t,city)
    qlegend=esc(t['go'][3])
    return f'''<!doctype html>
<html lang="{attr}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url(lang)}">
{alternates()}
<link rel="alternate" type="application/atom+xml" href="{SITE}studies.xml">
<link rel="stylesheet" href="{asset}comparison.css">
<meta property="og:title" content="{title}">
<meta property="og:type" content="website">
<meta property="og:description" content="{desc}">
<meta property="og:site_name" content="CatCasa Rental Data">
<meta property="og:url" content="{url(lang)}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og_image}">
<meta name="twitter:image:alt" content="{alt}">
<script type="application/ld+json">{meta}</script>
<script type="application/json" id="source">{packed(script)}</script>
<script defer src="{asset}comparison.js"></script>
</head>
<body>
<header class="mast">
 <div class="wrap mastrow">
 <a class="logo" href="{back}" lang="en"><svg viewBox="0 0 40 40" width="34" height="34" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="M4 34V15L20 4l16 11v19M13 34v-9m7 9V16m7 18V21"/></svg> CatCasa <span>Rental Data</span></a>
 <nav class="languages" aria-label="Languages">{menu}</nav>
 </div>
</header>
<main class="wrap">
 <div class="intro">
 <div><p class="eyebrow"><span aria-hidden="true"></span>{esc(t['more'][0])} · {esc(t['types'][0])} / {esc(t['types'][1])}</p>
 <h1>{esc(t['heading'])}</h1></div><div><p>{esc(t['deck'])}</p>
 <a class="stamp" href="#data">{esc(t['sample'])}</a></div>
 </div>
 <div class="workspace" id="compare" tabindex="-1">
 <section class="control" aria-label="{esc(t['more'][10])}">
  <div class="eyebrow">{esc(t['more'][11])}</div>
  <div class="filters" id="filters" hidden>{filters}</div>
  <noscript><p>{esc(t['more'][5])} · {city_word} · {name} · {esc(layout(t,unit))} · {amount(t,limit)} · {first} → {second}</p></noscript>
  <button class="swap" id="swap" hidden><span aria-hidden="true">⇆</span> {esc(t['actions'][0])}</button>
  <p class="muted">{esc(t['filters'])}</p>
  <a href="#examples">{esc(t['read'][0])} ↓</a>
 </section>
 <section class="display" aria-label="{esc(t['results'][3])}">
  <div class="context"><span id="city">{city_word}</span><b id="school">{name}</b><span id="cap">{esc(layout(t,unit))} · {amount(t,limit)}</span></div>
  <div class="metric" aria-live="polite" aria-atomic="true"><span id="extra">+{v['extra']}</span><div><strong id="difference">{esc(t['results'][2].format(**v))}</strong>
  <p id="description">{esc(t['explain'].format(**v))}</p></div></div>
  <div class="bar" aria-hidden="true">{bars}</div>
  <dl class="legend">{''.join(marks)}</dl>
  <div class="totalrow"><span>{esc(t['results'][3])} <strong id="union">{v['either']}</strong></span><span>{esc(t['results'][4])} <strong id="total">{v['total']}</strong></span></div>
  <div class="targets" role="group" aria-label="{esc(t['more'][2])}">
   <a class="primary" id="both" href="{esc(link(v,lang))}" hreflang="{guide(lang)}">{esc(union)} ↗</a>
   <a id="just" href="{esc(link(v,lang,'first'))}" hreflang="{guide(lang)}">{esc(t['go'][1].format(**v))} ↗</a>
   <a id="all" href="{esc(link(v,lang,'all'))}" hreflang="{guide(lang)}">{esc(t['go'][2])} ↗</a>
  </div>
  <p class="footnote">{esc(t['hint'])}</p>
  <div class="tools" id="tools" hidden>
    <button id="share">{esc(t['actions'][1])}</button>
    <button id="print">{esc(t['actions'][3])}</button>
    <span role="status" id="message"></span>
    <input id="fallback" aria-label="{esc(t['more'][8])}" readonly hidden>
  </div>
 </section>
 </div>
 <section id="alternatives" hidden>
  <h2 id="rank-heading">{esc(t['ranking'][0].format(**v))}</h2>
  <div id="other-lines"></div>
 </section>
 <div class="detailgrid">
 <section><p class="eyebrow">{esc(t['more'][5])}</p>
  <h2>{esc(t['read'][1])}</h2><p>{esc(t['story'])}</p>
  <p>{esc(t['question'])}</p>
  <a href="{calculator(lang)}">{esc(t['more'][6])} ↗</a>
 </section>
 <section>
  <p class="eyebrow" id="campus-label">{name}</p>
  <h2>{esc(t['read'][4])}</h2>
  <blockquote lang="{p}" id="ask">{esc(question)}</blockquote>
  <p>{esc(t['check'])} {esc(t['why'])}</p>
  <div class="school-links">
  <a id="address" href="{esc(site['source'])}">{qlegend} · {esc(site['place'])} ↗</a>
  <a id="plan" href="{PLANNERS[city]}">{SERVICE[city]} ↗</a>
  <a id="area" href="{esc(area_url(lang,city,key))}" hreflang="{guide(lang)}">{esc(t['go'][4])} ↗</a>
  </div>
 </section></div>
 <section class="examples" id="examples">
 <p class="eyebrow">{esc(t['more'][4])}</p>
 <h2>{esc(t['read'][0])}</h2>
 <table><thead><tr><th scope="col">{esc(t['more'][9])}</th><th scope="col">{esc(t['fields'][2])} · {esc(t['more'][3])}</th>
 <th scope="col">{esc(t['more'][11])}</th><th scope="col">{esc(t['ranking'][2])}</th><th scope="col">{esc(t['go'][4])}</th></tr></thead>
 <tbody>{demo}</tbody></table>
 </section>
 <section id="data" class="detailgrid">
 <div><h2>{esc(t['read'][3])}</h2><p>{esc(t['method'])}</p><p>{esc(t['standard'])}</p></div>
 <div><h2>{esc(t['read'][2])}</h2><ul>{dlinks}</ul><a href="https://catcasa.io/rent-atlas-data/{DAY}/milan-paris-areas.meta.json" lang="en">CatCasa · {DAY} · Rent Atlas ↗</a></div>
 </section>
</main>
<footer><div class="wrap mastrow"><a href="{back}">CatCasa Rental Data</a><time datetime="{DAY}">{DAY} UTC</time><a href="https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/campus_lines">GitHub ↗</a></div></footer>
</body>
</html>
'''

def metadata():
    return {
     'name':'Campus rentals in Paris and Milan by line filter',
     'publisher':'CatCasa','landingPage':ROOT,'observed_utc':'2026-12-29T08:37:47Z','confirmed_utc':'2026-12-29T08:39:40Z',
     'sources':{'catalogue':'https://catcasa.io/','same_day_comparison':'https://catcasa.io/rent-atlas-data/2026-12-29/milan-paris-areas.meta.json'},
     'locale_pages':{e[0]:url(lang)for lang,e in EDITION.items()},
     'coverage':{'cities':['milan','paris'],'campuses':19,'line_filters_across_cities':26,'groups':281,'groups_with_pairs':241,
                 'distinct_ads_within_any_study_area':{'milan':3492,'paris':654}},
     'unit':'Distinct public listing ID per filter selection. A property may have multiple ads. Selections overlap.',
     'limits':[
         'Use the CatCasa 2 km campus search point and public rail line tags. The data do not measure the actual walk, changes, time to class or eligibility for housing.',
         'Monthly asking rent in EUR for long-term listings. Exclude starting prices. A blank maximum covers all rents, otherwise include the threshold.',
         'A single-line count needs ten matching IDs and either zero or at least ten other IDs. In a two-line result, each disjoint part is zero or at least ten.',
         'Missing cells cannot be read as zero. A and B are ordered lexically for storage. Reverse them to measure the increase in the other direction.',
         'School links are reference addresses. A building, entrance or room on the timetable may differ. The Marangoni Design search uses Via Pietro Verri 4.',
     ],
     'variables':{'observed_utc':'UTC day of the fixed sample','city':'City search key','campus':'Search key in campuses.json',
       'home_type':{'room':'Private room','studio':'Studio','apartment':'Flat with one or more separate bedrooms'},
       'max_eur':'Inclusive monthly rent ceiling, blank for all amounts','campus_ads':'Total in the corresponding campus, home type and budget group before filtering by line',
       'line':'Single CatCasa route code in this city','ads':'Number of ads for this line','line_a':'First code','line_b':'Second code',
       'a_ads':'Matches A, including both','b_ads':'Matches B, including both','both':'A and B','either':'A or B, counting overlap only once',
       'a_only':'Matched by A but not B','b_only':'Extra ads from B when A is already selected','neither':'Matched by neither, within the base campus group'},
     'data':[dict(file=k,url=ROOT+k,records=n,bytes=(HERE/k).stat().st_size,sha256=v)for (k,v),n in zip(HASHES.items(),[19,281,1237,2332])]
    }
def publish():
    assert __debug__
    centres,samples=build_data()
    demos=examples(samples)
    (OUT/'charts').mkdir(parents=True,exist_ok=True)
    for lang in EDITION:
        f=HERE/'charts'/(lang+'.png')
        assert f.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
        shutil.copyfile(f,OUT/'charts'/f.name)
    for src in (*HASHES,'comparison.css','comparison.js'):
        shutil.copyfile(HERE/src,OUT/src)
    (OUT/'metadata.json').write_text(json.dumps(metadata(),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    published=[]
    for lang in EDITION:
        folder=OUT/path(lang)
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'index.html').write_text(render(lang,centres,samples,demos),encoding='utf8')
        published.append(url(lang))
    return published
if __name__=='__main__': print('\n'.join(publish()))
