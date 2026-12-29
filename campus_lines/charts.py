"""One chart per edition, using only the public overlap table."""
import json,sys
from .build import text,code_name,amount,city_name,layout
from .data import EDITION, choices, build_data, find, DAY

def dataset():
    centres,samples=build_data()
    for lang in EDITION:
        t=text(lang)
        key,unit,limit,a,b=choices(lang)
        site=centres[key]
        city=site['city']
        v=find(samples,city,key,unit,limit,a,b)
        counts=[v[k]for k in ['one','both','extra','other']]
        assert sum(counts)==v['total']
        assert sum(counts[:3])==v['either']
        labels=[p.format(**v)for p in t['pieces']]
        title=code_name(lang,site)
        area=city_name(t,city)
        caption=t['results'][2].format(**v)
        timeframe=DAY+' UTC'
        price=layout(t,unit)+'  ≤  '+amount(t,limit)
        yield dict(lang=lang,school=title,city=area,kind=price,routes=a+'  →  '+b,captured=timeframe,label=caption,
                   totalLabel=t['results'][4],total=v['total'],unionLabel=t['results'][3],either=v['either'],
                   counts=counts,labels=labels,delta=v['extra'],
                   alt=f"{title} · {area} · {price} · {t['explain'].format(**v)} · {caption} +{v['extra']} · {timeframe}")
if __name__=='__main__': print(json.dumps(list(dataset()),ensure_ascii=False,indent=2))
