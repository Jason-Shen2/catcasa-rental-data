"""Build eight independent editions. Each contains the full exercise and all worked answers."""
from html import escape as h
from pathlib import Path
import json
from .model import name,words,program,language,tables,base,loc,origin,sound,videos,check,here,out,stamp,amount,clock,SITE,times
def render(l):
    w=words[l]
    pieces=videos(l)
    src=program['chapters']
    original=videos('en')
    tag=language(l)
    lang_title=dict(en='Language',zh='语言',it='Lingua',de='Sprache',es='Idioma',pt='Idioma',ja='言語',fr='Langue')[l]
    pdf_start=1+2*list(name).index(l)
    prefix='../' if l!='en'else './'
    title=w['title']+' | CatCasa'
    media=base+'eight-cities.mp4'
    subs=''.join(f'<track src="{prefix}{x}.vtt" srclang="{language(x)}" label="{label}" kind="{"captions"if x=="en"else"subtitles"}"'+(' default'if x==l else'')+'>'for x,label in name.items())
    film={'@type':'VideoObject','@id':base+'#movie','name':'Student rent in eight cities',
      'description':'Eight examples on rent, deposits, commuting, and the costs of staying past the end of a contract. The voice and graphics are in English.',
      'contentUrl':media,'thumbnailUrl':[base+'cover.png'],'encodingFormat':'video/mp4','inLanguage':'en',
      'publisher':{'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'},
      'duration':'PT5M13S','isAccessibleForFree':True,'uploadDate':stamp,
      'caption':[{'@type':'MediaObject','contentUrl':base+x+'.vtt','encodingFormat':'text/vtt','inLanguage':language(x)}for x in name],
      'transcript':' '.join(original.values())}
    schema={'@context':'https://schema.org','@type':'LearningResource','@id':origin(l)+'#sheet','name':w['title'],
      'description':w['intro'],'inLanguage':tag,'datePublished':stamp,'url':origin(l),'learningResourceType':'Worksheet',
      'associatedMedia':{'@type':'MediaObject','name':w['handout'][0],'contentUrl':base+'semester-rent.pdf','encodingFormat':'application/pdf','inLanguage':[language(x)for x in name]},
      'author':film['publisher'],'publisher':film['publisher'],'isAccessibleForFree':True,'video':film,
      'hasPart':[{'@type':'LearningResource','name':row[0],'url':origin(l)+'#'+s['slug'],'inLanguage':tag}for row,s in zip(w['rows'],src)]}
    data=json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    alternates=''.join(f'<link rel="alternate" hreflang="{language(x)}" href="{origin(x)}">\n'for x in name)
    options=''.join(f'<a lang="{language(x)}" hreflang="{language(x)}" href="{origin(x)}"'+(' aria-current="page"' if x==l else'')+f'>{label}</a>'for x,label in name.items())
    byline=f'CatCasa (2026). {w["title"]} [{w["workbook"]}]. {origin(l)}'
    lead=[];script=[];tasks=[]
    for i,c in enumerate(src):
        k=c['slug']; city=w['labels'][i]; native=c['native']
        at=clock(times[i]); number=f'{i+1:02d}'
        timeline=f'<time datetime="PT{times[i]:g}S">{at}</time>'
        row=w['rows'][i]
        lead.append(f'<li><a href="#{k}" data-go="{k}"><b>{h(city)}</b>{timeline}</a></li>')
        script.append(f'<li id="text-{k}"><a href="#{k}">{at}　{h(city)}</a><p>{h(pieces[k])}</p></li>')
        case=tables[i]
        unit=case['unit']
        question=w['question']+(''if l=='zh'else' ')+str(i+1)+('题'if l=='zh'else'')
        choices=[]
        for j,n in enumerate(case['choices']):
            lab='①②③'[j]
            choices.append(f'<label><input type="radio" name="q-{k}" value="{j}"><span><b aria-hidden="true">{lab}</b> {amount(l,n,unit)}</span></label>')
        choices=''.join(choices)
        place=''.join(f'<option value="{b}">{amount(l,b,case.get("altunit",unit))}</option>'for b in case['alt'])
        result=''.join(f'<span data-price="{b}" hidden>{amount(l,z,unit)}</span>'for b,z in zip(case['alt'],case['altanswers']))
        talk=words[native]['rows'][i][-1]
        translated=''if native==l else f'<p class="translation">{h(row[-1])}</p>'
        link=l if l in c['sources']else 'en'
        chapter=c['sources'][link]
        nkey=src[i+1]['slug'] if i<7 else 'film'
        onward=w['next']if i<7 else w['back']
        correct=amount(l,case['choices'][case['ok']],unit)
        tasks.append(f'''<section class="exercise" id="{k}" aria-labelledby="label-{k}">
<div class="meta"><a class="anchor" href="#{k}">{number}　{h(city)}</a>
<button class="play" data-play="{k}" data-start="{times[i]:g}" hidden><span aria-hidden="true">▶</span> {w['watch']} {at}</button></div>
<h2 id="label-{k}">{h(row[0])}</h2>
<fieldset data-q="{k}" data-correct="{case['ok']}"><legend><span class="sr">{question}. </span>{h(row[1])}</legend>
<div class="choices">{choices}</div><output class="check" aria-live="polite"></output></fieldset>
<details class="worked"><summary>{w['show']}</summary>
<p class="sum"><strong>{correct}</strong> <bdi dir="ltr">{h(case['formula'])}</bdi></p>
<p>{h(row[2])}</p>
<div class="change" hidden>
<span>{w['alternative']}</span>
<label for="alt-{k}">{h(row[3])}</label>
<select id="alt-{k}" autocomplete="off"><option value="">{w['replace']}</option>{place}</select>
<output for="alt-{k}" aria-live="polite"><span data-out hidden>{w['extra']}　{result}</span></output>
</div>
</details>
<aside class="ask"><h3>{w['ask']} · <span lang="{language(native)}">{name[native]}</span></h3>
<blockquote lang="{language(native)}">{h(talk)}</blockquote>{translated}</aside>
<div class="below"><a href="{chapter}" hreflang="{language(link)}">{w['source']} · <span lang="{language(link)}">{name[link]}</span> ↗</a>
<a class="next" href="#{nkey}">{onward} {"↓" if i<7 else "↑"}</a></div></section>''')
    return f'''<!doctype html>
<html lang="{tag}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(title)}</title>
<meta name="description" content="{h(w['intro'])}">
<link rel="canonical" href="{origin(l)}">
{alternates}<link rel="alternate" hreflang="x-default" href="{base}">
<link rel="alternate" type="application/atom+xml" title="CatCasa" href="{SITE}studies.xml">
<meta property="og:title" content="{h(title)}">
<meta property="og:description" content="{h(w['intro'])}">
<meta property="og:type" content="article">
<meta property="og:url" content="{origin(l)}">
<meta property="og:image" content="{base}cover.png">
<meta property="og:image:width" content="1600">
<meta property="og:image:height" content="900">
<meta property="og:image:alt" content="{h(w['title'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{prefix}lab.css">
<script type="application/ld+json">{data}</script>
<script defer src="{prefix}lab.js"></script>
</head>
<body>
<a class="skip" href="#milan">{w['jump']}</a>
<header><a class="brand" href="{SITE}"><svg aria-hidden="true" viewBox="0 0 44 44" width="38" height="38"><rect x="1" y="1" width="42" height="42" rx="11" fill="#ffcf51"/><path fill="currentColor" d="M8 10l9 6q5-2 10 0l9-6v14q0 11-14 11T8 24Z"/><path stroke="#fff8e9" stroke-width="3.5" stroke-linecap="round" d="M16 22v2m12-2v2"/><path stroke="#fff8e9" stroke-width="1.8" fill="none" d="M19 28l3 2 3-2"/></svg>CatCasa</a>
<a class="studies" href="{SITE}#studies">{w['nav']} ↗</a>
<nav aria-label="{lang_title}">{options}</nav></header>
<main id="top"><div class="lede">
<div><p class="eyebrow">{w['workbook']}</p><h1>{h(w['title'])}</h1></div>
<div><p>{h(w['intro'])}</p><p class="hint">{h(w['help'])}</p><a href="#print" class="print-link">{w['teacher']} · PDF ↓</a></div></div>
<div class="work">
<section class="film" id="film" aria-labelledby="film-name">
<h2 class="sr" id="film-name">{w['course']}</h2>
<figure>
<video id="player" aria-label="{h(w['title'])}" width="1920" height="1080" preload="none" playsinline controls poster="{prefix}cover.png" src="{prefix}eight-cities.mp4">
{subs}<a href="{media}">{w['course']} (MP4)</a></video>
<figcaption>{w['muted']}</figcaption>
</figure>
<div class="row"><a class="return" href="#milan" id="return">{w['jump']} · <span>{h(w['labels'][0])}</span> ↓</a>
<a href="{prefix}{l}.vtt" download>{name[l]} · VTT ↓</a></div>
<div class="chapter-title"><h3 id="chapter-title">{w['chapter']}</h3><span>05:13</span></div>
<ol class="chapters" aria-labelledby="chapter-title">{''.join(lead)}</ol>
<details class="text"><summary>{w['transcript']}</summary><ol>{''.join(script)}</ol></details>
</section>
<div class="paper">
<div class="controls" hidden><div class="meter"><label for="done">{w['cases']} <span id="count">0 / 8</span></label><progress id="done" value="0" max="8"></progress></div>
<button class="reset" type="button">{w['clear']}</button></div>
<p class="small" id="saved" hidden>{w['saved']}</p>
<p class="note"><strong>{w['quote']}</strong> · {h(w['note'])}</p>
<noscript><p>{w['hint']}</p></noscript>
<div id="exercises" data-ok="{h(w['correct'])}" data-retry="{h(w['tryAgain'])}">
{''.join(tasks)}
</div></div></div>
<div class="end">
<section class="teacher" id="print"><h2>{w['teacher']}</h2><p>{w['license']}</p>
<p><a href="{prefix}semester-rent.pdf#page={pdf_start}">{h(w['handout'][0])} (PDF)</a> · {h(w['handout'][1])}</p>
<div class="print-controls" hidden><label><input type="checkbox" id="key">{w['key']}</label>
<button type="button" id="print-sheet">{w['print']}</button></div></section>
<section id="cite"><h2>{w['cite']}</h2><p id="citation">{h(byline)}</p><div class="copy-box" hidden>
<button type="button" id="copy" data-ok="{h(w['copied'])}" data-fallback="{h(w['copyManual'])}">{w['copy']}</button>
<output id="copied" aria-live="polite"></output></div></section></div>
</main><footer><span>CatCasa · <time datetime="{stamp}">2026-12-31</time></span><a href="#film">{w['back']} ↑</a></footer>
</body></html>
'''
def build():
    check()
    for l in name:
        target=sound(l)
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_text(render(l),encoding='utf-8')
    for resource in ['lab.css','lab.js']:
        (out/resource).write_bytes((here/resource).read_bytes())
if __name__=='__main__':build()
