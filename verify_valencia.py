"""Recompute the public fictional workbooks without fetching any listings."""
import csv, json
from datetime import date,timedelta
from decimal import Decimal as D
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from itertools import product
import quote_cases as cases
import ostuni,valencia

class Check(HTMLParser):
    def __init__(self,file):
        super().__init__()
        self.ids=set()
        self.fors=[]
        self.lang=[]
        self.canon=[]
        self.scripts=[]
        self.schema=[]
        self.links=[]
        self.structured=False
        self.feed(file.read_text(encoding='utf8'))
        self.close()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id'in a:
            assert a['id']not in self.ids
            self.ids.add(a['id'])
        if 'for'in a:self.fors.append(a['for'])
        if tag=='section'and a.get('class')=='qw':self.lang.append(a['lang'])
        if tag=='script':
            self.structured=a.get('type')=='application/ld+json'
            if 'src'in a:self.scripts.append(a['src'])
        if tag=='link'and a.get('rel')=='canonical':self.canon.append(a['href'])
        if tag=='a':self.links.append(a['href'])
    def handle_endtag(self,tag):
        if tag=='script':self.structured=False
    def handle_data(self,d):
        if self.structured:self.schema.append(json.loads(d))

def sheet(file):
    with (cases.DOCS/file).open(encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def check():
    if not __debug__:raise RuntimeError('Run with assertions')
    months=sheet('ostuni/canoni-2027.csv')
    summary=sheet('ostuni/annual-costs.csv')
    dates=sheet('valencia-dates/minimum.csv')
    quotes=sheet('valencia-dates/rent.csv')
    prices=sheet('valencia-dates/moves.csv')
    assert all(x['basis']=='fictional_example_v2'for x in months+summary+dates+quotes+prices)
    assert [r['month']for r in months]==[f'2027-{i:02d}' for i in range(1,13)]
    assert list(map(len,[months,summary,dates,quotes,prices]))==[12,2,2,2,11]
    assert all(D(x['variable_eur'])-D(x['flat_eur'])==D(x['variable_minus_flat_eur'])for x in months)
    for key,row in zip(['variable_eur','flat_eur'],summary):
        rent=sum(D(x[key])for x in months)
        whole=rent+D(row['extra_nights'])*D(row['extra_per_night_eur'])
        assert rent==D(row['rent_12_months_eur']) and whole==D(row['spent_after_refund_eur'])
        assert whole+D(row['refundable_deposit_eur'])==D(row['paid_before_refund_eur'])
        assert D(months[0][key])+D(row['refundable_deposit_eur'])==D(row['first_payment_eur'])
    assert [D(x['spent_after_refund_eur']) for x in summary]==[11410,11236]
    assert [D(x['first_payment_eur']) for x in summary]==[1320,2180]
    for q,d in zip(quotes,dates):
        n=(date.fromisoformat(q['common_checkout'])-date.fromisoformat(q['lease_start'])).days
        assert n==int(q['lease_nights'])==int(d['lease_nights'])
        assert n+int(q['bridge_nights'])==58 and d['plan']==q['plan']
        assert d['lease_start']==q['lease_start'] and d['checkout_exclusive']==q['common_checkout']
        total=D(q['written_total_eur'])+D(q['bridge_nights'])*D(q['bridge_per_night_eur'])+D(q['bridge_once_eur'])
        assert D(q['spent_eur'])==total and D(q['paid_before_refund_eur'])==total+D(q['refundable_deposit_eur'])
    assert [D(x['spent_eur']) for x in quotes]==[1510,1488]
    assert [D(x['paid_before_refund_eur']) for x in quotes]==[2110,2288]
    for row in prices:
        price=D(row['nightly_eur'])
        b=1170+price*8+30
        assert D(row['cost_b_eur'])==b and D(row['saving_if_later_eur'])==1510-b
        assert D(row['maximum_nightly_eur'])==D('38.75')
    annual=moving=0
    for extra,rateA,rateB,rent in product(range(32),[0,1,3111,99999999],[0,1,1200,99999999],[0,1,93000,99999999]):
        v=dict(cases.cents(cases.ANNUAL),extra=extra,nightA=rateA,nightB=rateB,fixed=rent)
        r=cases.annual(v)
        assert r['totalA']==1130000+extra*rateA and r['totalB']==12*rent+extra*rateB
        assert (rent<=r['cap'])==(r['gap']>=0)
        assert r['cap']*12<=r['totalA']-extra*rateB<(r['cap']+1)*12
        annual+=1
    for first,days,rate,fee in product([date(2028,2,28),date(2027,3,25),date(2027,10,30),date(2027,12,30)],range(1,33),[0,1,3875,3876,99999999],[0,3000,99999999]):
        v=dict(cases.cents(cases.MOVING),startA=str(first),startB=str(first+timedelta(days)),
               end=str(first+timedelta(days+23)),nightly=rate,once=fee)
        r=cases.moving(v)
        assert r['nights']==days and r['stayB']==23
        assert r['gap']==34000-fee-days*rate
        assert (rate<=r['cap'])==(r['gap']>=0)
        assert r['cap']*days<=34000-fee<(r['cap']+1)*days
        moving+=1
    for page,editions in [(ostuni,['it','en','zh-Hans']),(valencia,['it','es','en','zh-Hans'])]:
        leaf=page.SLUG+'.html'
        doc=cases.DOCS/leaf
        raw=doc.read_text(encoding='utf8')
        assert all(x not in raw.lower()for x in ['spacest','/listings/','noindex','undefined'])
        ck=Check(doc)
        assert ck.lang==editions and len(ck.fors)==(3*18 if page is ostuni else 4*9)
        assert set(ck.fors)<=ck.ids and len(ck.fors)==len(set(ck.fors))
        url='https://jason-shen2.github.io/catcasa-rental-data/'+leaf
        assert ck.canon==[url]and len(ck.schema)==1
        ld=ck.schema[0]
        assert ld['url']==url and ld['@type']=='Article'
        assert ld['dateModified']==page.NOTE['revised']and ld['datePublished']==page.NOTE['updated']
        assert ld['inLanguage']==editions and ld['headline']==page.NOTE['title']
        assert set(ld['citation'])<=set(ck.links)
        assert len(ck.scripts)==2
        for name in ck.scripts+ck.links:
            if name.startswith('https://'):continue
            target,_,fragment=name.partition('#')
            if target:assert (cases.DOCS/target).exists(),target
            elif fragment:assert fragment in ck.ids,fragment
        for feed in ['studies.xml','feeds/it.xml']:
            hits=[n for n in ET.parse(cases.DOCS/feed).getroot().findall('{*}entry') if n.findtext('{*}id')==url]
            assert len(hits)==1
            for k in ('title','updated','published','summary'):
                expected={'title':page.NOTE['title'],'updated':page.NOTE['revised'],'published':page.NOTE['updated'],
                          'summary':page.NOTE['intro']+' '+page.NOTE['limit']}
                assert hits[0].findtext('{*}'+k)==expected[k]
    return dict(annual=annual,moving=moving,exampleFiles=5,editions=7,entries=4)

if __name__=='__main__':print(json.dumps(check()))
