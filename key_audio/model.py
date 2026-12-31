"""Rebuild the listening episode from the published data, with no remote dependencies."""
from html import escape
from pathlib import Path
import hashlib,json,re
from library.model import SITE,DOCS
HERE=Path(__file__).resolve().parent
SLUG='keys-at-eight/'
URL=SITE+SLUG
TARGET=DOCS/SLUG
DATE='2026-12-31T20:18:11Z'
TITLE='Student accommodation listening practice with answers'
SUMMARY='Listen to a 63-second talk about collecting keys in Milan. Complete ten notes, replay the exact sentences and read the explanations in eight languages.'
LANGS={'en':'English','zh-Hans':'简体中文','it':'Italiano','fr':'Français','de':'Deutsch','es':'Español','pt-PT':'Português','ja':'日本語'}
load=lambda k:json.loads((HERE/f'{k}.json').read_bytes())
LINES=load('lines')
RECORD=load('recording')
QUESTIONS=load('items')
RANGES=[(0,2,'Getting there'),(2,4,'Collecting your keys'),(4,7,'Finding your queue'),(7,10,'Arriving late')]
LABELS=['The route','Key desk','New arrivals','Late check-in']

def clock(ms):
    m,s=divmod(ms//1000,60)
    return f'{m}:{s:02d}'
def tc(ms):
    s,z=divmod(ms,1000)
    m,s=divmod(s,60)
    return f'00:{m:02d}:{s:02d}.{z:03d}'
def english(q):return q['notes']['en']
def slug(key):return key.split('-')[0]
def answers(q):return ' or '.join(q['answers'])
def ranges(q):
    start=LINES[q['first']]['start']
    end=LINES[q['last']]['end']
    return start,end

def verify():
    assert __debug__ and len(QUESTIONS)==10 and len(LINES)==18
    audio=(TARGET/'keys-at-eight.mp3').read_bytes()
    assert len(audio)==RECORD['mp3Bytes']and hashlib.sha256(audio).hexdigest()==RECORD['mp3']
    assert RECORD['samples']==round(48000*RECORD['seconds']) and RECORD['words']==sum(len(x['text'].split())for x in LINES)
    assert round(RECORD['seconds']*1000)==LINES[-1]['end']==63030
    assert all(x['end']<=y['start'] and x['chapter']<=y['chapter']for x,y in zip(LINES,LINES[1:]))
    assert all(v['start']<v['end']and '\n'not in v['text']for v in LINES)
    assert all(i['first']<j['first'] for i,j in zip(QUESTIONS,QUESTIONS[1:]))
    for j,(a,b,title) in enumerate(RANGES,1):
        for item in QUESTIONS[a:b]:
            portion=LINES[item['first']:item['last']+1]
            assert {t['chapter']for t in portion}=={j}
            words=' '.join(p['text']for p in portion).lower()
            assert re.search(r'\b'+item['answers'][-1]+r'\b',words)
            assert all(re.fullmatch('[a-z0-9]+',v) for v in item['answers'])
            assert set(item['notes'])=={slug(k)for k in LANGS} and all(v.strip() for v in item['notes'].values())
            assert len(item['before'])>1
    return True
def track():
    return 'WEBVTT\n\n'+'\n\n'.join(f"{tc(x['start'])} --> {tc(x['end'])}\n{x['text']}"for x in LINES)+'\n'
def plain():
    return '\n'.join([TITLE,'CatCasa · Fictional student residence · AI-generated English voice',URL,'',
        *[f"{clock(x['start'])}  {x['text']}" for x in LINES],'','Answers and explanations','',
        *[f"{n}. {answers(q)}   {english(q)}" for n,q in enumerate(QUESTIONS,1)]])+'\n'
