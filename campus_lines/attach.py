"""Add the released comparison to the research home, related papers, feed and URL list."""
from html import escape as h
from xml.etree import ElementTree as ET
import re
from .data import DOCS, EDITION, SITE, ROOT, STAMP, path, url
from .build import text

def attach():
    p=DOCS/'index.html'
    home=p.read_text(encoding='utf8')
    nav=' · '.join(f'<a href="campus-lines/{path(lang)}" hreflang="{k}" lang="{k}">{name}</a>'
                   for lang,(k,name,_) in EDITION.items())
    section=f'''<section class="block" id="campus-lines">
<p class="kicker"><strong>Student housing · Milan and Paris</strong><time datetime="2026-12-29">29 Dec 2026</time></p>
<h2><a href="campus-lines/">Which second line adds more rentals near campus?</a></h2>
<p>For a room up to €850 near Bocconi, M2 matched 158 ads. M4 matched 140. Since 90 appeared in both, adding M4 gives 50 more ads to check. Compare 19 campus searches in Milan and Paris, then open the same filters on the map.</p>
<p><a href="campus-lines/#examples">See a comparison for each campus</a> · <a href="campus-lines/pairs.csv" download>2,332 two-line comparisons · CSV</a></p>
<p>{nav}</p>
</section>
'''
    before='<section class="block" id="rent-deposit">'
    if 'id="campus-lines"'not in home:
        assert home.count(before)==1
        home=home.replace(before,section+before)
        jump='<a href="#rent-deposit">Rent and deposit ↓</a>'
        assert home.count(jump)==1
        home=home.replace(jump,'<a href="#campus-lines">Campus and metro ↓</a> '+jump)
    assert section in home and home.count('href="#campus-lines"')==1
    p.write_text(home,encoding='utf8')

    # One link on each related historical page, without changing its source table.
    for file,lang,words in [
        ('milan-campus-map.html','en','Compare two line filters around one campus in the 29 December sample'),
        ('milan-design-rooms.html','zh','用 12 月 29 日新址样本对比两条地铁线'),
        ('milan-trois-ecoles.html','fr','Comparer deux lignes pour un seul campus avec le relevé du 29 décembre'),
        ('methods.html','en','Read about the separate campus and line comparisons from 29 December'),
        ('metro/index.html','en','Try two lines by campus, using the 29 December sample'),
        ('metro/it.html','it','Confronta due linee per sede con i dati del 29 dicembre'),
        ('metro/zh.html','zh','按校区对比两条线，使用 12 月 29 日的独立样本'),
    ]:
        p=DOCS/file
        body=p.read_text(encoding='utf8')
        anchor='</aside>'
        item=f'\n<a href="{url(lang)}">{words}</a>'
        if item not in body:
            begin=body.index('<aside class="campus-revision"')
            end=body.index(anchor,begin)
            body=body[:end]+item+body[end:]
        assert body.count(item)==1
        p.write_text(body,encoding='utf8')

    feed=DOCS/'studies.xml'
    raw=feed.read_text(encoding='utf8')
    def ids(doc):return [s.find('{*}id').text for s in ET.fromstring(doc).findall('{*}entry')]
    original=ids(raw)
    missing=[]
    for lang,(tag,label,_) in EDITION.items():
        canonical=url(lang)
        if canonical in original:continue
        t=text(lang)
        missing.append(f'''<entry xml:lang="{tag}">
<id>{canonical}</id>
<title>{h(t["title"])}</title>
<link rel="alternate" type="text/html" href="{canonical}"/>
<updated>{STAMP}</updated>
<published>{STAMP}</published>
<summary>{h(t["description"])}</summary>
</entry>
''')
    if missing:
        assert len(missing)==len(EDITION)
        revised=max(STAMP,ET.fromstring(raw).find('{*}updated').text)
        raw=re.sub(r'<updated>[^<]+</updated>',f'<updated>{revised}</updated>',raw,count=1)
        raw=raw.replace('<entry ',''.join(missing)+'<entry ',1)
    new=ids(raw)
    assert len(new)==len(set(new)) and all(url(k)in new for k in EDITION)
    feed.write_text(raw,encoding='utf8')

    sm=DOCS/'sitemap.xml'
    sx=sm.read_text(encoding='utf8')
    def locs(data):return [x.text for x in ET.fromstring(data).findall('{*}url/{*}loc')]
    before=locs(sx)
    for key in EDITION:
        if url(key)not in before:
            sx=sx.replace('</urlset>',f'<url><loc>{url(key)}</loc></url>\n</urlset>')
    after=locs(sx)
    assert len(after)==len(set(after)) and all(url(k)in after for k in EDITION)
    sm.write_text(sx,encoding='utf8')
