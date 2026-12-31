"""Check the delivered static exercise, audio and sitemap. Run with python3 -B -m key_audio.verify."""
from xml.etree import ElementTree as ET
from .model import *
from .build import render


def main():
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    verify()
    html = (TARGET/'index.html').read_text(encoding='utf8')
    assert render() == html
    assert html.count(f'<link rel="canonical" href="{URL}">') == 1
    assert (TARGET/'transcript.txt').read_text(encoding='utf8') == plain()
    assert (TARGET/'keys-at-eight.vtt').read_text(encoding='utf8') == track()
    for asset in ['listen.js', 'listen.css']:
        assert (HERE/asset).read_bytes() == (TARGET/asset).read_bytes()
    pdf = 'collecting-your-keys.pdf'
    assert hashlib.sha256((TARGET/pdf).read_bytes()).hexdigest() == '5c2c1e8dea373b04e73d90cb2f6a38257e5220a4d97325db1837f59dc6e20b2d'

    [raw] = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    schema = json.loads(raw)
    assert schema['@type'] == 'LearningResource' and schema['url'] == URL
    assert schema['datePublished'] == DATE and schema['isAccessibleForFree'] is True
    assert schema['associatedMedia']['contentUrl'] == URL + pdf
    audio = schema['audio']
    assert audio['contentUrl'] == URL+'keys-at-eight.mp3' and audio['encodingFormat'] == 'audio/mpeg'
    assert audio['transcript'] == ' '.join(x['text'] for x in LINES)
    assert audio['duration'] == 'PT1M3.03S' and RECORD['seconds'] == 63.03
    assert all(t not in html.lower() for t in ['<iframe', '<form', ' autoplay', 'noindex'])

    marks = [(int(a), int(b)) for a,b in re.findall(r'data-begin="(\d+)" data-end="(\d+)"', html)]
    chapters = [[x for x in LINES if x['chapter'] == k] for k in range(1,5)]
    assert marks == [ranges(q) for q in QUESTIONS] + [(row[0]['start'],row[-1]['end']) for row in chapters]
    for i,x in enumerate(LINES):
        assert f'data-line="{i}" data-time="{x["start"]}" data-until="{x["end"]}">' in html
    assert [q['answers'] for q in QUESTIONS] == [
        ['pharmacy'],['bookshop'],['office'],['gym'],['orange'],
        ['windows'],['lockers'],['8','eight'],['side'],['porter']]
    assert html.count('data-explain') == len(QUESTIONS)*len(LANGS)

    for filename in ['studies.xml', 'feeds/en.xml']:
        feed = ET.parse(DOCS/filename)
        [entry] = [e for e in feed.findall('{*}entry') if e.findtext('{*}id') == URL]
        assert any(e.get('href') == URL for e in entry.findall('{*}link'))
    locations = [e.text for e in ET.parse(DOCS/'sitemap.xml').findall('{*}url/{*}loc')]
    assert locations.count(URL) == 1
    assert SLUG in (DOCS/'index.html').read_text(encoding='utf8')
    print("10 tasks, 80 explanations, 14 clips, 18 cues, original files, structured data and navigation verified")


if __name__ == '__main__':
    main()
