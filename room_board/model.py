"""Term totals in integer minor units. A is a room package and B is a private lease."""
from pathlib import Path
from html import escape as h
from decimal import Decimal
import csv, io, json
from library.model import DOCS,SITE,language,EDITIONS
root=Path(__file__).resolve().parent
out=DOCS/'room-board'
stamp='2027-01-01T00:27:00Z'
words=json.loads((root/'words.json').read_text(encoding='utf8'))
name={'en':'English','zh':'中文','it':'Italiano','es':'Español','pt':'Português','fr':'Français','de':'Deutsch','nl':'Nederlands','ja':'日本語'}
assert list(name)==list(words)
fields='weeks months package afood aextra monthly bfood bextra kept'.split()
money=fields[2:]
codes=('EUR','USD','GBP','CAD','CHF','JPY')
def loc(k):return ''if k=='en'else k+'/'
def origin(k):return SITE+'room-board/'+loc(k)
def sound(k):return out/loc(k)/'index.html'
def text(k):return words[k]
def digits(code):return 0 if code=='JPY'else 2
def sample(code,*amounts):
    assert code in codes
    d={'currency':code}
    for k,v in zip(fields,amounts,strict=True):
        raw=Decimal(str(v))*(10**digits(code) if k in money else 1)
        assert raw==int(raw) and raw>=0
        d[k]=int(raw)
    assert 1<=d['weeks']<=104 and 1<=d['months']<=24
    return d
cases={
    'generic':sample('EUR',18,5,4100,20,120,650,65,100,0),
    'valencia':sample('EUR',36,9,Decimal('847.43')*8+Decimal('28.61')*10,5,0,600,50,100,0),
    'oviedo':sample('EUR',16,4,(500+Decimal('427.20'))*4,10,0,595,80,200,0),
    'tokyo':sample('JPY',18,5,420000,2800,18000,69000,8000,40000,0)
}
def compute(item):
    w,m=item['weeks'],item['months']
    assert 0<=item['kept']<=item['package'] and w>=1 and m>=1
    a=[item['package'],w*item['afood'],item['aextra']]
    b=[item['kept']+m*item['monthly'],w*item['bfood'],item['bextra']]
    free=sum(a)-sum(b)+m*item['monthly']
    return dict(a=a,b=b,hall=sum(a),rent=sum(b),difference=sum(a)-sum(b),
                ceiling=free//m if free>=0 else None, numerator=free)
def num(x,d):
    if x is None:return ''
    return str(x)if d==0 else f'{x//100}.{x%100:02}'
def label(x,c,k):
    s=num(abs(x),digits(c))
    if k not in ('en','ja','zh'):s=s.replace('.',',')
    return f'{c} {s}'
def csvtext():
    outbuf=io.StringIO()
    w=csv.writer(outbuf,lineterminator='\n')
    w.writerow(['example','currency','food_weeks','rent_payments','package_total','residence_food_per_week','residence_extras','rent_per_payment','private_food_per_week','private_extras','package_retained','residence_total','private_total','private_saving','maximum_rent'])
    for k,v in cases.items():
        r=compute(v)
        c=v['currency']
        amounts=[v[f] for f in money]+[r[t] for t in ('hall','rent','difference','ceiling')]
        w.writerow([k,c,v['weeks'],v['months']]+[('-' if a is not None and a<0 else '')+num(abs(a)if a is not None else None,digits(c))for a in amounts])
    return outbuf.getvalue()
refs=[
  "https://www.uv.es/uvweb/colegio-mayor-rector-peset/es/estudiants/admision/precios-1285913462746.html",
  "https://sangregorio.uniovi.es/solicitud-de-plaza",
  "https://www.pomona.edu/administration/international-domestic-programs/finances/fees-and-expenses",
  "https://studyabroad.temple.edu/programs/temple-university-japan-campus/semester-academic-year-summer-tokyo"
]
names=['Universitat de València · Rector Peset','Universidad de Oviedo · San Gregorio','Pomona College · IDPO','Temple University · Tokyo']
src='https://github.com/jason-shen2/catcasa-rental-data/tree/main/room_board/'
