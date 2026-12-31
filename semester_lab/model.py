"""Static pages, caption timecodes and classroom exercises."""
import json,hashlib,re
from pathlib import Path
from library.model import DOCS,SITE,language
from .arithmetic import tables,verify
here=Path(__file__).resolve().parent
out=DOCS/'semester-lab'
name={'en':'English','zh':'简体中文','it':'Italiano','fr':'Français','de':'Deutsch','es':'Español','pt':'Português','ja':'日本語'}
words={l:json.loads((here/(l+'.json')).read_text())for l in name}
program=json.loads((here/'program.json').read_text())
stamp='2026-12-31T19:39:28Z'
base=SITE+'semester-lab/'
keys=[v['slug'] for v in tables]
times=[x['start']/1000 for x in program['chapters']]
def loc(l):return '' if l=='en' else l+'/'
def origin(l):return base+loc(l)
def sound(l):return (out/loc(l)/'index.html')
def clock(start):return '%02d:%02d'%(start//60,start%60)+('.5'if start%1 else '')
def videos(l):
    valid=lambda f:hashlib.sha256((out/f).read_bytes()).hexdigest()
    assert valid('cover.png')==program['cover']and valid(l+'.vtt')==program['tracks'][l]
    result={k:[]for k in keys}
    def ms(value):
        h,m,s=map(float,value.split(':'))
        return round((h*3600+m*60+s)*1000)
    for line in (out/(l+'.vtt')).read_text().strip().split('\n\n')[1:]:
        t,*rows=line.splitlines()
        a,b=map(ms,t.split(' --> '))
        ch,=[c for c in program['chapters'] if c['start']<=a<b<=c['end']]
        result[ch['slug']].append((''if l in ('zh','ja')else ' ').join(rows))
    assert all(result.values()) and sum(map(len,result.values()))==66
    return {k:(''if l in ('zh','ja')else ' ').join(x)for k,x in result.items()}
def amount(l,n,unit):
    assert isinstance(n,int)
    if unit in ('eur','jpy'):
        sep=','if l in ('en','zh','ja')else '.'if l in ('de','it')else '\u202f'
        v=f'{n:,}'.replace(',',sep)
        mark='€'if unit=='eur'else'¥'
        if l=='ja':return v+('ユーロ'if unit=='eur'else'円')
        if l=='zh':return v+(' 欧元'if unit=='eur'else' 日元')
        if l=='en':return mark+v
        return v+'\u00a0'+mark
    return str(n)+('' if l in ('ja','zh')else '\u00a0')+words[l]['unit'][['ads','months','nights'].index(unit)]
def check():
    verify()
    assert hashlib.sha256((out/'semester-rent.pdf').read_bytes()).hexdigest()=='0d0ad93d0acf38c2bb6d60d3ffba1cde1781a70ceb8416d075dd2b5522809c37'
    assert (out/program['program']).stat().st_size==program['bytes']
    assert hashlib.sha256((out/program['program']).read_bytes()).hexdigest()==program['sha256']
    assert all(f['slug']==r['slug'] and f['native']==r['lang'] for f,r in zip(program['chapters'],tables))
    assert set(name)==set(program['tracks'])
    for l,w in words.items():
        assert w.keys()==words['en'].keys() and len(w['labels'])==len(w['rows'])==8
        assert all(len(r)==5 and all(t.strip()==t and t for t in r)for r in w['rows'])
        assert len(set(r[0]for r in w['rows']))==8
        assert len(w['title'])<=65 and 45<=len(w['intro'])<=180
        assert not re.search(r'undefined|\\u0000',json.dumps(w))
        videos(l)
if __name__=='__main__':check()
