"""Link the collection from the research home, methods, Atom feed and sitemap."""
from html import escape as h
import re
import xml.etree.ElementTree as ET
from .model import DOCS, EDITIONS, STAMP, REVISED, URL, path, canonical, language
from .build import text

def splice(data, old, new):
    if new not in data:
        assert data.count(old)==1, old
        return data.replace(old,new,1)
    return data

def attach():
    home=DOCS/'index.html'
    page=home.read_text(encoding='utf-8')
    top='<a href="#campus-lines">Campus and metro ↓</a>'
    page=splice(page,top,'<a href="rent-library/">Find a rent figure →</a> '+top)
    page=splice(page,'<a href="./#files">Data</a>','<a href="rent-library/#tables">Data</a>')
    nav=' · '.join(f'<a href="rent-library/{path(k)}" lang="{v[0]}" hreflang="{v[0]}">{h(v[1])}</a>' for k,v in EDITIONS.items())
    block=f'''<section class="block" id="rent-library">
<p class="kicker"><strong>Data library · CatCasa</strong><time datetime="2026-12-31">31 Dec 2026</time></p>
<h2><a href="rent-library/">Find a monthly rent and cite its source</a></h2>
<p>On 26 December the median asking rent for a private bedroom in the Berlin search was €682.50 across 624 ads. The middle half ranged from €610 to €799. Choose an area and home type to get the date, sample size and original table for your comparison.</p>
<p>The Rent Atlas covers 194 search areas in eight countries. Its Tokyo sample covers private and shared bedrooms. A separate 31 December study covers starting rents for furnished apartments in seven Japanese markets and bedroom ads in Tokyo. For Europe, compare private rooms in two distance bands around university buildings.</p>
<p><a href="rent-library/#tables">Browse 29 CSV files from fourteen studies</a> · <a href="rent-library/tables.csv" download>Table index with checksums</a> · <a href="rent-library/#references">Citations for reference managers</a> · <a href="rent-library/catalog.jsonld">Data catalog in JSON-LD</a></p>
<p>{nav}</p>
<p><a href="https://catcasa.io/en/about">CatCasa</a> publishes the data and runs a rental search site. AI assisted with writing, translation and code. <a href="rent-library/#publisher">Report a possible error</a> with the table name and observation date.</p>
</section>
'''
    where='<section class="block" id="campus-lines">'
    page=splice(page,where,block+where)
    page=splice(page,'<section id="files" class="block"><h2>Download the data</h2>',
                '<section id="files" class="block"><h2>Original tables from 17 December 2026</h2>\n'
                '<p>These downloads and the citation file cover the original 36 markets. '
                'Open the <a href="rent-library/#tables">data library</a> for later observations, sources and checksums.</p>')
    page=splice(page,'>Citation file</a>','>Citation file for 17 December</a>')
    home.write_text(page,encoding='utf8')

    methods=DOCS/'methods.html'
    page=methods.read_text(encoding='utf8')
    subtitle='<h2>Where the numbers come from</h2>'
    page=splice(page,subtitle,'<p>These methods describe the original tables from 17 December 2026. '
                'For the later Rent Atlas and related studies, <a href="rent-library/#tables">look up the observation date '
                'and read the method for that study</a>. Sample sizes and filters can differ.</p>\n'+subtitle)
    notice = ('<h2 id="corrections">How to check a figure</h2>'
              '<p>Look up the date and the housing type before comparing two figures. '
              'On 26 December the <a href="rent-library/#atlas">Tokyo Atlas sample</a> included 73 private and 21 shared bedroom ads. '
              'On 31 December the <a href="japan-rent/#counts">starting-rent study</a> also covered 955 furnished apartments in Tokyo. '
              'The difference in coverage alone cannot establish a rise in the number of homes.</p>'
              '<p>For a downloadable table, check the columns and SHA-256 in the <a href="rent-library/#tables">index</a>. '
              'The figures describe ads. Each study explains exclusions and thresholds. '
              'CatCasa runs a rental search service and uses AI to assist with editing, translation and code. '
              'To request a correction, <a href="rent-library/#publisher">contact CatCasa</a> with the table name, row and date. '
              'Please leave out names, addresses and private documents.</p>')
    page=splice(page,'<p class="smallprint">Suggested citation',notice+'<p class="smallprint">Suggested citation')
    methods.write_text(page,encoding='utf8')

    feed=DOCS/'studies.xml'
    raw=feed.read_text(encoding='utf8')
    def ids(xml):
        return [i.text for i in ET.fromstring(xml).findall('{*}entry/{*}id')]
    existing=ids(raw)
    missing=[k for k in EDITIONS if canonical(k) not in existing]
    if missing:
        assert len(missing)==len(EDITIONS)
        lines=[]
        for k in missing:
            t=text(k)
            lines.append(f'''<entry xml:lang="{language(k)}">
<id>{canonical(k)}</id>
<title>{h(t['title'])}</title>
<link rel="alternate" type="text/html" href="{canonical(k)}"/>
<updated>{REVISED}</updated>
<published>{STAMP}</published>
<summary>{h(t['summary'])}</summary>
</entry>
''')
        updated=max(REVISED,ET.fromstring(raw).find('{*}updated').text)
        raw=re.sub(r'<updated>[^<]+</updated>',f'<updated>{updated}</updated>',raw,count=1)
        raw=raw.replace('<entry ',''.join(lines)+'<entry ',1)
    urls={canonical(k) for k in EDITIONS}
    assert set(ids(raw))==set(existing)|urls and len(ids(raw))==len(set(ids(raw)))
    feed.write_text(raw,encoding='utf8')

    sm=DOCS/'sitemap.xml'
    sx=sm.read_text(encoding='utf8')
    def locs(data):
        return [x.text for x in ET.fromstring(data).findall('{*}url/{*}loc')]
    before=locs(sx)
    for key in EDITIONS:
        if canonical(key)not in before:
            sx=sx.replace('</urlset>',f'<url><loc>{canonical(key)}</loc></url>\n</urlset>')
    after=locs(sx)
    assert set(after)==set(before)|urls and len(after)==len(set(after))
    sm.write_text(sx,encoding='utf8')
