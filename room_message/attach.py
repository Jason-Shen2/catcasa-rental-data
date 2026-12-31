"""Add the original language versions to the Atom feed and XML map."""
from html import escape as h
import re
from xml.etree import ElementTree as ET
from .model import DOCS, TAGS, STAMP, DATA, address, iso

def attach():
    urls=[address(k) for k in TAGS]
    feed=DOCS/'studies.xml'
    original=feed.read_text(encoding='utf8')
    old=[e.text for e in ET.fromstring(original).findall('{*}entry/{*}id')]
    entries=[]
    for k,url in zip(TAGS,urls,strict=True):
        d=DATA[k]
        entries.append(f'''<entry xml:lang="{iso(k)}">
<id>{url}</id>
<title>{h(d['title'])} | CatCasa</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{h(d['intro'])}</summary>
</entry>
''')
    if not set(urls).issubset(old):
        assert set(urls).isdisjoint(old)
        first=original.index('<entry ')
        stamp=max(STAMP,ET.fromstring(original).findtext('{*}updated'))
        head=re.sub(r'<updated>[^<]*</updated>',f'<updated>{stamp}</updated>',original[:first],count=1)
        body=head+''.join(entries)+original[first:]
        assert [e.text for e in ET.fromstring(body).findall('{*}entry/{*}id')]==urls+old
        feed.write_text(body,encoding='utf8')

    sitemap=DOCS/'sitemap.xml'
    xml=sitemap.read_text(encoding='utf8')
    current=[e.text for e in ET.fromstring(xml).findall('{*}url/{*}loc')]
    if not set(urls).issubset(current):
        assert len(current)==len(set(current)) and set(urls).isdisjoint(current)
        extra=''.join(f'<url><loc>{url}</loc></url>\n' for url in urls)
        sitemap.write_text(xml.replace('</urlset>',extra+'</urlset>'),encoding='utf8')
    return urls
