"""Add 7 editions of the campus distance study to the global feed and XML map."""
from html import escape as h
from xml.etree import ElementTree as ET
import re

from .model import LANG as LABELS,OUT,dest,origin,locale

STAMP='2026-12-31T17:12:04Z'
DOCS=OUT.parent

def attach():
    urls=[origin(k) for k in LABELS]
    entries=[]
    feed=DOCS/'studies.xml'
    original=feed.read_text(encoding='utf8')
    doc=ET.fromstring(original)
    old=[e.text for e in doc.findall('{*}entry/{*}id')]
    assert len(old)==len(set(old))
    for k,d in LABELS.items():
        url=origin(k)
        text=(dest(k)/'index.html').read_text(encoding='utf8')
        assert f'<link rel="canonical" href="{url}">' in text and f'<html lang="{locale(k)}">' in text
        assert f'<title>{h(d["title"])} | CatCasa</title>' in text and h(d['lead']) in text
        entries.append(f'''<entry xml:lang="{locale(k)}">
<id>{url}</id>
<title>{h(d['title'])} | CatCasa</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{h(d['lead'])}</summary>
</entry>
''')
    if not set(urls)<=set(old):
        assert set(urls).isdisjoint(old)
        first=original.index('<entry ')
        latest=max(STAMP,doc.findtext('{*}updated'))
        header=re.sub(r'<updated>[^<]*</updated>',f'<updated>{latest}</updated>',original[:first],count=1)
        new=header+''.join(entries)+original[first:]
        assert [e.text for e in ET.fromstring(new).findall('{*}entry/{*}id')]==urls+old
        feed.write_text(new,encoding='utf8')
    sm=DOCS/'sitemap.xml'
    xml=sm.read_text(encoding='utf8')
    paths=[e.text for e in ET.fromstring(xml).findall('{*}url/{*}loc')]
    assert len(paths)==len(set(paths))
    if not set(urls)<=set(paths):
        assert set(urls).isdisjoint(paths)
        extra=''.join(f'<url><loc>{url}</loc></url>\n' for url in urls)
        new=xml.replace('</urlset>',extra+'</urlset>')
        assert [e.text for e in ET.fromstring(new).findall('{*}url/{*}loc')]==paths+urls
        sm.write_text(new,encoding='utf8')
    return urls

if __name__=='__main__':print(len(attach()))
