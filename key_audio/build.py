"""A printable note-completion sheet with an optional answer-checking and listening layer."""
from .model import *
from html import escape as h
import shutil
from xml.etree import ElementTree as ET

def question(i,q):
    suffix=' '+h(q['after']) if q['after'] else ''
    return f'''<div class="question" id="item-{i}">
<label for="q{i}"><span class="n"><span class="sr">Question </span>{i:02d}</span>
<span>{h(q['before'])} <span class="gap"><input id="q{i}" type="text" maxlength="48" autocomplete="off" autocapitalize="none" spellcheck="false" aria-describedby="result-{i}"></span>{suffix}.</span></label>
<div class="feedback"><span id="result-{i}"></span><a hidden data-solution="{i}" href="#why-{i}">Hear it again ↓</a></div></div>'''

def exercise(a,b,title):
    return f'''<section aria-labelledby="part-{a}" class="part"><h3 id="part-{a}">{h(title)}</h3>
{''.join(question(i+1,QUESTIONS[i])for i in range(a,b))}</section>'''

def replay(start,end,label,index):
    return f'<button type="button" hidden class="replay" data-begin="{start}" data-end="{end}" aria-label="{h(label)} at {clock(start)}" data-replay="{index}"><span aria-hidden="true">▶</span> {clock(start)}</button>'

def notes(i,q):
    a,b=ranges(q)
    copy=''.join(f'<p data-explain lang="{k}"'+(' hidden'if k!='en'else'')+'>'+h(q['notes'][slug(k)])+'</p>'for k in LANGS)
    return f'''<li id="why-{i}"><div class="explanation"><h3>{i:02d}　{h(answers(q))}</h3>{replay(a,b,'Replay answer '+str(i),i)}</div>
{copy}<a href="#item-{i}" class="back">Edit answer {i} ↑</a></li>'''

def script():
    rows=[]
    for k,title in enumerate(LABELS,1):
        lines=[(i,x)for i,x in enumerate(LINES)if x['chapter']==k]
        first=lines[0][1]['start']
        last=lines[-1][1]['end']
        phrase=' '.join(f'<span data-line="{i}" data-time="{v["start"]}" data-until="{v["end"]}">{h(v["text"])}</span>'for i,v in lines)
        rows.append(f'<section><h3>{title} · {clock(first)}</h3><p>{phrase}</p>{replay(first,last,"Replay "+title,k+10)}</section>')
    return '\n'.join(rows)

def structured():
    publisher={'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'}
    audio={'@type':'AudioObject','@id':URL+'#recording','name':'Collecting your keys','inLanguage':'en',
        'description':'A fictional student residence briefing in English, spoken by a synthetic voice.',
        'transcript':' '.join(v['text']for v in LINES),'encodingFormat':'audio/mpeg','duration':'PT1M3.03S',
        'contentUrl':URL+'keys-at-eight.mp3','uploadDate':DATE,'isAccessibleForFree':True,'publisher':publisher}
    return {'@context':'https://schema.org','@type':'LearningResource','@id':URL+'#lesson','url':URL,'name':TITLE,
        'inLanguage':'en','isAccessibleForFree':True,'learningResourceType':'Listening exercise',
        'teaches':'Identify locations, changes of plan, directions and closing times in an English student housing briefing.',
        'description':SUMMARY,'publisher':publisher,'author':publisher,'datePublished':DATE,'audio':audio,
        'associatedMedia':{'@type':'MediaObject','encodingFormat':'application/pdf','contentUrl':URL+'collecting-your-keys.pdf','inLanguage':'en'}}

def render():
    options=''.join(f'<option value="{tag}" lang="{tag}">{title}</option>'for tag,title in LANGS.items())
    keys=''.join(notes(i,q)for i,q in enumerate(QUESTIONS,1))
    data=json.dumps(structured(),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} | CatCasa</title>
<meta name="description" content="{SUMMARY}">
<link rel="canonical" href="{URL}">
<link rel="alternate" type="application/atom+xml" title="CatCasa rental research" href="{SITE}feeds/en.xml">
<meta property="og:type" content="article">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{SUMMARY}">
<meta property="og:url" content="{URL}">
<meta property="og:site_name" content="CatCasa">
<meta property="og:audio" content="{URL}keys-at-eight.mp3">
<meta property="og:audio:type" content="audio/mpeg">
<link rel="stylesheet" href="listen.css">
<script type="application/ld+json">{data}</script>
<script src="listen.js" defer></script>
</head>
<body>
<a class="skip" href="#questions">Go to the questions</a>
<header><a class="brand" href="{SITE}">CatCasa</a><a href="{SITE}#studies">Rental studies</a><a href="#class">For teachers</a></header>
<main id="lesson">
<div class="top">
<div><p class="eyebrow">English listening practice　/　Student accommodation</p>
<h1>Collecting your keys</h1>
<p class="opening">Your flight lands late on Saturday. Will anyone be there to let you in? Listen to Jo welcome a group of students to Linden Court in Milan.</p></div>
<svg class="tag" aria-hidden="true" viewBox="0 0 238 142" fill="none"><path d="M27 70 59 39h115l25 31-25 32H59Z" fill="#F9BD58" stroke="#242343" stroke-width="3" transform="rotate(-14 115 68)"/>
<g transform="rotate(15 86 70)" stroke="#242343" stroke-width="3" stroke-linejoin="round">
<path d="M65 76h129v27h-12v-9h-12v10h-14V91H65Z" fill="#fff9eb"/>
<circle cx="51" cy="85" r="28" fill="#fff9eb"/><circle cx="41" cy="85" r="7" fill="#242343"/></g>
<path d="M58 81C44 57 11 66 19 91s34 13 31 7" stroke="#242343" stroke-width="4" stroke-linecap="round"/>
<g stroke="#242343" stroke-width="5" stroke-linecap="round" transform="rotate(-14 115 68)"><path d="M90 66v7m10-15v22m10-32v40m10-31v22m10-16v10m10-15v22m10-15v6"/></g>
</svg></div>
<div class="work">
<aside aria-label="Recording and practice instructions" id="listen">
<div class="station"><div class="ticker"><span>01:03</span><span>English · AI voice</span></div>
<h2>Arrival briefing</h2><p>Read all ten notes first. Play the recording once, then check your answers. During review you can replay each clue.</p>
<audio id="player" controls preload="none" src="keys-at-eight.mp3" aria-label="Student residence welcome talk" aria-describedby="disclosure"><track kind="captions" src="keys-at-eight.vtt" label="English" srclang="en"></audio>
<p id="notice" role="status" hidden></p>
<div class="filelinks"><a href="keys-at-eight.mp3" download>MP3 ↓</a><a href="keys-at-eight.vtt" download>Captions ↓</a><a href="#script" data-open="script">Transcript</a></div>
<p class="small" id="disclosure">Linden Court and its check-in rules are fictional. This is a practice recording with a synthetic English voice.</p>
</div>
<div class="rail"><a href="#key" data-open="key">Answers and replays</a><a href="#arrival">Write to a host</a><a href="collecting-your-keys.pdf">Worksheet and answers (PDF)</a></div>
<noscript><p>You can play or download the audio, write on paper and open the transcript and answers below. Automatic checking requires JavaScript.</p></noscript>
</aside>
<article id="questions" aria-labelledby="q-title">
<div class="cap"><h2 id="q-title">Arrival notes</h2><span id="count" hidden>0 / 10 filled</span></div>
<p>Write <strong>one word or a number</strong> in each gap. Ignore capital letters. Keep plurals.</p>
{''.join(exercise(*group) for group in RANGES)}
<div class="commands" id="actions" hidden><button id="check" type="button" class="primary">Check my answers</button>
<button id="clear" type="button">Clear answers</button></div>
<p id="score" role="status" tabindex="-1" hidden></p>
<p class="small private">Your answers stay in this page. There is no account, upload or score history.</p>
</article>
</div>
<div class="review">
<details id="key"><summary>Answer key <span>10 explanations</span></summary>
<div class="inside">
<p>Listen for the difference between normal arrangements and this Saturday’s plan. The replay buttons play the part of the recording that contains the clue.</p>
<label id="langbox" hidden>Explanations in <select id="lang">{options}</select></label>
<ol>{keys}</ol>
</div></details>
<details id="script"><summary>Full transcript <span>Four extracts</span></summary>
<div class="inside"><p><a href="transcript.txt" download>Download the transcript and English answers</a></p>
{script()}</div></details>
</div>
<section id="arrival" class="section"><p class="eyebrow">After listening</p>
<h2>Will your key still be there?</h2>
<p>Your train now arrives at 9:15 p.m. Use the exercise to decide where you would go. Then write two sentences to the person handing over your keys.</p>
<div class="pair">
<blockquote lang="en"><p>My train gets in at 9:15 p.m. on Saturday. Which entrance should I use, and is there a charge for collecting the key that late?</p><cite>In English</cite></blockquote>
<blockquote lang="it"><p>Il mio treno arriva sabato alle 21:15. Quale ingresso devo usare? È previsto un supplemento per il ritiro delle chiavi a quell’ora?</p><cite>In italiano</cite></blockquote>
</div>
<p>The recording mentions free luggage storage. It says nothing about a late check-in fee. Ask your host to confirm both the meeting point and any extra charge in writing.</p>
<p><a href="{SITE}room-message/#area=milan">Write a message about a room in Milan →</a></p>
</section>
<section id="class" class="section">
<p class="eyebrow">Teacher notes</p><h2>A ten-minute listening lesson</h2>
<p>Give pairs a minute to predict what belongs in each gap. Play the talk once. Have partners compare their answers and say which words changed their minds. Replay the relevant parts before they write their arrival message.</p>
<p>For IELTS Listening Part 2 practice, try the notes before using the replays. This short activity uses one speaker in an everyday setting. It is independent practice from CatCasa, with no official endorsement or band score. Check the <a href="https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-listening/">official listening format</a>.</p>
<p><a href="collecting-your-keys.pdf" download>Download the two-page A4 handout</a>. Page one is the student sheet. Page two has the answers, transcript and a model message. Both pages link to the recording.</p>
<div class="print" hidden><label><input id="include" type="checkbox"> Include answers and transcript</label><button type="button" id="print">Print worksheet</button></div>
<p class="small">To print a blank copy from the PDF, select page one.</p>
</section>
<div id="onpaper">Listen at {URL} · CatCasa · Fictional scenario · AI narration</div>
<section id="more" class="section">
<h2>Planning your stay in Milan</h2>
<ul><li><a href="{SITE}semester-lab/#milan">Count overlapping room ads on two metro lines</a></li>
<li><a href="https://catcasa.io/en/rent-videos/milan">Watch a short Milan rental example</a></li>
<li><a href="https://catcasa.io/en/milan">Explore long-term rentals in Milan on CatCasa</a></li></ul>
</section>
</main>
<footer><a href="{SITE}">CatCasa rental research</a> <time datetime="{DATE}">31 December 2026</time></footer>
</body></html>
'''

def build():
    verify()
    assert hashlib.sha256((TARGET/'collecting-your-keys.pdf').read_bytes()).hexdigest()=='5c2c1e8dea373b04e73d90cb2f6a38257e5220a4d97325db1837f59dc6e20b2d'
    TARGET.mkdir(parents=True,exist_ok=True)
    for name in ['listen.css','listen.js']:
        shutil.copyfile(HERE/name,TARGET/name)
    for name,body in [('index.html',render()),('transcript.txt',plain()),('keys-at-eight.vtt',track())]:
        (TARGET/name).write_text(body,encoding='utf8')

if __name__=='__main__':build()
