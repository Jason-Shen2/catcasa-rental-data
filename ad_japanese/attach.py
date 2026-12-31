"""Insert all six language editions together. Preserve earlier article metadata."""
from html import escape as h
from xml.etree import ElementTree as ET
import re
from library.model import DOCS

STAMP='2026-12-31T10:30:00Z'

def attach(rows):
    urls=[x[0] for x in rows]
    assert len(set(urls))==len(rows)==6
    f=DOCS/'studies.xml'
    original=f.read_text(encoding='utf8')
    doc=ET.fromstring(original)
    items=[e.text for e in doc.findall('{*}entry/{*}id')]
    assert len(items)==len(set(items))
    if not set(urls)<=set(items):
        assert set(urls).isdisjoint(items)
        entries=''.join(f'''<entry xml:lang="{iso}">
<id>{url}</id>
<title>{h(title)} | CatCasa</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{h(summary)}</summary>
</entry>
''' for url,iso,title,summary in rows)
        first=original.index('<entry ')
        latest=max(STAMP,doc.findtext('{*}updated'))
        header=re.sub(r'<updated>[^<]*</updated>',f'<updated>{latest}</updated>',original[:first],count=1)
        new=header+entries+original[first:]
        assert [e.text for e in ET.fromstring(new).findall('{*}entry/{*}id')]==urls+items
        f.write_text(new,encoding='utf8')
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
