"""Create the social chart numbers from the two simultaneous limits, never from a sum of medians."""
from .build import COPY, observation, localized, PROFILES, show
import json
BOTH={"en":"AND","zh-Hans":"且","ja":"かつ","it":"E","es":"Y","pt-PT":"E","fr":"ET","de":"UND","nl":"ÉN"}
data=[]
source,_=observation()
for p in PROFILES:
    lang=p['lang']
    t=COPY[lang]
    r=localized(p,source)[p['id']+'/room']
    show_eur=lambda amt:show(amt,'en' if lang=='ja' else lang)
    data.append(dict(slug=p['id'],label=t['series'],place=r['display']+' · '+t['room'],
        first=t['rent']+' ≤ '+show_eur(r['cap']),
        second=BOTH[lang]+'  '+t['headline']+' ≤ '+show_eur(2*r['cap']),
        a=r['within_rent'],b=r['within_both'],n=r['matched'],
        note=t['sample'].format(n=r['matched'],all=r['listed'])))
print(json.dumps(data,ensure_ascii=False))
