"""Add the public study to the home page, main feed and XML index once."""
from html import escape as h
import re
from xml.etree import ElementTree as ET
from library.attach import splice
from .model import DOCS, EDITIONS, STAMP, FILE, canonical, path, language, message

def attach():
    f=DOCS/'index.html'
    page=f.read_text(encoding='utf8')
    editions=' · '.join(f'<a href="minimum-stay/{path(k)}" lang="{language(k)}" hreflang="{language(k)}">{h(v[1])}</a>' for k,v in EDITIONS.items())
    intro=f'''<section class="block" id="minimum-stay">
<p class="kicker"><strong>Student housing · CatCasa</strong><time datetime="2026-12-30">30 Dec 2026</time></p>
<h2><a href="minimum-stay/">Can you rent a room in Bologna for five months at €800 a month or less?</a></h2>
<p>Of 341 room ads asking €800 a month or less, 168 listed a minimum stay of five months or less. At six months, 322 passed. A higher rent limit of €900 for the original five months added only four.</p>
<p>Compare minimum stays for 90 search areas in seven European countries. The sample covers 29,988 Spacest ads on CatCasa. Source updates were partial. Check dates and charges separately.</p>
<p><a href="minimum-stay/#compare">Compare two areas →</a> · <a href="minimum-stay/{FILE}" download>Monthly limits · CSV</a></p>
<p>{editions}</p>
</section>
'''
    where='<section class="block" id="exam-rent">'
    if 'id="minimum-stay"'not in page:
        f.write_text(splice(page,where,intro+where),encoding='utf8')
    feed=DOCS/'studies.xml'
    raw=feed.read_text(encoding='utf8')
    def ids(xml):
        return [str(n.text)for n in ET.fromstring(xml).findall('{*}entry/{*}id')]
    before=ids(raw)
    urls={canonical(key)for key in EDITIONS}
    if urls.isdisjoint(before):
        news=[]
        for k in EDITIONS:
            t=message(k)
            news.append(f'''<entry xml:lang="{language(k)}">
<id>{canonical(k)}</id>
<title>{h(t['title'])}</title>
<link rel="alternate" type="text/html" href="{canonical(k)}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{h(t['desc'])}</summary>
</entry>
''')
        updated=max(STAMP,ET.fromstring(raw).find('{*}updated').text)
        raw=re.sub(r'<updated>[^<]+</updated>',f'<updated>{updated}</updated>',raw,count=1)
        raw=raw.replace('<entry ',''.join(news)+'<entry ',1)
    after=ids(raw)
    assert len(after)==len(set(after)) and set(after)==set(before)|urls
    feed.write_text(raw,encoding='utf8')
    sm=DOCS/'sitemap.xml'
    raw=sm.read_text(encoding='utf8')
    def locs(s):return [el.text for el in ET.fromstring(s).findall('{*}url/{*}loc')]
    before=locs(raw)
    block=''.join(f'<url><loc>{canonical(k)}</loc></url>\n'for k in EDITIONS if canonical(k)not in before)
    raw=raw.replace('</urlset>',block+'</urlset>')
    after=locs(raw)
    assert len(after)==len(set(after)) and set(after)==set(before)|urls
    sm.write_text(raw,encoding='utf8')
