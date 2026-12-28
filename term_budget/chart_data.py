"""Feed the public scenario totals to Core Graphics. See README for the one-line build."""
from fractions import Fraction
from .build import EXAMPLES, COPY, rows, spot, translated, js

def charts():
    data = rows()
    for c in EXAMPLES:
        lang,fx = c['lang'],c['fx']
        ui = COPY[lang]
        item = {x:c[x] for x in ('slug','nameA','nameB','fx')}
        item.update({x:ui[x] for x in ('total','example','snapshots','rates','diff')})
        item['unit']=ui[c['unit']]
        totals={}
        for s in 'ab':
            row = data[c['unit'],c[s]]
            total=totals[s]=spot(row,c['m'+s],fx)
            local=translated(Fraction(row['mid'],100),row['currency'],lang)
            item['local'+s.upper()] = local+' × '+str(c['m'+s])
            item['price'+s.upper()] = translated(total,fx,lang)
        item['gap']=translated(abs(totals['a']-totals['b']),fx,lang)
        for s in 'ab':
            item['width'+s.upper()] = float(totals[s]/max(totals.values()))
        yield item
if __name__=='__main__':
    print(js(list(charts())))
