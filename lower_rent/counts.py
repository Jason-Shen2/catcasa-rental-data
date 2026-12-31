"""Downloadable tables, citation metadata and checks. Python 3.10+, no network."""
import csv,json,hashlib
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
STAMP='2026-12-31T21:36:49.434Z'
day=STAMP[:10]
key='catcasa-lower-rent-20261231'
uid='https://jason-shen2.github.io/catcasa-rental-data/lower-rent/'
order='AT BE DE ES FR IT PT'.split()
hashes={
  "by-country": [
    7,
    "288738811325f1754a028ebc2bbe6ec8102bd6d4ee0ee3f7f451387cf4448c2e"
  ],
  "by-area": [
    85,
    "602fd175c709f47654aad994d1add0e966ba11ea3ef2aaa267726c45dce1c2a4"
  ],
  "by-saving": [
    4,
    "717700a95380020b90504fa1f24ba03e26dc32885d02ad29dc133ee108e761d8"
  ]
}
def get(k):
    name=D/(k+'.csv')
    n,sha=hashes[k]
    assert hashlib.sha256(name.read_bytes()).hexdigest()==sha
    with name.open(encoding='utf-8',newline='') as f:
        result=[]
        for r in csv.DictReader(f):
            assert r.pop('observed_utc')==STAMP
            if 'country' in r:assert r['country'] in order
            row={col:(value if col in ('country','type','area_id','area_label') else int(value) if value!='' else None) for col,value in r.items()}
            assert all(i>=0 for i in row.values() if isinstance(i,int))
            assert row['paired']==row['higher']+row['lower']+row['equal']
            assert row['higher']>=row['extra100']>=row['extra500']
            if 'starts' in row:
                assert row['starts']<=row['paired']<=row['starts']*3
                assert row['expanded']>=row['paired']>=row['differentTargets']
                assert row['higher']<=row['expandedHigher']<=row['expanded']
                assert row['multiple']<=row['complete']<=row['starts']
                assert row['expandedAll']<=row['some']<=row['expandedSome']<=row['starts']
                assert row['multipleAll']<=row['completeAll']<=row['completeSome']<=row['some']<=row['higher']
                assert row['multipleAll']<=row['multipleSome']<=row['completeSome']<=row['complete']
                assert row['multipleSome']<=row['multiple']
            if k=='by-country':
                assert row['starts']<=row['pages']<=row['listed'] and row['paired']<=row['links']
            if k=='by-area':
                assert min(row['starts'],row['differentTargets'])>=30
            result.append(row)
        assert len(result)==n
        return result

countries=get('by-country')
areas=get('by-area')
bands=get('by-saving')
def add(rows):
    out=Counter()
    for row in rows:
        out.update({k:v for k,v in row.items() if type(v)==int})
    return dict(out)
totals=add(countries)
published=add(areas)
def percent(num,den):
    assert 0<=num<=den and den>0
    return str((Decimal(num)*100/den).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP))
def check():
    assert __debug__
    assert [row['country']for row in countries]==order
    assert [(r['above_cents'],r['up_to_cents'])for r in bands]==[(0,2500),(2500,5000),(5000,10000),(10000,None)]
    assert len({(r['area_id'],r['type']) for r in areas})==85 and len({r['area_id']for r in areas})==67
    assert published['starts']==25337 and totals['starts']-published['starts']==492
    for row in countries:
        subset=add(r for r in areas if r['country']==row['country'])
        assert subset and all(v<=row[k] for k,v in subset.items())
    for k,n in add(bands).items():
        if k not in ('above_cents','up_to_cents'):assert n==totals[k]
    assert totals['listed']==35092 and totals['pages']==30871 and totals['links']==83710
    assert totals['paired']==71524 and totals['starts']==25829 and totals['differentTargets']==17873
    assert totals['lower']==50188 and totals['equal']==176 and totals['higher']==21160
    assert totals['multiple']==23403 and totals['multipleAll']==2518
    assert percent(totals['higher'],totals['paired'])=='29.6'
    assert percent(totals['some'],totals['starts'])=='49.7'
    assert percent(totals['multipleAll'],totals['multiple'])=='10.8'
    assert percent(totals['expandedHigher'],totals['expanded'])=='22.7'
    return totals

if __name__=='__main__':
    print(json.dumps(check(),indent=2))
