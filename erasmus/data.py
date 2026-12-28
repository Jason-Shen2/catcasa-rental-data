"""Reproducible Erasmus+ study illustrations. No individual property or award records."""
from decimal import Decimal
from fractions import Fraction
import csv
from io import StringIO
from pathlib import Path
import json
from urllib.parse import urlencode
from rent_fit.build import read, OBS, SITE, SOURCE, TYPES, NAMES, NATIONS
from term_budget.build import compact

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'docs' / 'erasmus-rent'
ROOT = 'https://jason-shen2.github.io/catcasa-rental-data/'
BASE = ROOT + 'erasmus-rent/'
EU = 'https://erasmus-plus.ec.europa.eu/opportunities/individuals/students/studying-abroad'
CODE = 'https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/erasmus'
STAMP = '2026-12-28T13:31:00Z'
DATE = STAMP[:10]
PROFILES = json.loads((HERE/'profiles.json').read_bytes())
COPY = json.loads((HERE/'copy.json').read_bytes())
PROGS = {p['id']:p for p in PROFILES}
LANGS = [p['lang'] for p in PROFILES]
A = ('AT','BE','DE','FR','IT')
B = ('ES','PT')
YEAR = '2026/27'
STUDY = 150
CHARGES = 5


def canonical(k):
    slug = PROFILES[k]['slug']
    return BASE + (slug+'/' if slug else '')


def link(p,r,count=CHARGES):
    return '#'+urlencode({'from':p['id'],'area':r['id'],'unit':r['type'],'rent':count})


def round_cents(q):
    # Input and output in cents. Symmetric ties away from zero.
    value = Fraction(abs(q))
    n = (value.numerator * 2 + value.denominator) // (2 * value.denominator)
    return n if q >= 0 else -n


def euros(q):
    return format(Decimal(round_cents(q))/100,'.2f')


def show(q,lang):
    raw = format(Decimal(round_cents(q))/100,',.2f').removesuffix('.00')
    grouping, decimal = {
      'fr':('\u202f',','), 'pt-PT':('\xa0',','), 'nl':('.',','),
      'de':('.',','), 'es':('.',','), 'it':('.',',')
    }.get(lang,(',','.'))
    value = raw.translate(str.maketrans({',':grouping,'.':decimal}))
    if lang in ('en','zh-Hans'):return '€'+value
    if lang=='nl':return '€\xa0'+value
    return value+'\xa0€'


def outputs(p,r,n=CHARGES):
    country = r['country']
    if p['from']==country or country not in A+B or n not in range(1,13):
        raise ValueError('Choose a foreign sample and 1–12 payments')
    rate = 100*(p['group1'] if country in A else p['group2'])
    grant = Fraction(rate*p['days'],30)
    cost = r['mid']*n
    delta = cost - grant
    coverage = round_cents(min(Fraction(1),grant/cost)*1000)
    return dict(rate=rate,grant=grant,cost=cost,gap=delta,share=coverage,per=grant/n)


def summary(rows):
    for p in PROFILES:
        items = [r for r in rows.values() if r['type']=='room' and p['from']!=r['country']]
        yield (p['id'],len(items),sum(r['mid']<=outputs(p,r)['rate'] for r in items),
               sum(outputs(p,r)['gap']<=0 for r in items))


def sheets(rows):
    def make(header):
        f = StringIO()
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        return f,w
    fp,pw=make('profile institution home_country study_year case_study_days funded_days basis AT_EUR BE_EUR DE_EUR ES_EUR FR_EUR IT_EUR PT_EUR room_areas one_rate_meets_one_room_median grant_meets_five_room_medians primary_source duration_or_context')
    fq,qw=make('profile area_id area_label destination type listing_count monthly_p25_EUR monthly_median_EUR monthly_p75_EUR rent_payments rent_total_EUR monthly_rate_EUR funded_days model_grant_EUR rent_minus_grant_EUR observed_utc scenario')
    fe,ew=make('edition language profile institution destination area_id type listing_count monthly_median_EUR rent_payments rent_total_EUR monthly_rate_EUR funded_days basis model_grant_EUR rent_minus_grant_EUR observed_utc rate_source context rent_source')
    total=0
    for k,(p,(_,m,a,b)) in enumerate(zip(PROFILES,summary(rows))):
        amounts=[('' if d==p['from'] else p['group1'] if d in A else p['group2']) for d in sorted(A+B)]
        pw.writerow([p['id'],p['name'],p['from'],YEAR,STUDY,p['days'],p['basis'],*amounts,m,a,b,p['source'],p['extra']])
        for key,r in sorted(rows.items()):
            if r['country']==p['from']: continue
            v=outputs(p,r)
            amounts=[euros(v['cost']),euros(v['rate']),p['days']]
            totals=[euros(v['grant']),euros(v['gap']),OBS]
            qw.writerow([p['id'],r['id'],r['label'],r['country'],r['type'],r['n'],*[euros(r[x]) for x in ['low','mid','high']],CHARGES,*amounts,*totals,BASE+link(p,r)])
            total+=1
            if key==(p['unit'],p['area']):
                ew.writerow([canonical(k),p['lang'],p['id'],p['name'],r['country'],r['id'],r['type'],r['n'],euros(r['mid']),CHARGES,*amounts,p['basis'],*totals,p['source'],p['extra'],SOURCE+'.csv'])
    assert total==1855
    return {'profiles.csv':fp.getvalue(),'comparisons.csv':fq.getvalue(),'examples.csv':fe.getvalue()}


def localized(rows,p):
    lang=p['lang']
    names={key:pair[int(lang=='zh-Hans')] for key,pair in NAMES.items()} if lang in ('en','zh-Hans') else {}
    names.update(COPY[lang]['names'])
    items={}
    for key,r in rows.items():
        item=compact(r,lang,p['site'],names)
        # A duplicated spelling can represent two different search IDs.
        item['choice']=item['choice']+' · '+item['id']
        items[key]=item
    return items


def validate():
    assert sorted(A+B)==sorted(NATIONS)
    assert sorted(p['from'] for p in PROFILES)==sorted([*NATIONS,'NL'])
    assert tuple(COPY)==tuple(LANGS) and len(PROGS)==len(LANGS)==8
    for k,p in enumerate(PROFILES):
        ui=COPY[p['lang']]
        assert ui.keys()==COPY['en'].keys() and ui['rules'].keys()==PROGS.keys()
        assert 0<p['days']<=STUDY and p['group1']>p['group2']>0
        assert (bool(p['slug'])==bool(k)) and p['source'].startswith('https://')
        assert all(value for value in ui.values())
    rows=read()
    assert max(r['mid'] for r in rows.values())<10**7 and min(r['mid'] for r in rows.values())>0
    return rows


if __name__=='__main__':
    rows=validate()
    for key,t in sheets(rows).items():print(key,len(t.splitlines())-1)
    print(*summary(rows))
