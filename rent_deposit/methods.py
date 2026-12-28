"""Reference calculation for an already grouped set of public, monthly EUR ads.
Use this with fictional examples or with records you have permission to process.
No listing records are distributed with the research tables.
"""
from decimal import Decimal as D
from math import ceil
from typing import NamedTuple

class Ad(NamedTuple):
    rent: D
    deposit: D|None
    starting: bool=False

def valid(offer):
    return (not offer.starting and offer.rent.is_finite() and offer.rent>=100
            and offer.deposit is not None and offer.deposit.is_finite() and offer.deposit>=10
            and offer.rent/20<=offer.deposit<=6*offer.rent)

def quantile(values,p):
    a=sorted(values)
    x=(len(a)-1)*D(p)
    lower=int(x)
    return a[lower]+(a[ceil(x)]-a[lower])*(x-lower)

def summarize(group):
    """Pass one search-area ID and housing type at a time with one record per ad ID.
    Money inputs are Decimal euros from the same monthly record.
    """
    pairs=list(filter(valid,group))
    if len(pairs)<30 or len(pairs)*5<len(group)*4 or len(set(r.rent for r in pairs))<5:
        return None
    sums=[r.rent+r.deposit for r in pairs]
    raw=[r.rent+r.deposit for r in group if not r.starting and r.deposit is not None
          and r.rent.is_finite() and r.rent>0 and r.deposit.is_finite() and r.deposit>=0]
    med=quantile([r.rent for r in pairs],'.50')
    cap=ceil(med/100)*100
    n=len(pairs)
    over=sum(r.deposit>r.rent for r in pairs)
    first=sum(r.rent<=cap for r in pairs)
    both=sum(r.rent<=cap and r.rent+r.deposit<=2*cap for r in pairs)
    visible=min(first-both,both,n-first)>=10
    from collections import Counter
    return dict(listed=len(group),matched=n,rent_mid=med,
      deposit_mid=quantile([r.deposit for r in pairs],'.50'),
      pair_q1=quantile(sums,'.25'),pair_mid=quantile(sums,'.50'),pair_q3=quantile(sums,'.75'),
      above_one=over if over in (0,n) or min(n-over,over)>=10 else None,
      cap=cap if visible else None,within_rent=first if visible else None,within_both=both if visible else None,
      all_pairs_mid=quantile(raw,'.50'),concentrated=int(max(Counter(sums).values())*2>=n))

if __name__=='__main__':
    fictional=[Ad(D(i),D(d)) for i,d in (
       [(490,350),(510,550),(520,800),(540,1000),(820,200),(830,1200)]*10)]
    got=summarize(fictional)
    assert (got['matched'],got['rent_mid'],got['cap'],got['within_rent'],got['within_both'])==(60,530,600,40,20)
    assert got['above_one']==40
    assert got['pair_mid']==1190 and got['deposit_mid']==675
    assert got['pair_mid']!=got['rent_mid']+got['deposit_mid']
    assert summarize(fictional[:29]) is None
    assert summarize(fictional[:4]*10) is None
    assert summarize(fictional+[Ad(D(600),None)]*16) is None
    assert summarize(fictional+[Ad(D(600),None)]*15)['matched']==60
    assert summarize(fictional[:30])['within_both']==10
    assert summarize(fictional[:6]+fictional[1:6]*7)['within_both'] is None
    assert valid(Ad(D(200),D(10))) and valid(Ad(D(100),D(600)))
    assert not any(map(valid,[Ad(D(500),D(500),True),Ad(D(500),D(1)),Ad(D(500),None),Ad(D(500),D(0))]))
    print('Passed synthetic grouping, interpolation, cutoffs and suppression checks.')
