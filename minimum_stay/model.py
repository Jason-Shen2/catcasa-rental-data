"""One frozen table with nested thresholds. A count screen cannot establish availability."""
from pathlib import Path
from urllib.parse import urlencode
from functools import lru_cache
import csv, json, hashlib, re
from library.model import (SITE,HOST,EDITIONS,language,path,area_label,format_num,amount,DOCS)
from library.build import text as library_text

HERE=Path(__file__).resolve().parent
OUT=DOCS/'minimum-stay'
BASE=SITE+'minimum-stay/'
FILE='minimum-stay-2026-12-30.csv'
URL=BASE+FILE
SAMPLE='2026-12-30T06:08:49.843Z'
STAMP='2026-12-30T06:15:00Z'
LIMITS=[400,500,600,700,800,900,1000,1200,1400,1600,1800,2000,2500,'all']
TYPES=('room','studio','apartment')
MARKETS=('AT','BE','DE','ES','FR','IT','PT')
START={"en":["bologna","padua","room",800,5],"zh":["milan","rome","room",800,5],"zh-hant":["madrid","barcelona","room",700,3],"it":["padua","bologna","room",600,5],"fr":["lille","lyon","room",600,5],"es":["valencia","madrid","room",500,3],"de":["berlin","frankfurt-am-main","studio",1400,5],"pt":["porto","lisbon","room",500,3],"nl":["bruxelles","paris","studio",1600,5],"ja":["rome","milan","room",700,5],"ko":["valencia","barcelona","room",600,3],"id":["madrid","lisbon","room",600,5]}
CSV=(HERE/'brackets.csv').read_bytes()
HASH=hashlib.sha256(CSV).hexdigest()
TAG={c:l for c,l in zip(MARKETS,['de','fr','de','es','fr','it','pt'])}
ASK={
 'it':'Per il mio periodo, qual è la durata minima e massima del contratto? Quali sono le date esatte di consegna e riconsegna delle chiavi? Potete indicare il totale delle spese obbligatorie, il deposito rimborsabile a parte e il costo se lascio l’alloggio dopo gli esami?',
 'es':'¿Cuál es la duración mínima y máxima del contrato para mis fechas? ¿Qué días puedo recoger y entregar las llaves? ¿Podrían desglosar los gastos obligatorios, la fianza reembolsable y lo que pagaría si me voy al acabar los exámenes?',
 'fr':'Pour mes dates, quelles sont les durées minimale et maximale du contrat ? Quels jours puis-je prendre et rendre les clés ? Pouvez-vous préciser les frais obligatoires, le dépôt remboursable à part et le montant à régler si je pars après les examens ?',
 'de':'Welche Mindest- und Höchstmietdauer gilt für meinen Zeitraum? An welchen Tagen sind die Schlüsselübergabe und die Rückgabe möglich? Wie hoch sind alle Pflichtkosten, die rückzahlbare Kaution und der Betrag, den ich bei einem Auszug nach den Prüfungen zahlen müsste?',
 'pt':'Para as minhas datas, qual é a duração mínima e máxima do contrato? Em que dias posso receber e entregar as chaves? Podem discriminar os encargos obrigatórios, a caução reembolsável e o valor a pagar se sair no fim dos exames?'
}
def canonical(tag):return BASE+path(tag)
def message(tag):return json.loads((HERE/'locales'/(tag+'.json')).read_bytes())
def make_key(city,kind):return city+'.'+kind
def start(tag):
    a,b,typ,cap,m=START[tag]
    return [make_key(a,typ),make_key(b,typ),m,cap]
def direct(tag,city,typ,cap):
    dest={'milan':'/explore','paris':'/paris'}.get(city,'/cities/'+city)
    params=dict(term='long')
    if cap!='all':params['max']=cap
    params['types']='one-bedroom,multi-bedroom'if typ=='apartment'else typ
    params['lang']=EDITIONS[tag][-1]
    return HOST+dest+'?'+urlencode(params)
def url_lang(tag):return EDITIONS[tag][-1]
# The linked calculation is available in the core languages and selected local editions.
# The map has a different set of languages and cannot apply a minimum lease.
LOCAL={
    'de':{'munich','berlin','vienna','frankfurt-am-main','dusseldorf','hamburg','paris'},
    'es':{'madrid','barcelona','valencia','bilbao','seville'},
    'pt':{'lisbon','porto'}
}
def target_lang(tag,city):
    return tag if city in LOCAL.get(tag,()) else url_lang(tag)
def examples(tag,city,typ,cap,months):
    if typ not in ('room','studio','apartment') or cap not in LIMITS or type(months)is not int or not 1<=months<=12:
        raise ValueError('Invalid comparison')
    if make_key(city,typ)not in load():raise ValueError('Unknown area or housing category')
    params={'term':'long'}
    if cap!='all':params['max']=cap
    params['types']='one-bedroom,multi-bedroom'if typ=='apartment'else typ
    params['rentMonths']=months
    return f'{HOST}/{target_lang(tag,city)}/{city}?{urlencode(params)}#rent-budget'

def cap_label(tag,cap):
    return amount(tag,cap,'EUR')if cap!='all'else message(tag)['all']
@lru_cache(None)
def load():
    if not __debug__:raise RuntimeError('Use normal Python mode')
    assert HASH=='1237942dc94b979c7de67ba12e0cbe6dfac150a07ee0f8632ef8f86111816402'
    rows=csv.DictReader(CSV.decode('utf8').splitlines())
    expected=['observed_utc','country_code','area_id','area_label','listing_type','monthly_cap_eur','ads']+['minimum_le_'+str(k)+'m' for k in range(1,13)]+['minimum_missing']
    assert rows.fieldnames==expected
    groups={}
    for r in rows:
        assert r['observed_utc']==SAMPLE
        cc,city,name,typ=[r[k]for k in expected[1:5]]
        assert re.fullmatch('[a-z0-9-]+',city)and name[0].isalpha() and cc in MARKETS and typ in TYPES
        key=make_key(city,typ)
        info=dict(area_id=city,area_label=name,country_code=cc,listing_type=typ)
        g=groups.setdefault(key,dict(info=info,counts=[]))
        assert info==g['info']and r['monthly_cap_eur']==str(LIMITS[len(g['counts'])])
        counts=[int(r[field]) for field in expected[6:]]
        def ok(ns):
            return min(ns)>=0 and ns[-1]==0 and ns[0]>=ns[12]and ns[1:13]==sorted(ns[1:13])
        assert ok(counts)
        if g['counts']:
            assert ok([j-i for i,j in zip(g['counts'][-1],counts)])
        g['counts'].append(counts)
    assert len(groups)==119 and len({x['info']['area_id'] for x in groups.values()})==90
    assert {v['info']['country_code']for v in groups.values()}==set(MARKETS)
    assert all(len(v['counts'])==len(LIMITS) and v['counts'][-1][0]>=30 for v in groups.values())
    assert sum(v['counts'][-1][0] for v in groups.values())==29988
    return groups
def areas(tag):
    base=library_text(tag)
    citynames={}
    for g in load().values():
        info=g['info']
        k=info['area_id']
        display=area_label(tag,info)
        original=info['area_label']
        if display!=original and (tag in ('zh','zh-hant','ko','ja')or k in ('barcelona','barcellona','alicante','alacant','alicante-alacant')):
            display+=' · '+original
        citynames[k]=display
    for k,name in list(citynames.items()):
        if list(citynames.values()).count(name)>1:
            citynames[k]=name+' ('+k+')'
    units={k:base['types'][k]for k in TYPES}
    units['apartment']=message(tag)['apartment']
    result={}
    for key,g in load().items():
        d=g['info']
        city,cc,kind=d['area_id'],d['country_code'],d['listing_type']
        result[key]=dict(city=city,n=citynames[city],c=cc,unit=units[kind],typ=kind,v=g['counts'])
    assert len({(x['n'],x['unit'])for x in result.values()})==len(result)
    def family(k):
        for names in [('barcellona','barcelona'),('alicante','alicante-alacant','alacant')]:
            if k in names:return names[0]
        return k
    for item in result.values():
        others=[k for k,r in result.items() if r['typ']==item['typ'] and family(r['city'])!=family(item['city'])]
        item['peer']=min(others,key=lambda k:(result[k]['c']!=item['c'],-result[k]['v'][-1][0],k))
    return result
def figures(series,cap,m):
    i=LIMITS.index(cap)
    c=series[i]
    extra_lim=series[i+1][m]-c[m] if i+1<len(series)else None
    return dict(sample=series[-1][0],within=c[0],passed=c[m],longer=c[0]-c[m]-c[-1],missing=c[-1],full=c[1:13],
                extra_month=c[m+1]-c[m]if m<12 else None,next_limit=extra_lim)
