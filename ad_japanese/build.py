"""Publish the same three fictional Japanese documents in six reading editions."""
from html import escape as h
from pathlib import Path
import json, re
from library.model import DOCS, SITE, EDITIONS, language, path, PUBLISHER
from subscriptions.atom import metadata, footer, XML
from .attach import STAMP, attach

HERE=Path(__file__).resolve().parent
KEY='read-rent'
SRC=SITE+KEY+'/'
OUT=DOCS/KEY
TAGS=('en','zh','zh-hant','ja','ko','id')
PDF={"ja":"https://www.mlit.go.jp/common/001317843.pdf","en":"https://www.mlit.go.jp/common/001317844.pdf","zh":"https://www.mlit.go.jp/common/001317845.pdf","zh-hant":"https://www.mlit.go.jp/common/001317845.pdf","ko":"https://www.mlit.go.jp/common/001317846.pdf","id":"https://www.mlit.go.jp/common/001312584.pdf"}
RENTAL='https://catcasa.io/ja/tokyo'
MLIT='https://www.mlit.go.jp/sumai_literacy_pf/knowledge02/0005/'
UR='https://www.ur-net.go.jp/chintai/kanto/tokyo/result/'
TOKYO='https://www.iad.titech.ac.jp/accommodations/reservation/rate/'
# Display text and kana form one unit. The exercise still makes sense without scripts.
TEXTS=(
    '{家賃|やちん}　{月額|げつがく} {5.8万円|ごまんはっせんえん}〜\n{共益費|きょうえきひ}　{月額|げつがく} {4,000円|よんせんえん}（{家賃|やちん}とは{別|べつ}）\n{水道光熱費|すいどうこうねつひ}　{実費|じっぴ}',
    '{305号室|さんびゃくごごうしつ}でしたら、{家賃|やちん}は{月額|げつがく}{61,000円|ろくまんいっせんえん}です。\n{共益費|きょうえきひ}は{広告|こうこく}どおりです。',
    '{203号室|にひゃくさんごうしつ}　{家賃|やちん}　{月額|げつがく} {71,000円|ななまんいっせんえん}（{共益費|きょうえきひ}{込|こ}み）\n{水道光熱費|すいどうこうねつひ}は{月|つき}{8,000円|はっせんえん}まで{家賃|やちん}に{含|ふく}まれます。\nただし、{超過分|ちょうかぶん}は{別途|べっと}{請求|せいきゅう}します。',
)
ASK=(
    '{305号室|さんびゃくごごうしつ}はまだ{空|あ}いていますか。{家賃|やちん}と{共益費|きょうえきひ}を{合|あ}わせて、{月|つき}にいくらですか。',
    '{水道|すいどう}・{電気|でんき}・ガスのうち、どれが{家賃|やちん}に{含|ふく}まれていますか。{上限|じょうげん}はありますか。{超|こ}えた{分|ぶん}はどのように{請求|せいきゅう}されますか。'
)
CHOICES=((58000,62000,65000),(61000,62000,65000),(73500,71000,81500))
KEYS=(62000,65000,73500)

def jp(d):
    parts=re.sub(r'\{([^{}|]+)\|([^{}|]+)\}',r'<ruby>\1<rt>\2</rt></ruby>',h(d))
    assert not re.search('[|{}]',parts)
    return parts.replace('\n','<br>')

def yen(k,v):
    x=f'{v:,}'
    return '¥'+(x.replace(',','.') if k=='id' else x)

def screen(k,d,i):
    u=d['ui']
    hint=f'''<p>{h(d['hint'])}</p>''' if i==0 else ''
    opts=''.join(f'<label><input type="radio" name="q{i+1}" value="{v}"> <span>{yen(k,v)}</span></label>' for v in CHOICES[i])
    return f'''<section class="piece" id="ad-{i+1}">
<header><span class="num" aria-hidden="true">0{i+1}</span><h2>{h(d['blocks'][i])}</h2></header>
<div class="two">
<div>
<p class="ad t{i}" lang="ja">{jp(TEXTS[i])}</p>
<details class="translation"><summary>{h(u[2])}</summary><p>{h(d['translations'][i])}</p></details>
<details class="tip"><summary>{h(u[3])}</summary><p>{h(d['notes'][i])}</p>{hint}</details>
</div>
<div class="task">
<fieldset data-key="{KEYS[i]}"><legend>{h(d['questions'][i])}</legend>
<div class="choices">{opts}</div></fieldset>
<p class="mark" hidden></p>
<details class="answer"><summary>{h(u[4])}</summary><p>{h(d['answers'][i])}</p></details>
</div></div></section>'''

def outcome(k,b,a,c):
    if a==c:return h(b[3])
    return ('A' if a<c else 'B')+('' if k in ('ja','ko') else ' ')+h(b[4])+' '+yen(k,abs(a-c))

def pair(v):
    return 61000+4000+v,71000+max(0,v-8000)

def billed(k,d):
    b=d['bill']
    rows=''
    for v in (4000,6000,8000,10500):
        a,c=pair(v)
        rows+=f'<tr><th scope="row">{yen(k,v)}</th><td>{yen(k,a)}</td><td>{yen(k,c)}</td></tr>'
    a,c=pair(10500)
    return f'''<section id="bill">
<header><span class="num" aria-hidden="true">04</span><h2>{h(d['blocks'][3])}</h2></header>
<p>{h(b[8])}</p>
<div class="two">
<div class="example">
<form id="change" hidden novalidate autocomplete="off">
<label for="amount">{h(b[0])}</label>
<p class="help" id="format">{h(b[9])}</p>
<div class="pair"><input id="amount" inputmode="numeric" type="text" value="10500" aria-describedby="format bad"><button>{h(b[1])}</button></div>
<p id="bad" role="alert" hidden>{h(b[2])}</p>
</form>
<div id="result" role="status" aria-live="polite" aria-atomic="true">
<p>{h(b[5])} <strong id="used">{yen(k,10500)}</strong></p>
<div class="totals"><b>A <span id="a">{yen(k,a)}</span></b><b>B <span id="b">{yen(k,c)}</span></b></div>
<p id="winner">{outcome(k,b,a,c)}</p></div>
</div>
<div><table><caption>{h(b[6])} · JPY</caption><thead><tr><th scope="col">{h(b[5])}</th><th scope="col">A · 305</th><th scope="col">B · 203</th></tr></thead><tbody>{rows}</tbody></table>
<p class="cap">{h(b[7])}</p></div></div>
<details id="chart"><summary>{h(d['tools'][0])}</summary>
<a href="{SRC}{k}.png"><img src="{SRC}{k}.png" width="1200" height="630" loading="lazy" alt="{h(b[7])}"></a></details>
</section>'''

def linked(k,d):
    links=[('国土交通省',PDF[k]+'#page=16',d['sources'][0]+' (PDF)')]
    if k!='ja':links.append(('国土交通省',PDF['ja']+'#page=16',d['sources'][1]+' (PDF)'))
    links.extend([('住まリテ',MLIT,d['sources'][2]),('UR賃貸住宅',UR,d['sources'][3]),('東京科学大学国際交流会館',TOKYO,d['sources'][4])])
    return '<ul>'+''.join(f'<li><a href="{h(url)}"><span lang="ja">{h(name)}</span> · {h(about)}</a></li>' for name,url,about in links)+'</ul>', [t[1] for t in links]

def address(k):return SRC+path(k)

def dialogue(d,i,v):
    txt=h(re.sub(r'\{([^{}|]+)\|[^{}|]+\}',r'\1',v))
    return f'''<div><p class="speech" lang="ja">{jp(v)}</p><p>{h(d['dialog'][i])}</p>
<details class="use"><summary>{h(d['ui'][12])} {i+1}</summary>
<textarea readonly spellcheck="false" rows="5" lang="ja" aria-label="問い合わせ {i+1}">{txt}</textarea>
<button type="button" hidden>{h(d['tools'][1])}</button></details></div>'''

def build_one(k,d):
    lang=language(k)
    url=address(k)
    u,b,n=d['ui'],d['bill'],d['next']
    head=h(d['title'])+' | CatCasa'
    desc=h(d['summary'])
    assets='../' if k!='en' else ''
    menu=variants=''
    for tag in TAGS:
        iso=language(tag)
        variants+=f'<link rel="alternate" hreflang="{iso}" href="{address(tag)}">\n'
        current=' aria-current="page"' if tag==k else ''
        menu+=f'<a href="{address(tag)}" hreflang="{iso}" lang="{iso}"{current}>{h(EDITIONS[tag][1])}</a>'
    raw={'good':u[7],'again':u[8],'select':u[9],'correct':u[10],'same':b[3],'lower':b[4],'edition':k}
    labels=h(json.dumps(raw,ensure_ascii=False,separators=(',',':')))
    refs,citations=linked(k,d)
    page_data={
        '@context':'https://schema.org','@type':'LearningResource',
        '@id':url+'#lesson','url':url,'name':d['title'],'description':d['summary'],
        'inLanguage':[lang,'ja'] if k!='ja' else 'ja','timeRequired':'PT10M',
        'learningResourceType':'Reading exercise','teaches':'賃貸広告の読み方','isAccessibleForFree':True,
        'author':PUBLISHER,'publisher':PUBLISHER,
        'datePublished':STAMP, 'citation':citations, 'image':SRC+k+'.png',
    }
    meta=json.dumps(page_data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    cards='\n'.join(screen(k,d,i) for i in range(3))
    lines=''.join(dialogue(d,i,v) for i,v in enumerate(ASK))
    publisher = {
        'en': ('CatCasa used AI to help write, translate and build this exercise.', 'Publisher and corrections'),
        'zh': ('本练习由 CatCasa 发布，撰写、翻译和编程使用了 AI 辅助。', '发布者和纠错方式'),
        'zh-hant': ('這份練習由 CatCasa 發布，撰寫、翻譯和程式設計使用了 AI 輔助。', '發布者與更正方式'),
        'ja': ('CatCasaはこの練習の執筆、翻訳、プログラム作成にAIを使用しました。', '発行元と訂正の連絡先'),
        'ko': ('CatCasa는 이 학습 자료의 집필과 번역, 코드 작성에 AI를 활용했습니다.', '발행처와 오류 신고'),
        'id': ('CatCasa menggunakan AI untuk membantu penulisan, penerjemahan, dan pemrograman latihan ini.', 'Penerbit dan koreksi'),
    }[k]
    message=SITE+'room-message/'+path(k)+'#area=tokyo'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{head}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{variants}<link rel="alternate" hreflang="x-default" href="{address('en')}">
{metadata(k)}
<link rel="alternate" type="{XML}" href="{SITE}studies.xml" title="CatCasa Rental Data">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="CatCasa">
<meta property="og:title" content="{h(d['title'])}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SRC}{k}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{h(b[7])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{assets}read.css">
<script type="application/ld+json">{meta}</script>
<script src="{assets}read.js" defer></script>
</head>
<body data-copy="{labels}">
<a href="#ad-1" class="skip">{h(u[11])}</a>
<header class="mast"><a href="{SITE}" class="brand" lang="en">CatCasa</a>
<nav aria-label="{h(u[0])}">{menu}</nav></header>
<main>
<div class="intro">
<div class="flag"><span>{h(d['line'])}</span><time datetime="2026-12-31">2026.12.31</time></div>
<h1>{h(d['headline'])}</h1>
<p class="lead">{h(d['lead'])}</p>
<p class="scope">{h(d['roles'])}</p>
<label id="control" hidden><input type="checkbox" id="ruby" checked> {h(u[1])}</label>
</div>
<form id="lesson" autocomplete="off">{cards}
<div class="actions" hidden><button type="submit">{h(u[5])}</button><button class="clear" type="reset">{h(u[6])}</button>
<strong role="status" id="score" aria-live="polite"></strong></div>
</form>
{billed(k,d)}
<section id="ask"><header><span class="num" aria-hidden="true">05</span><h2>{h(d['blocks'][4])}</h2></header>
<p>{h(d['dialog'][2])}</p><div class="two">{lines}</div>
<a class="follow" href="{message}">{h(n[0])} ↗</a></section>
<section id="sources"><h2>{h(d['blocks'][5])}</h2>{refs}<p>{h(n[3])}</p>
<p>{h(publisher[0])} <a href="{SITE}rent-library/{path(k)}#publisher">{h(publisher[1])}</a></p></section>
</main>
<footer><a href="#ad-1">{h(u[13])} ↑</a><a href="{RENTAL}">{h(n[1])}</a><a href="{SITE}#studies">{h(n[2])}</a>{footer(k)}</footer>
</body></html>
'''

def publish():
    OUT.mkdir(parents=True,exist_ok=True)
    for p in ('read.js','read.css'):
        (OUT/p).write_bytes((HERE/p).read_bytes())
    assert all((OUT/(k+'.png')).is_file() for k in TAGS)
    entries=[]
    for tag in TAGS:
        d=json.loads((HERE/'lang'/f'{tag}.json').read_bytes())
        root=OUT/path(tag)
        root.mkdir(parents=True,exist_ok=True)
        body=build_one(tag,d)
        (root/'index.html').write_text(body,encoding='utf8')
        entries.append((address(tag),language(tag),d['title'],d['summary']))
    return attach(entries)

if __name__=='__main__':print(len(publish()))
