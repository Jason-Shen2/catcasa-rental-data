"""An offline check for the per-language subscription feeds and their readers."""
from collections import Counter
from html.parser import HTMLParser
import json
from xml.etree import ElementTree as ET
from library.model import DOCS, SITE, EDITIONS, canonical, path, language
from .atom import articles, feed, filename, NS, LANG, XML, HOLD, chooser, title, abstracts, SUBTITLES, COMBINED_ONLY

class Reader(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.feeds = []
        self.links = []
        self.canonicals = []
        self.feed(file.read_text(encoding='utf-8'))
        self.close()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a['href'])
        if a.get('type') == XML and tag in ('link', 'a'):
            if tag == 'link':
                assert a['rel'] == 'alternate'
                self.feeds.append(a['href'])
            else:
                self.links.append(a['href'])

def verify():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    original = ET.parse(DOCS/'studies.xml')
    rows = {x.findtext('{*}id'): x for x in original.findall('{*}entry')}
    assert original.findtext('{*}updated')==max(x.findtext('{*}updated')for x in rows.values())
    combined = {SITE+part:tag for part,tag in COMBINED_ONLY.items()}
    assert all(rows[url].attrib[LANG]==tag for url,tag in combined.items())
    expected = set(rows) - {SITE+name for name in HOLD} - set(combined)
    checked = Counter()
    root = DOCS/'index.html'
    assert chooser() in root.read_text(encoding='utf-8')
    assert Reader(root).links == [filename(tag) for tag in EDITIONS]
    assert {x.name for x in (DOCS/'feeds').glob('*.xml')} == {k+'.xml' for k in EDITIONS}
    assert set(SUBTITLES) == set(EDITIONS)
    assert len(set(SUBTITLES.values())) == len(EDITIONS)
    notes = abstracts()
    sizes = {}
    for tag, parts in articles().items():
        data = (DOCS/filename(tag)).read_bytes()
        assert feed(tag,parts) == data
        url = SITE+filename(tag)
        doc = ET.fromstring(data)
        assert doc.tag == '{'+NS+'}feed' and doc.attrib[LANG] == language(tag)
        assert doc.findtext('{*}id') == url and doc.findtext('{*}title') == title(tag)
        assert len(doc.findall('{*}subtitle')) == 1
        line = doc.findtext('{*}subtitle')
        assert line == line.strip() == SUBTITLES[tag] and 30 <= len(line) <= 200
        assert not any(bad in line for bad in ('<','>','http','@','\n'))
        assert doc.findtext('{*}author/{*}name') == 'CatCasa'
        assert doc.findtext('{*}author/{*}uri') == 'https://catcasa.io/'
        assert [a.attrib['href'] for a in doc.findall('{*}link') if a.attrib['rel'] == 'self'] == [url]
        assert doc.find("{*}link[@rel='alternate']").attrib['href'] == canonical(tag)
        dates = []
        for item in doc.findall('{*}entry'):
            link = item.findtext('{*}id')
            assert link in expected
            checked[link] += 1
            lang = item.attrib[LANG]
            assert lang == language(tag) or (tag == 'pt' and lang == 'pt')
            assert item.find('{*}link').attrib == {'rel':'alternate','type':'text/html','href':link}
            assert item.findtext('{*}author/{*}name') == 'CatCasa'
            assert item.findtext('{*}author/{*}uri') == 'https://catcasa.io/'
            note = notes.get(link.removeprefix(SITE))
            summary = item.findtext('{*}summary')
            assert len(summary) <= 380
            if note is not None:
                assert summary == note['summary'] and note['language'] == tag
                assert len(summary) < len(rows[link].findtext('{*}summary'))
            else:
                assert summary == rows[link].findtext('{*}summary')
            for name in ('title','published','updated'):
                value = item.findtext('{*}'+name)
                assert value and value == rows[link].findtext('{*}'+name)
            dates.append(item.findtext('{*}updated'))
        assert dates == sorted(dates,reverse=True)
        assert dates[0] == doc.findtext('{*}updated')
        sizes[tag] = len(dates)
        for section in ('exam-rent','rent-library','minimum-stay'):
            reader = Reader(DOCS/section/path(tag)/'index.html')
            assert reader.feeds == [url,SITE+'studies.xml']
            assert reader.links == [url]
            assert reader.canonicals == [SITE+section+'/'+path(tag)]
    assert Counter(expected) == checked
    from metro_search.subscription import FILES, PUBLISHED, WHEN, ABSTRACTS
    assert len(rows) == len(original.findall('{*}entry'))
    for lang,file in FILES.items():
        tag = lang.split('-')[0]
        article = SITE+'metro/'+file
        url = SITE+filename(tag)
        reader = Reader(DOCS/'metro'/(file or 'index.html'))
        assert reader.feeds == [url,SITE+'studies.xml']
        assert reader.links == [url] and reader.canonicals == [article]
        entry = rows[article]
        assert entry.findtext('{*}summary') == ABSTRACTS[lang]
        assert entry.findtext('{*}published') == PUBLISHED < WHEN == entry.findtext('{*}updated')
        assert checked[article] == 1 and entry.attrib[LANG] == lang
    return dict(combinedOnly=len(combined),shortAbstracts=len(notes), languageFeeds=sizes, linkedPages=3*len(EDITIONS)+len(FILES), articles=len(checked))

if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
