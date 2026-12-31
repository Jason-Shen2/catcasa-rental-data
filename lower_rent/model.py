"""Language, scope and display conventions for the December observation."""
from html import escape as h
from pathlib import Path
import json,re
from library.model import DOCS, SITE, language, EDITIONS,canonical
from .counts import get,check,percent,areas,countries,bands,order,uid,key,STAMP,day
root=Path(__file__).resolve().parent
stamp='2026-12-31T21:44:45Z'
totals=check()
words=json.loads((root/'words.json').read_bytes())
name={k:v['name'] for k,v in words.items()}
assert len(words)==9
topic={'en':'milan/room','it':'bologna/apartment','de':'berlin/room','nl':'liege/room','es':'madrid/studio',
       'fr':'lyon/room','zh':'paris/room','pt':'lisbon/room','ja':'vienna/apartment'}
out=DOCS/'lower-rent'
assert uid==SITE+'lower-rent/'
repo='https://github.com/jason-shen2/catcasa-rental-data/tree/main/lower_rent/'
def loc(l):return ''if l=='en'else l+'/'
def origin(l):return uid+loc(l)
def sound(l):return out/loc(l)/'index.html'
def code(l):return EDITIONS[l][-1]
def price(l,a):return 'https://catcasa.io/'+code(l)+'/'+a+'/by-price/1'
def comparison(l):return 'https://catcasa.io'+(''if code(l)=='zh'else'/'+code(l))+'/guides/rent-comparison'
def count(l,i):
    mark=',' if l in ('en','ja','zh') else '.' if l in ('it','de','es','nl') else ' '
    return f'{i:,}'.replace(',',mark)
def ratio(l,n,d):
    return percent(n,d).replace('.',('.' if l in ('en','ja','zh')else ','))+(' %'if l in ('fr','de','es')else '%')
def focus(r):return r['area_id']+'/'+r['type']
def anchor(r):return r['area_id']+'-'+r['type']
def feature(l):
    return next(a for a in areas if focus(a)==topic[l])
def text(l):
    point=feature(l)
    data={k:count(l,v)for k,v in totals.items()}
    data.update(wide=ratio(l,totals['expandedHigher'],totals['expanded']),locations='67',areas='85',
       localPairs=count(l,point['paired']),localHigher=count(l,point['higher']),time=STAMP[11:19])
    return {k:(s.format(**data)if type(s)==str and k not in ('bank','lower','parity')else s)for k,s in words[l].items()}
def values():
    for l in words:
        t=text(l)
        assert feature(l)['starts']>=30
        for field,v in t.items():
            if type(v)==list:assert len(v)==len(words['en'][field])
            elif field not in ('bank','lower','parity'):assert '{'not in v and '}'not in v
        assert len(t['intro'])<=340
        assert len(t['title'])<=105
        assert set(t)==set(words['en'])
    return True
