"""Publish a static classroom activity separately from empirical rent tables."""
import re
from xml.etree import ElementTree as ET
from html import escape

from library.model import DOCS, SITE
SLUG = 'fle-logement/'
STAMP = '2026-12-31T08:58:00Z'
TITLE = 'Louer une chambre à Lyon · Activité FLE A2-B1 et corrigé'
SUMMARY = ('Lisez une annonce de colocation, écrivez à Camille et négociez la remise des clés. '
           'Une activité de français de 30 minutes avec deux rôles, fiche PDF et corrigé.')

def attach():
    url = SITE + SLUG
    lesson = DOCS / SLUG
    assert all((lesson/key).is_file() for key in ('index.html','chambre-a-lyon.pdf','atelier.css','atelier.js'))
    html = (lesson/'index.html').read_text(encoding='utf8')
    assert f'<link rel="canonical" href="{url}">' in html
    assert f'<title>{TITLE} | CatCasa</title>' in html and f'content="{SUMMARY}"' in html
    f = DOCS / 'studies.xml'
    original = f.read_text(encoding='utf8')
    tree = ET.fromstring(original)
    old = [e.text for e in tree.findall('{*}entry/{*}id')]
    if url not in old:
        entry = f'''<entry xml:lang="fr">
<id>{url}</id>
<title>{escape(TITLE)} | CatCasa</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{escape(SUMMARY)}</summary>
</entry>
'''
        start = original.index('<entry ')
        latest = max(tree.findtext('{*}updated'), STAMP)
        intro = re.sub(r'<updated>[^<]+</updated>', f'<updated>{latest}</updated>',original[:start], count=1)
        xml = intro+entry+original[start:]
        assert [e.text for e in ET.fromstring(xml).findall('{*}entry/{*}id')] == [url]+old
        f.write_text(xml, encoding='utf8')
    m = DOCS / 'sitemap.xml'
    source = m.read_text(encoding='utf8')
    paths = [e.text for e in ET.fromstring(source).findall('{*}url/{*}loc')]
    if url not in paths:
        xml = source.replace('</urlset>', f'<url><loc>{url}</loc></url>\n</urlset>')
        assert [e.text for e in ET.fromstring(xml).findall('{*}url/{*}loc')] == paths+[url]
        m.write_text(xml, encoding='utf8')
    return [url]
