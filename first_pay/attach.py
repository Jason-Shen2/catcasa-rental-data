"""Register the new interactive article in the research home, Atom feed and sitemap."""
from html import escape as h
from xml.etree import ElementTree as ET
import re
from .model import DOCS, TAGS, DATA, EXTENSION, address, language, part, example, publication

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
    new = [k for k in TAGS if address(k) not in old]
    if new:
        article = ""
        new.sort(key=publication,reverse=True)
        for k in new:
            url, v = address(k), DATA[k]
            article += f'''<entry xml:lang="{language(k)}">
<id>{url}</id>
<title>{h(v["title"])} | CatCasa</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{publication(k)}</updated>
<published>{publication(k)}</published>
<summary>{h(v["news"])}</summary>
<author><name>CatCasa</name><uri>https://catcasa.io/</uri></author>
</entry>
'''
        first = before.index('<entry ')
        stamp = max(EXTENSION,ET.fromstring(before).findtext("{*}updated"))
        head = re.sub(r'<updated>[^<]*</updated>', f'<updated>{stamp}</updated>', before[:first],count=1)
        after = head+article+before[first:]
        assert [e.text for e in ET.fromstring(after).findall("{*}entry/{*}id")] == [address(k) for k in new] + old
        feed.write_text(after,encoding="utf8")
    file = DOCS/"sitemap.xml"
    original = file.read_text(encoding="utf8")
    listed = [e.text for e in ET.fromstring(original).findall("{*}url/{*}loc")]
    entries = ''.join(f'<url><loc>{url}</loc></url>\n' for url in urls if url not in listed)
    if entries:
        assert len(listed)==len(set(listed))
        file.write_text(original.replace('</urlset>',entries+'</urlset>'),encoding="utf8")
    return urls
