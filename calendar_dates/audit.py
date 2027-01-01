"""Reproduce the published tables from the two dated, aggregate CSVs without network access."""
import csv, datetime, hashlib, io, json, re
from pathlib import Path
if not __debug__:
    raise RuntimeError('Run with assertions enabled')
HERE=Path(__file__).resolve().parent
OBSERVED='2027-01-01T05:48:50.958Z'
DIGESTS={'calendar-links.csv':'b7d0a8fd4668dff75968b329a0763a8b82041e9dfe57176f2d7fea5f7ecfabfe',
         'five-or-six.csv':'23c1a65bb33633f0c5d37998e5a0fae00dd433c722dfb4626c241b78730aa554'}
COUNTRIES='AT BE DE ES FR IT PT'.split()
STARTS=(2,3,4)
DURATIONS=(3,5,6)
MAIN='listings min_too_long start_too_late other_block screened_in no_cheaper_link with_cheaper_link first_pass only_later_pass none_pass all_pass mixed lower_links link_too_late link_other_block link_pass'.split()
PAIRS='listings both only_five only_six neither'.split()
def fields(filename):
    return 'observed_utc scope country area arrival'.split()+(['departure','months']+MAIN if filename=='calendar-links.csv' else PAIRS)
def kind(r):
    assert r['observed_utc']==OBSERVED
    t,c,a=r['scope'],r['country'],r['area']
    if t=='all':
        assert c==a==''
        return 'all'
    assert c in COUNTRIES
    if t=='country':
        assert a==''
        return c
    assert t=='area' and a!='all' and re.fullmatch(r'[a-z]+(-[a-z]+)*',a)
    return a

def read(folder=HERE):
    areas={}
    grid,change={},{}
    for fn,digest in DIGESTS.items():
        raw=(folder/fn).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest,fn
        reader=csv.DictReader(io.StringIO(raw.decode('utf-8')))
        assert reader.fieldnames==fields(fn)
        for r in reader:
            assert None not in r and None not in r.values()
            k=kind(r)
            if r['scope']=='area':
                assert areas.setdefault(k,r['country'])==r['country']
            t=datetime.date.fromisoformat(r['arrival'])
            m=t.month
            assert t.year==2027 and t.day==1 and m in STARTS
            is_main='months' in r
            nums=MAIN if is_main else PAIRS
            assert all(re.fullmatch(r'0|[1-9][0-9]*',r[q])for q in nums)
            values=tuple(int(r[q])for q in nums)
            if not is_main:
                assert (k,m)not in change and sum(values[1:])==values[0]
                change[k,m]=values
                continue
            n=int(r['months'])
            assert n in DURATIONS and r['departure']==datetime.date(2027,m+n,1).isoformat()
            assert (k,m,n)not in grid
            grid[k,m,n]=values
            total,too_short,late,block,ok,alone,choices,first,later,none,every,some,links,late2,block2,passed=values
            assert total==too_short+late+block+ok and ok==alone+choices
            assert choices==first+later+none==every+some+none
            assert choices<=links<=4*choices and links==late2+block2+passed
            assert every<=first and later<=some and first+later<=passed and none+later<=late2+block2
    keys=['all',*COUNTRIES,*sorted(areas)]
    assert len(keys)==len(set(keys))==78 and len(grid)==702 and len(change)==234
    for k in keys:
        size=grid[k,3,5][0]
        if k in areas:
            assert 50<=size<=grid[areas[k],3,5][0]
        for m in STARTS:
            paired=change[k,m]
            assert paired[0]==size
            assert grid[k,m,5][4]==paired[1]+paired[2]
            assert grid[k,m,6][4]==paired[1]+paired[3]
            assert paired[3]<=grid[k,m,5][1]-grid[k,m,6][1]
            for n in DURATIONS:
                v=grid[k,m,n]
                assert v[0]==size
                if k=='all':
                    assert tuple(sum(x)for x in zip(*(grid[c,m,n]for c in COUNTRIES)))==v
                if k in COUNTRIES:
                    partial=zip(*(grid[a,m,n]for a in areas if areas[a]==k))
                    assert all(sum(x)<=y for x,y in zip(partial,v))
            if k=='all':
                assert tuple(sum(x)for x in zip(*(change[c,m]for c in COUNTRIES)))==paired
    assert grid['all',3,5][:10]==(35077,4433,11349,3743,15552,1769,13783,8058,3508,2217)
    assert change['all',3]==(35077,15477,75,902,18623)
    return keys,areas,grid,change
if __name__=='__main__':
    keys,areas,grid,change=read()
    print(json.dumps(dict(observed=OBSERVED,countries=len(COUNTRIES),areas=len(areas),cases=len(grid),pairs=len(change),
                          spring=dict(zip(MAIN,grid['all',3,5])),durations=dict(zip(PAIRS,change['all',3]))),indent=2))
