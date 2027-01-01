"""Shared inputs for the static pages and the single study entry in each language."""
import json
from html import escape
from library.model import DOCS, HOST, SITE, PUBLISHER, EDITIONS, path, language, atlas_lang
from research_index.data import names, LOCAL
from library.build import text as library_text
from .audit import HERE,OBSERVED,DIGESTS,COUNTRIES,STARTS,DURATIONS,MAIN,PAIRS,read
out=DOCS/'lease-dates'
base=SITE+'lease-dates/'
stamp='2027-01-01T06:18:40Z'
repo='https://github.com/jason-shen2/catcasa-rental-data/tree/main/calendar_dates'
keys,areas,grid,change=read()
places=names()
assert all(places[k]['country']==c for k,c in areas.items())
words=json.loads((HERE/'words.json').read_bytes())
name={tag:EDITIONS[tag][1]for tag in words}
assert set(words)==set(EDITIONS) and all(list(w)==list(words['en']) and len(w)==50 for w in words.values())
def text(tag):return words[tag]
def origin(tag):return base+path(tag)
def sound(tag):return out/path(tag)/'index.html'
def sep(tag):
    if tag in ('en','ja','ko','zh','zh-hant'):return ','
    if tag in ('fr','pt'):return '\u202f'
    return '.'
def fmt(tag,n):
    assert type(n)==int and n>=0
    return f'{n:,}'.replace(',',sep(tag))
def label(tag,k):
    if k=='all':return words[tag]['all']
    if k in areas:return places[k][tag]
    return library_text(tag)['countries'][k]
def edition(tag,k):
    if k in LOCAL.get(tag,[]):return tag
    return EDITIONS[tag][-1]
def guide(tag,k):
    assert k in areas
    return HOST+'/'+edition(tag,k)+'/'+k
def calculator(tag):
    code=atlas_lang(tag)
    return HOST+('' if code=='zh' else '/'+code)+'/guides/rent-comparison'
def period(m):return f'2027-{m:02d}-01'
def location(tag,k):
    return label(tag,k)+(' · '+areas[k] if k in areas else '')
def ordering(tag):
    return sorted(areas,key=lambda key:(areas[key],label(tag,key).casefold(),key))
def inputs(tag):
    return dict(sep=sep(tag),ask=words[tag]['ask'],copy=words[tag]['share'],copied=words[tag]['copied'],
        data={key:[[list(row[:10])for n in DURATIONS for row in [grid[key,m,n]]]+[list(change[key,m][1:])]for m in STARTS]for key in keys})
def safe(v):
    return json.dumps(v,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
