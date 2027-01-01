"""A dated comparison of published windows, with local dates and no personal timetables."""
import csv, io, json, re, hashlib
from pathlib import Path
from datetime import date, timedelta
from urllib.parse import urlsplit
from library.model import DOCS, SITE, HOST, EDITIONS, path, language

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = SITE+'exam-rent/'
OUT = DOCS/'exam-rent'
CHECKED = '2026-12-29'
EDITION = '2027-01-01'
STAMP = CHECKED+'T12:55:00Z'
CASES = json.loads((HERE/'calendars.json').read_text(encoding='utf8'))
MESSAGES = json.loads((HERE/'messages.json').read_text(encoding='utf8'))
REQUEST = dict(ES='es', DE='de', IT='it', JP='ja', PT='pt', BE='fr', AT='de', FR='fr')
START = dict(en='verona', zh='paris', it='novara', fr='lyon', de='mannheim',
             ja='fukuoka', pt='porto', es='madrid', nl='brussels', ko='tokyo', id='lisbon')
START['zh-hant'] = 'barcelona'
LINKED = frozenset(('pt/lisbon','pt/porto','es/barcelona','es/madrid','de/vienna','ja/fukuoka','ja/tokyo',
                    'es/valencia','es/alicante','de/dresden','ja/yokohama','pt/aveiro'))
FIELDS = ('id','country','institution','programme','teaching_end','exam_start','exam_end',
          'checkout_after_teaching','checkout_after_exams','nights','checked','source')

def canonical(tag):
    return BASE+path(tag)

def source_text(tag):
    return json.loads((HERE/'locales'/(tag+'.json')).read_text(encoding='utf8'))

def route(tag, row):
    city = row['city_filter']
    locale = tag if (tag+'/'+city) in LINKED else EDITIONS[tag][-1]
    return HOST+'/'+locale+'/'+city,language(locale)

def label_date(tag, value):
    d = date.fromisoformat(value)
    if tag in ('zh','zh-hant','ja'):
        return f'{d.year}年{d.month}月{d.day}日'
    if tag=='ko':
        return f'{d.year}년 {d.month}월 {d.day}일'
    if tag in ('en','nl'):
        return d.isoformat()
    return d.strftime('%d.%m.%Y' if tag=='de' else '%d/%m/%Y')

def entries():
    assert len(CASES)==len({r['source'] for r in CASES})==len({r['id'] for r in CASES})==24
    assert set(REQUEST)=={r['country'] for r in CASES}
    for r in CASES:
        assert r.get('checked',CHECKED) in {CHECKED, EDITION}
        first, begin, final = [date.fromisoformat(r[k]) for k in ('teaching_end','exam_start','exam_end')]
        assert first < begin <= final and first.year==final.year==2027
        assert (final-first).days==r['nights']
        assert urlsplit(r['source']).scheme=='https' and urlsplit(r['source']).netloc
        assert re.fullmatch('[a-z-]+',r['id'])
        yield dict(r, checkout_after_teaching=(first+timedelta(days=1)).isoformat(),
                   checkout_after_exams=(final+timedelta(days=1)).isoformat(), checked=r.get('checked',CHECKED))

def table():
    data=io.StringIO()
    out=csv.DictWriter(data, fieldnames=FIELDS, extrasaction='ignore',lineterminator='\n')
    out.writeheader()
    for r in entries():
        assert all(not str(r[k]).startswith(('=','-','+','@','\t','\r')) for k in FIELDS)
        out.writerow(r)
    return data.getvalue()

def digest(data):
    return hashlib.sha256(data.encode('utf8')).hexdigest()
