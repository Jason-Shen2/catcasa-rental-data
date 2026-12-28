"""Build the eight fixed chart inputs. Use only standard examples, no personal values."""
import json
from .data import PROFILES, COPY, localized, outputs, validate, show

rows=validate()
legend=['Example','Simulation','Voorbeeld','Beispiel','Esempio','Ejemplo','Simulação','示例']
result=[]
for k,p in enumerate(PROFILES):
    lang=p['lang']
    u=COPY[lang]
    r=localized(rows,p)[p['unit'],p['area']]
    v=outputs(p,r)
    fmt=lambda x:show(x,lang)
    result.append({
        'slug':p['id'],'title':p['name']+'   →   '+r['display'],
        'caseName':legend[k]+'   /   '+u['preset'],'unit':u['rooms'],
        'cost':fmt(v['cost']),'total':u['badge'],'rate':fmt(v['rate'])+'  ×  '+str(p['days'])+' '+u['days']+'  /  30',
        'formula':fmt(r['mid'])+'  ×  5','aid':u['eligible'],'grant':fmt(v['grant']),
        'n':str(r['n'])+' '+u['sample'],'label':u['short'],'gap':fmt(v['gap']),
        'covered':float(v['grant']/v['cost']),'hint':u['caseLabel'],
    })
print(json.dumps(result,ensure_ascii=False))
