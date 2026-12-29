"""Idempotent additions to the manually curated research home, sitemap, and Atom feed."""
from html import escape as h
from pathlib import Path
from xml.etree import ElementTree as ET
import re
from .build import canonical, PROFILES, COPY, HERE
DOCS=HERE.parent/'docs'
EDITED='2026-12-28T16:10:00Z'


def attach():
    path=DOCS/'index.html'
    old=path.read_text()
    nav=' · '.join(f'<a href="rent-deposit/{p["slug"]}{"/" if p["slug"] else ""}" hreflang="{p["lang"]}" lang="{p["lang"]}">{p["name"]}</a>'for p in PROFILES)
    section=f'''<section class="block" id="rent-deposit">
<p class="kicker"><strong>First payment</strong><time datetime="2026-12-28">28 Dec 2026</time></p>
<h2><a href="rent-deposit/">Does your first payment fit the rent budget?</a></h2>
<p>In Milan, 1,357 private room ads met an €800 rent limit. Of these, 685 also fit €1,600 for a month of rent and the entire deposit. Check 27,376 matched ads in 78 search areas and see how instalments change the first payment.</p>
<p><a href="rent-deposit/#compare">Choose an area →</a> · <a href="rent-deposit/#two">31 tests with two limits</a> · <a href="rent-deposit/pairs.csv" download>101 groups · CSV</a></p>
<p>{nav}</p>
</section>
'''
    if 'id="rent-deposit"' not in old:
        marker='<section class="block" id="erasmus-rent">'
        assert old.count(marker)==1
        old=old.replace(marker,section+marker)
    assert section in old
    title='CatCasa rental data | Monthly rents, deposits and student budgets'
    desc='Compare advertised rents, deposits, study grants and commute options. CatCasa publishes dated rental samples, methods and CSV tables for Europe and Japan.'
    updated=re.sub(r'<title>[^<]+</title>','<title>'+title+'</title>',old,count=1)
    for prop,val in [('name="description"',desc),('property="og:description"',desc),('property="og:title"',title),
                     ('name="twitter:description"',desc),('name="twitter:title"',title)]:
        updated=re.sub('<meta '+prop+' content="[^"]+">','<meta '+prop+' content="'+val+'">',updated,count=1)
    assert updated.count(desc)>=2 and updated.count(title)>=2
    if 'href="#rent-deposit"' not in updated:
        updated=updated.replace('<a href="#studies">Browse by city ↓</a>', '<a href="#rent-deposit">Rent and deposit ↓</a> <a href="#studies">Browse by city ↓</a>')
    assert 'href="#rent-deposit"' in updated
    path.write_text(updated)
    sm=DOCS/'sitemap.xml'
    atom=DOCS/'studies.xml'
    sx=sm.read_text()
    raw=atom.read_text()
    locs=[e.text for e in ET.fromstring(sx).findall('{*}url/{*}loc')]
    entries=[entry.find('{*}id').text for entry in ET.fromstring(raw).findall('{*}entry')]
    extra=[]
    for p in PROFILES:
        t=COPY[p['lang']]
        url=canonical(p)
        if url not in locs:
            sx=sx.replace('</urlset>',f'<url><loc>{url}</loc></url>\n</urlset>')
        if url not in entries:
            extra.append(f'''<entry xml:lang="{p["lang"]}">
<id>{url}</id>
<title>{h(t["title"])}</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{EDITED}</updated>
<published>{EDITED}</published>
<summary>{h(t["desc"])}</summary>
</entry>
''')
    if extra:
        assert len(extra)==len(PROFILES)
        edited=max(EDITED,ET.fromstring(raw).find('{*}updated').text)
        raw=re.sub(r'<updated>[^<]+</updated>',f'<updated>{edited}</updated>',raw,count=1)
        raw=raw.replace('<entry ',''.join(extra)+'<entry ',1)
    urls=[e.text for e in ET.fromstring(sx).findall('{*}url/{*}loc')]
    ids=[e.find('{*}id').text for e in ET.fromstring(raw).findall('{*}entry')]
    assert len(urls)==len(set(urls)) and len(ids)==len(set(ids))
    assert all(canonical(p) in urls and canonical(p) in ids for p in PROFILES)
    sm.write_text(sx)
    atom.write_text(raw)

if __name__=='__main__':attach()
