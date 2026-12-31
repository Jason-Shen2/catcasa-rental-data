"""Register the new interactive article in the research home, Atom feed and sitemap."""
from html import escape as h
from xml.etree import ElementTree as ET
import re
from .model import DOCS, TAGS, DATA, STAMP, address, language, part, example

def attach():
    urls = [address(k) for k in TAGS]
    home = DOCS / "index.html"
    page = home.read_text(encoding="utf8")
    if 'id="first-pay"' not in page:
        links = ' · '.join(f'<a href="first-pay/{part(k)}" lang="{language(k)}" hreflang="{language(k)}">{h(DATA[k]["identity"][1])}</a>' for k in TAGS)
        assert (example("en")["peak"], example("en")["late"]) == (2280,2530)
        block = f'''<section class="block" id="first-pay">
<p class="kicker"><strong>Moving for work · CatCasa</strong><time datetime="2026-12-30">30 Dec 2026</time></p>
<h2><a href="first-pay/">How much cash do you need before your first paycheck?</a></h2>
<p>A £400 reimbursement can reduce your peak outlay by just £250. In this example, the move takes £2,280 up front. If the money comes after the second rent payment, the highest amount you need rises to £2,530.</p>
<p>Enter dates and amounts on your own device. Payments are counted before credits on the same day. The examples use invented amounts.</p>
<p>{links}</p>
</section>
'''
        marker = '<section class="block" id="exam-rent">'
        assert page.count(marker)==1
        page = page.replace(marker, block+marker)
        page = page.replace('<p class="rd-note">Planning a semester?', '<p class="rd-note">Moving for work? <a href="first-pay/">Check cash before your first paycheck</a>. Planning a semester?')
        home.write_text(page,encoding="utf8")
    feed = DOCS/"studies.xml"
    before = feed.read_text(encoding="utf8")
    old = [e.text for e in ET.fromstring(before).findall("{*}entry/{*}id")]
    if not set(urls).issubset(old):
        assert not set(urls).intersection(old)
        article = ""
        for k,url in zip(TAGS,urls,strict=True):
            v = DATA[k]
            article += f'''<entry xml:lang="{language(k)}">
<id>{url}</id>
<title>{h(v["title"])} | CatCasa</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{h(v["news"])}</summary>
<author><name>CatCasa</name><uri>https://catcasa.io/</uri></author>
</entry>
'''
        first = before.index('<entry ')
        stamp = max(STAMP,ET.fromstring(before).findtext("{*}updated"))
        head = re.sub(r'<updated>[^<]*</updated>', f'<updated>{stamp}</updated>', before[:first],count=1)
        after = head+article+before[first:]
        assert [e.text for e in ET.fromstring(after).findall("{*}entry/{*}id")] == urls + old
        feed.write_text(after,encoding="utf8")
    file = DOCS/"sitemap.xml"
    original = file.read_text(encoding="utf8")
    listed = [e.text for e in ET.fromstring(original).findall("{*}url/{*}loc")]
    entries = ''.join(f'<url><loc>{url}</loc></url>\n' for url in urls if url not in listed)
    if entries:
        assert len(listed)==len(set(listed)) and set(listed).isdisjoint(urls)
        file.write_text(original.replace('</urlset>',entries+'</urlset>'),encoding="utf8")
    return urls
