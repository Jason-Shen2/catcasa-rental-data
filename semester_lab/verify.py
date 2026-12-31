"""Offline regression tests. Run with python3 -B -m unittest semester_lab.verify."""
from collections import Counter
from copy import deepcopy
from html.parser import HTMLParser
import json
import re
import unittest
import xml.etree.ElementTree as ET
from .model import name, words, keys, base, sound, check, language, origin, DOCS, out, tables
from .arithmetic import verify, solve, defaults
from .build import render

def amounts(t):
    t = re.sub(r'(?<=\d)[,. \u202f\u00a0](?=\d{3}(?!\d))', '', t)
    return Counter(int(x) for x in re.findall('[0-9]+', t) if int(x) >= 10)

def same_figures(rows):
    if len(rows) != 8 or not all(len(r) == 5 for r in rows):
        raise ValueError('Incomplete exercise text')
    for en, row in zip(words['en']['rows'], rows):
        for source, text in zip(en, row):
            if amounts(source) != amounts(text):
                raise ValueError(text)

class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def get(self, tag):
        return [a for el, a in self.tags if el == tag]

def addresses(rel, q):
    return [el.text for el in ET.parse(DOCS / rel).findall(q)]

class Lesson(unittest.TestCase):
    def test_package(self):
        check()
        self.assertEqual(len(name), 8)
        for lang in name:
            self.assertEqual(sound(lang).read_text(), render(lang))

    def test_locale_amounts(self):
        # Counts and small durations are sometimes written in words. The exercise
        # model checks the actual options and answers, the check here catches
        # missing or transposed figures, including localized grouping characters.
        for lang in name:
            same_figures(words[lang]['rows'])

    def test_bad_translation(self):
        bad = deepcopy(words['en']['rows'])
        bad[1][1] = bad[1][1].replace('€1,400', '€1,450')
        with self.assertRaises(ValueError):
            same_figures(bad)

    def test_wrong_result(self):
        n = tables[3]['altanswers'][0]
        try:
            tables[3]['altanswers'][0] = n + 1
            with self.assertRaises(AssertionError):
                verify()
        finally:
            tables[3]['altanswers'][0] = n

    def test_results(self):
        self.assertEqual([solve(i, value) for i, value in enumerate(defaults)],
                         [12, 1415, 7, 50, 240, 142, 104, 2100])
        self.assertEqual(len(set(keys)), 8)
        verify()

    def test_feed(self):
        target = {origin(l) for l in name}
        for file, path in [('sitemap.xml', '{*}url/{*}loc'), ('studies.xml', '{*}entry/{*}id')]:
            ids = addresses(file, path)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual({u for u in ids if u.startswith(base)}, target)
        for l in name:
            ids = addresses(f'feeds/{l}.xml', '{*}entry/{*}id')
            self.assertEqual([u for u in ids if u.startswith(base)], [origin(l)])

    def test_html(self):
        for i, l in enumerate(name):
            html = sound(l).read_text()
            doc = Document(html)
            ids = [attrs['id'] for tag, attrs in doc.tags if 'id' in attrs]
            self.assertEqual(len(set(ids)), len(ids))
            self.assertTrue(set(keys).issubset(ids))
            self.assertEqual([a['href'] for a in doc.get('link') if a.get('rel') == 'canonical'], [origin(l)])
            self.assertEqual({a['hreflang']:a['href'] for a in doc.get('link')
                              if a.get('rel') == 'alternate' and 'hreflang' in a and a['hreflang'] != 'x-default'},
                             {language(k):origin(k) for k in name})
            self.assertEqual([a['srclang'] for a in doc.get('track') if 'default' in a], [language(l)])
            self.assertEqual(len(doc.get('track')), 8)
            self.assertEqual(len(doc.get('video')), 1)
            self.assertIn(f'semester-rent.pdf#page={1+2*i}"', html)
            self.assertEqual(len([a for a in doc.get('input') if a.get('type') == 'radio']), 24)
            for a in doc.get('a'):
                if a.get('href', '').startswith('#'):
                    self.assertIn(a['href'][1:], ids)
            for tag, attrs in doc.tags:
                self.assertNotIn(tag, ('iframe', 'object', 'form'))
                if 'src' in attrs:
                    self.assertFalse(attrs['src'].startswith(('http:', '//', 'data:')))
                    if '://' in attrs['src']:
                        self.assertTrue(attrs['src'].startswith(base))
                    else:
                        self.assertTrue((sound(l).parent / attrs['src']).is_file())
            data, = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
            meta = json.loads(data)
            self.assertEqual(meta['url'], origin(l))
            self.assertEqual(meta['inLanguage'], language(l))
            self.assertEqual(meta['video']['contentUrl'], base + 'eight-cities.mp4')
            self.assertEqual(meta['associatedMedia']['contentUrl'], base + 'semester-rent.pdf')
            self.assertEqual([a['url'] for a in meta['hasPart']], [origin(l)+'#'+k for k in keys])

    def test_privacy(self):
        self.assertNotRegex((out / 'lab.js').read_text(), r'fetch\s*\(|\.cookie\b|Storage\b|XMLHttpRequest\b|sendBeacon\b')
