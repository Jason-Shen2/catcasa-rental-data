"""Augment the server-rendered list after each study and its feeds have been built."""
from html import escape
import json
import re

from catalogue import card, NAMES
from .data import (DOCS, EDITIONS, covers, editions, interactions, names, targets, videos)

def area_options(places,d):
    labels = d['countries']['en']
    parts = []
    for code,country in sorted(labels.items(),key=lambda x:x[1]):
        parts.append(f'<optgroup data-c="{code}" label="{escape(country)}">')
        for key,v in places.items():
            if v['country']==code:
                parts.append(f'<option value="{key}">{escape(v["en"])}</option>')
        parts.append('</optgroup>')
    return ''.join(parts)

def annotate(key,kind,places,versions,data):
    first = next(iter(versions))
    label = data['ui'][first][kind]
    obj = card(label, ' '.join(places), versions)
    return obj.replace('<li ', f'<li data-topic="{key}" data-kind="{kind}" ',1)

def attach():
    home = DOCS/'index.html'
    body = home.read_text(encoding='utf8')
    # Preserve both existing direct links and the independently maintained source notes.
    first = body.index('<section id="studies"')
    last = body.index('</section>',first)+len('</section>')
    directory = body[first:last]
    if 'id="rd-meta"' in directory:
        return
    places = names()
    areas = targets(places)
    data = interactions(places,areas)
    source = json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    assert set(NAMES)==set(EDITIONS)
    tools = editions()
    coverage = covers(areas)
    assert set(tools)==set(coverage)
    highlights = []
    for topic,variants in tools.items():
        highlights.append(annotate(topic,'tool',coverage[topic],variants,data))
    films = videos()
    for k,versions in films.items():
        cities = ['bruxelles'] if k=='brussels' else ['madrid','barcelona'] if k=='madrid' else [k]
        highlights.append(annotate('video-'+k,'film',cities,versions,data))
    assert set(areas)==({i for linked in coverage.values() for i in linked} |
                       {i for cities in re.findall(r'data-cities="([^"]+)"',directory) for i in cities.split()})
    city = re.search(r'<select id="rd-city">.*?</select>',directory).group(0)
    directory = directory.replace(city,'<select id="rd-city"><option value="">All areas</option>'+area_options(places,data)+'</select>')
    opening = re.search(r'<ul id="rd-list" class="articles" data-studies="(\d+)" data-tools="(\d+)">',directory)
    counts = dict(studies=int(opening[1]),tools=len(tools)+int(opening[2]),films=len(films),areas=len(areas))
    intro = data['ui']['en']['words'][2].format(**counts)
    directory = directory.replace('Studies and tools</h2>', 'Studies, tools and videos</h2>')
    directory = re.sub(r'<p>Explore .*?</p>', '<p id="rd-intro">'+escape(intro)+'</p>',directory,count=1)
    directory = directory.replace('id="rd-city-label">City<','id="rd-city-label">City or area<')
    counts_html = ' '.join(f'data-{key}="{n}"' for key,n in counts.items())
    listing = f'<ul id="rd-list" class="articles" {counts_html}>'
    extra = """<aside id="rd-context" hidden>
<div><a id="rd-guide" href="https://catcasa.io/cities">Rental guides</a><span id="rd-target"></span></div>
<p id="rd-note"></p><a id="rd-other" href="#studies" hidden>All languages</a>
</aside>
"""
    directory = directory.replace(opening[0],extra+listing+''.join(highlights))
    directory = directory.replace('</section>','<script type="application/json" id="rd-meta">'+source+'</script>\n</section>')
    # Put the searchable index immediately below the main example. The detailed
    # introductions remain linked to their own fragment identifiers.
    head = body[:first]
    a = head.index('<section class="block" id="minimum-stay">')
    top = head[:a].replace('Browse by city ↓',f'Browse {len(places)} areas ↓')
    top = top.replace('href="reading.css"','href="reading.css?v=2"').replace('src="reading.js"','src="reading.js?v=10"')
    home.write_text(top+directory+'\n'+head[a:]+body[last:],encoding='utf-8')
    print('Reading directory',counts,'with',len(NAMES),'languages')
