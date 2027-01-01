"""Add navigation, a dated Atom item per translation, and twelve distinct URLs."""
from html import escape as h
import re, xml.etree.ElementTree as ET
from library.attach import splice
from .model import DOCS, EDITIONS, STAMP, canonical, path, language, source_text

def attach():
    f=DOCS/'index.html'
    page=f.read_text(encoding='utf8')
    editions=' · '.join(f'<a href="exam-rent/{path(k)}" lang="{language(k)}" hreflang="{language(k)}">{h(v[1])}</a>'for k,v in EDITIONS.items())
    intro=f'''<section class="block" id="exam-rent">
<p class="kicker"><strong>Student housing · CatCasa</strong><time datetime="2027-01-01">1 Jan 2027</time></p>
<h2><a href="exam-rent/">Will your lease last through exams?</a></h2>
<p>In the Tokyo spring example, regular undergraduate classes at Temple University Japan end on 12 April 2027. The exam period ends on 21 April. Moving checkout from 13 April to 22 April adds nine nights. A student whose last exam is on 15 April may need just three.</p>
<p>Check the dates for your programme against the linked university calendar. Compare the full cost of a lease extension with the cost of moving for the last few nights.</p>
<p><a href="exam-rent/#calendars">24 calendars in eight countries</a> · <a href="exam-rent/calendar.csv" download>Dates and calculations · CSV</a></p>
<p>{editions}</p>
</section>
'''
    where='<section class="block" id="rent-library">'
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
            t=source_text(k)
            news.append(f'''<entry xml:lang="{language(k)}">
<id>{canonical(k)}</id>
<title>{h(t['title'])}</title>
<link rel="alternate" type="text/html" href="{canonical(k)}"/>
<updated>2027-01-01T03:20:00Z</updated>
<published>{STAMP}</published>
<summary>{h(t['desc'])}</summary>
</entry>
''')
        updated=max("2027-01-01T03:20:00Z",ET.fromstring(raw).find('{*}updated').text)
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
