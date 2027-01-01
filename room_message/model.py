"""Local phrasebook. Question order and meaning stay stable across languages."""
import json
from functools import lru_cache
from research_index.data import names, targets, locale
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'
SLUG = 'room-message'
OUT = DOCS / SLUG
SITE = 'https://jason-shen2.github.io/catcasa-rental-data/'
BASE = SITE + SLUG + '/'
TAGS = tuple('en zh zh-hant it fr es pt de ja nl ko id'.split())
KEYS = tuple('area share bills cap first return minimum partial handover cleaning visit contract'.split())
PRESETS = (
    ('area', 'share', 'visit'),
    ('bills', 'cap', 'first', 'return'),
    ('minimum', 'partial', 'handover', 'cleaning'),
    ('first', 'visit', 'contract'),
)
STAMP = '2026-12-31T05:24:00Z'
DATA = {key: json.loads((HERE/'editions'/f'{key}.json').read_bytes()) for key in TAGS}
LIMIT = 4

def part(lang):
    return '' if lang == 'en' else lang + '/'

def address(lang):
    return BASE + part(lang)

def iso(lang):
    return DATA[lang]['id'][0]

def messages():
    return {k: dict(iso=iso(k), **{key:d[key] for key in ('hello','span','free','thanks')},
                    questions={key: d['questions'][key][1] for key in KEYS})
            for k,d in DATA.items()}

def build_message(lang, chosen=PRESETS[0]):
    d = DATA[lang]
    questions = [d['questions'][x][1] for x in KEYS if x in chosen]
    return '\n\n'.join([d['hello']+('' if lang in ('zh','zh-hant','ja') else ' ')+d['free'],
                         '\n'.join(f'{n}. {q}' for n,q in enumerate(questions,1)),d['thanks']])

REPLY = dict(IT='it', ES='es', DE='de', AT='de', BE='fr', FR='fr', PT='pt', JP='ja')

@lru_cache(maxsize=1)
def directory():
    places = names()
    areas = targets(places)
    assert set(REPLY) == {row['c'] for row in areas.values()}
    return places,areas

def guides(k):
    places,areas = directory()
    def choice(row):
        for tag in ([k,'zh','en'] if k=='zh-hant' else [k,'en']):
            if tag in row['versions']:
                return tag
        raise ValueError(k)
    return {key:[places[key][k],choice(row),'nl' if key=='leuven' else REPLY[row['c']]] for key,row in areas.items()}
