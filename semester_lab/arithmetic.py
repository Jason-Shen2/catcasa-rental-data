"""Independent recalculation with whole euros or yen."""
from pathlib import Path
import json
tables=json.loads(Path(__file__).with_name('cases.json').read_text())
defaults=[19,40,8000,3,210,2,312,1400]
def solve(i,x):
    if i==0:return len(set(range(46-x,46-x+31))-set(range(46)))
    if i==1:return sum((685,690,x))
    if i==2:
        return next(n for n in range(1,25)if 47500*n+17000+x<50000*n+10000)
    if i==3:
        assert (6*600-5*690)%x==0
        return next(v for v in range(0,200)if v*x+5*690==6*600)
    if i==4:return 805*3-(600*3+55*3+x)
    if i==5:return sum([65]*x)+12
    if i==6:
        from datetime import date
        n=(date(2027,7,3)-date(2027,6,19)).days
        assert n==14
        return n*52-(n//7)*x
    if i==7:
        import statistics
        return statistics.median([800+x,950+900,1100+1000])
    raise ValueError(i)
def verify():
    assert __debug__ and len(tables)==8
    for i,r in enumerate(tables):
        assert len(r['choices'])==len(set(r['choices']))==3
        assert solve(i,defaults[i])==r['choices'][r['ok']]
        assert [solve(i,x)for x in r['alt']]==r['altanswers']
        assert len(r['alt'])==3 and defaults[i] not in r['alt']
if __name__=='__main__':verify()
