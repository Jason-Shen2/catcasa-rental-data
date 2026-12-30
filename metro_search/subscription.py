"""Share the new counts on the original article URLs. The archive keeps its date."""
from html import escape
from xml.etree import ElementTree as ET
import re

from .data import BASE, COPY, COUNTS, OUT, WHEN

# First public Pages deployment of all three canonical URLs (8685141190).
PUBLISHED = "2026-12-19T09:54:47Z"
FILES = {"en": "", "it": "it.html", "zh-Hans": "zh.html"}
ABSTRACTS = {
    "en": "M1 matched 392 room ads in Milan at €650 a month or less. M2 matched 256, including 124 already on M1. Searching both gave 524 different listings. CatCasa counted listing IDs on 30 December 2026. Different ads can describe the same room. Check dates and fees with the provider.",
    "it": "Con un tetto di 650 € al mese, la ricerca di stanze a Milano ha dato 392 annunci sulla M1 e 256 sulla M2. I due elenchi ne avevano 124 in comune, per un totale di 524 annunci distinti. CatCasa ha contato gli identificativi il 30 dicembre 2026. Più annunci possono indicare la stessa stanza. Verifica date e spese con chi affitta.",
    "zh-Hans": "在米兰找月租不超过 650 欧元的单间，M1 沿线有 392 条挂牌，M2 沿线有 256 条。其中 124 条两边都有，两线合并后共 524 条。CatCasa 按 2026 年 12 月 30 日的挂牌编号去重，同一间房仍可能对应多个编号。入住日期和额外费用需向出租方确认。",
}

def attach():
    f = OUT.parent / 'studies.xml'
    data = f.read_text(encoding='utf-8')
    tree = ET.fromstring(data)
    urls = {BASE + path for path in FILES.values()}
    existing = [e.text for e in tree.findall('{*}entry/{*}id')]
    if len(existing) != len(set(existing)):
        raise ValueError("Duplicate item in studies.xml")
    row = COUNTS["650"]
    if (row["M1"], row["M2"], row["M1+M2"]) != (392, 256, 524):
        raise ValueError("Review abstracts before changing the data")
    entries = []
    for lang, file in FILES.items():
        url = BASE + file
        title = escape(COPY[lang.split('-')[0]]['tab'])
        entries.append(f'''<entry xml:lang="{lang}">
<id>{url}</id>
<title>{title}</title>
<link rel="alternate" type="text/html" href="{url}"/>
<updated>{WHEN}</updated>
<published>{PUBLISHED}</published>
<summary>{escape(ABSTRACTS[lang])}</summary>
</entry>
''')
    block = ''.join(entries)
    if not urls.isdisjoint(existing):
        if block not in data:
            raise ValueError("Partial or outdated metro entries. Regenerate from render.py")
        return
    stamp = max(WHEN, tree.findtext('{*}updated'))
    data = re.sub(r'<updated>[^<]+</updated>', f'<updated>{stamp}</updated>', data, count=1)
    data = data.replace('<entry ', block + '<entry ', 1)
    ids = [e.text for e in ET.fromstring(data).findall('{*}entry/{*}id')]
    if len(ids) != len(existing) + len(urls) or set(ids) != urls | set(existing):
        raise ValueError("Unexpected combined feed IDs")
    f.write_text(data, encoding='utf-8')
