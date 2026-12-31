"""Summarise the downloadable table without listing information. Standard Python only."""
import csv,json
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path

def compare(source):
    by_site = defaultdict(dict)
    for row in csv.DictReader(source):
        ref = row['reference']
        band = row['band']
        assert band not in by_site[ref]
        by_site[ref][band] = row
    def delta(r,col):
        return Decimal(r['outer'][col]) - Decimal(r['inner'][col])
    def sign(x):
        return 'lower' if x<0 else 'higher' if x>0 else 'equal'
    gaps = {}
    whole = []
    for ref,r in by_site.items():
        if set(r)=={'wide'}:
            whole.append(ref)
            continue
        assert set(r)=={'inner','outer'}
        by_ad = delta(r,'median_eur')
        by_pin = delta(r,'median_of_pin_medians_eur')
        gaps[ref] = {'ad_eur':str(by_ad),'pin_eur':str(by_pin),
            'by_ad':sign(by_ad),'by_pin':sign(by_pin)}
    return {
        'unit':'EUR / month, over 2 to 4 km minus up to 2 km',
        'pairs':len(gaps),'unsplit':whole,
        'by_ad':dict(Counter(x['by_ad'] for x in gaps.values())),
        'by_pin':dict(Counter(x['by_pin'] for x in gaps.values())),
        'shift':[r for r,x in gaps.items() if x['by_ad']!=x['by_pin']],
        'differences':gaps
    }

if __name__=='__main__':
    path = Path(__file__).resolve().parents[1]/'docs/campus-rooms/campus-rooms.csv'
    with path.open(encoding='utf-8',newline='') as f:
        print(json.dumps(compare(f),indent=2,ensure_ascii=False))
