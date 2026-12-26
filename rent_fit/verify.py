"""Rebuild both languages in memory. Supply --atlas all.csv for the original input check."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import struct
from xml.etree import ElementTree as ET
import build
p=argparse.ArgumentParser()
p.add_argument('--atlas',type=Path)
args=p.parse_args()
if args.atlas:
    source=args.atlas.read_bytes()
    assert sha256(source).hexdigest()=='c6eeba3648f7e14bf1c89e1ad39d9ae8084751e6fe8313a50ad97470062ba5b4'
    raw=list(csv.DictReader(StringIO(source.decode('utf8'))))
    saved=list(csv.DictReader((build.HERE/'eur.csv').read_text(encoding='utf8').splitlines()))
    assert len(raw)==267 and [r for r in raw if r['currency']=='EUR']==saved
rows=build.read()
base=build.OUT.parent
assert (build.OUT/'budget-thresholds.csv').read_text(encoding='utf8')==build.csv_export(rows)
feed=ET.parse(base/'studies.xml').getroot()
mapUrls=[e.text for e in ET.parse(base/'sitemap.xml').iter('{*}loc')]
if not mapUrls:
    mapUrls=[e.text for e in ET.parse(base/'sitemap.xml').findall('.//{*}loc')]
assert len(mapUrls)==len(set(mapUrls))
entries=[entry.find('{*}id').text for entry in feed.findall('{*}entry')]
for zh in (False,True):
    path='zh/' if zh else ''
    html=(build.OUT/path/'index.html').read_text(encoding='utf8')
    assert html==build.build(rows,zh)
    c=build.canonical(zh)
    assert mapUrls.count(c)==entries.count(c)==1
    assert 'href="rent-fit/'+path+'"' in (base/'index.html').read_text(encoding='utf8')
    assert html.count('data-area=')==265 and 'hidden" data-area=' not in html
    assert html.count('id="madrid-rome"')==1 and '€695' in html
    assert len([r for r in rows.values() if r['type']=='room' and r['mid']<=70000])==115
    data=(build.OUT/('compare-zh.png' if zh else 'compare-en.png')).read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==(1200,630)
print('Two editions, 265 euro groups, five thresholds, two charts, Atom and sitemap OK.')
