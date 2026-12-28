"""Deterministic view of two public, aggregate-only tables. All interactive amounts are integer euro cents."""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv, json, re
from io import StringIO
from urllib.parse import urlencode

from rent_fit.build import NAMES, TYPES, SITE
from term_budget.build import compact
from erasmus.data import COPY as STUDY, show

HERE = Path(__file__).resolve().parent
OUT = HERE.parent/'docs'/'rent-deposit'
ROOT = 'https://jason-shen2.github.io/catcasa-rental-data/'
BASE = ROOT+'rent-deposit/'
CODE = 'https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/rent_deposit'
OBS = '2026-12-28T15:41:35.520Z'
DATE = OBS[:10]
PROFILES = json.loads((HERE/'profiles.json').read_bytes())
REFERENCES = json.loads((HERE/'references.json').read_bytes())
HASHES = {
    'pairs.csv':'b9f0e1ccbc7fbbb999d84bed8260476a4ac38d79a6ae28d50588a59aed88a65e',
    'coverage.csv':'d74951fb0e7874ab0778f4a5362c5529e897763c7c7456546fd6c6865b46cd17'
}
CASH = {'rent_mid','deposit_mid','pair_q1','pair_mid','pair_q3','all_pairs_mid','cap'}
INTS = {'listed','matched','above_one','within_rent','within_both','concentrated'}
KEYS = ['rent','deposit','due','fees','cash']
TERRITORIES = ('AT','BE','DE','ES','FR','IT','PT')
def table(path):
    data=(HERE/path).read_bytes()
    assert sha256(data).hexdigest()==HASHES[path]
    yield from csv.DictReader(StringIO(data.decode('utf-8')))


def money(x):
    z=Decimal(x)*100
    assert 0<=z==int(z)<10**10
    return int(z)


def canonical(p):
    return BASE+(p['slug']+'/' if p['slug'] else '')


def observation():
    rows={}
    for i in table('pairs.csv'):
        assert i['observed_utc']==OBS and i['country'] in TERRITORIES
        assert re.fullmatch('[a-z0-9-]+',i['area_id']) and i['type'] in TYPES
        rec=dict(id=i['area_id'],label=i['area_label'],country=i['country'],type=i['type'])
        # Explicit key order for byte-stable HTML/JSON.
        for k,v in i.items():
            if k in CASH|INTS:rec[k]=(money(v) if k in CASH else int(v)) if v else None
        n=rec['matched']
        assert n>=30 and rec['listed']>=n and 5*n>=4*rec['listed']
        assert rec['pair_q1']<=rec['pair_mid']<=rec['pair_q3'] and rec['pair_mid']>=max(rec['rent_mid'],rec['deposit_mid'])
        over=rec['above_one']
        assert over is None or over in (0,n) or 10<=over<=n-10
        r,b=rec['within_rent'],rec['within_both']
        if rec['cap'] is None:assert r is b is None
        else:
            assert rec['cap']==((rec['rent_mid']+9999)//10000)*10000
            assert min(n-r,r-b,b)>=10
            assert over is None or r-b<=over
        key=rec['id']+'/'+rec['type']
        assert key not in rows
        rows[key]=rec
    assert len(rows)==101 and len(set(r['id'] for r in rows.values()))==78
    assert sum(r['matched'] for r in rows.values())==27376
    assert sum(r['listed'] for r in rows.values())==27955
    coverage=list(table('coverage.csv'))
    assert tuple(r['country'] for r in coverage)==TERRITORIES
    for c in coverage:
        relevant=[r for r in rows.values() if c['country']==r['country']]
        assert c['observed_utc']==OBS
        assert len(relevant)==int(c['published_groups'])
        for k in ('matched','listed'):assert sum(r[k]for r in relevant)==int(c[k+'_in_groups'])
    assert sum(int(r['all_long']) for r in coverage)==35091
    assert sum(int(r['clean_pairs']) for r in coverage)==33164
    for p in PROFILES:
        assert rows[p['id']+'/room']['cap']==p['sample'][-1]*50
        assert any(r['id']==p['contrast'] for r in rows.values()) and p['contrast']!=p['id']
    return rows,coverage


def localized(p,rows):
    lang=p['lang']
    names={k:a[int(lang=='zh-Hans')] for k,a in NAMES.items()} if lang in ('en','zh-Hans') else {}
    names.update(STUDY.get(lang,{}).get('names',{}))
    if lang=='ja':
        names.update({'paris':'パリ','madrid':'マドリード','berlin':'ベルリン','bruxelles':'ブリュッセル',
            'milan':'ミラノ','rome':'ローマ','lisbon':'リスボン','barcelona':'バルセロナ',
            'munich':'ミュンヘン','lille':'リール','vienna':'ウィーン','lyon':'リヨン','porto':'ポルト'})
    collisions={}
    for r in rows.values():
        label=names.get(r['id'],r['label'])
        collisions.setdefault((r['country'],label.casefold()),set()).add(r['id'])
    grouped={}
    for k,r in rows.items():
        x=compact(r,lang,p['site'],names)
        x['choice']+=' · '+x['id']
        if len(collisions[x['country'],x['display'].casefold()])>1 and x['label']!=x['display']:
            x['display']=x['display']+' ('+x['label']+')'
        # Use the actual catalogue spelling for joint names rather than joining keys.
        grouped[k]=x
    return grouped


def calc(values):
    if len(values)!=5 or any(type(v)!=int or not 0<=v<=99999999 for v in values):
        raise ValueError('Use five non-negative euro amounts to the cent')
    rent,deposit,due,extras,reserve=values
    if rent<=0 or due>deposit:raise ValueError('Check rent and the part of the deposit due')
    cash=rent+due+extras
    return (rent+deposit, cash, reserve-cash, deposit-due)


def link(r):
    return '#'+urlencode(dict(area=r['id'],unit=r['type']))
