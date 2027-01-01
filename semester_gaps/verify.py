"""Recompute the worked examples by enumerating individual dates, then check each static edition."""
from datetime import date, timedelta
from itertools import combinations, product
from pathlib import Path
from html import unescape
import csv
import json
import re
import struct
import xml.etree.ElementTree as ET
import build

def enumerate_nights(dates, rate, fee):
    a,b,c,d=map(date.fromisoformat,dates)
    nights=lambda x,y:{x+timedelta(days=i) for i in range((y-x).days)}
    stay=nights(a,b)
    hosted=nights(c,d)
    missing=stay-hosted
    blocks=sum(when-timedelta(days=1) not in missing for when in missing)
    return dict(all=len(stay),covered=len(hosted & stay),early=sum(x<c for x in missing),
                late=sum(x>=d for x in missing),bookings=blocks,gaps=len(missing),price=rate*len(missing)+fee*blocks)

checks=0
for year,month,day in [(2028,2,24),(2027,3,23),(2027,10,26),(2026,12,26)]:
    slots=[(date(year,month,day)+timedelta(days=i)).isoformat() for i in range(11)]
    for x,y in product(list(combinations(slots,2)),repeat=2):
        for rate,fee in [(0,0),(60,10),(3539,311)]:
            assert build.gap(x+y,rate,fee)==enumerate_nights(x+y,rate,fee),(x,y,rate,fee)
            checks+=1
here=build.OUT
with (here/build.DOWNLOAD).open(encoding="utf8",newline="") as handle:
    table=list(csv.DictReader(handle))
assert len(table)==len(build.CASES)==14
for i,(row,case) in enumerate(zip(table,build.CASES)):
    times=[row[key] for key in ('example_arrival','example_departure','room_first_night','room_check_out')]
    assert row['example']==case['id'] and row['campus']==case['campus'] and times==case['dates']
    assert row['room_dates_basis']==('assumed' if row['example'] in ('munich-lmu','leuven-sublet','dresden-two-stays',
              'lille-welcome','madrid-spring','lisbon-assessment','padua-welcome') else 'published')
    assert [row[key] for key in ('housing_reference','calendar_reference')]==[build.REFS['sources'][s] for s in case['sources'][:2]]
    assert int(row['example_nightly_eur'])==60 and int(row['example_per_booking_eur'])==10
    got=enumerate_nights(times,60,10)
    for key,field in zip(('all','covered','early','late','gaps','bookings','price'),
                         ('nights_needed','covered','before','after','extra_nights','extra_bookings','example_extra_eur')):
        assert got[key]==int(row[field]),(i,field)
    assert (got['all'],got['covered'],got['price'])==[(153,152,70),(139,138,70),(127,125,130),(127,124,190),(146,142,250),(146,139,430),(146,111,2110),(139,111,1700),
           (149,141,490),(127,119,490),(145,119,1570),(128,123,310),(136,126,620),(130,122,490)][i]
for key,weekday in [('2027-06-25',4),('2027-06-26',5),('2027-01-22',4),('2027-01-23',5)]:
    assert date.fromisoformat(key).weekday()==weekday
assert (here/build.DOWNLOAD).read_bytes()==build.csv_export().encode('utf8')
with (here/build.BILLING).open(encoding="utf8",newline="") as handle:
    ledger=list(csv.DictReader(handle))
assert (here/build.BILLING).read_bytes()==build.access_csv().encode()
assert len(ledger)==14
for row,base,case in zip(ledger,table,build.CASES):
    assert row['example']==case['id']
    assert row['nights_to_arrange']==base['extra_nights']
    assert row['study']==build.BASE+'#'+case['id']
    assert [row[f'reference_{i}']for i in range(1,5)if row[f'reference_{i}']]==[build.REFS['sources'][k]for k in case['sources']]
    nights=row['of_which_within_billed_period_if_known']
    if case.get('billed'):
        def generate(pair):
            lo,hi=map(date.fromisoformat,pair)
            return {lo+timedelta(days=n)for n in range((hi-lo).days)}
        unpaid_access=generate(case['dates'][:2])-generate(case['dates'][2:])
        assert int(nights)==len(unpaid_access&generate(case['billed']))
        assert int(nights)=={'leuven-monday':3,'lille-welcome':7}.get(case['id'],0)
    else:
        assert nights==row['billed_start_if_known']==row['billed_end_if_known']==''
assert int(table[5]['example_extra_eur'])-int(table[4]['example_extra_eur'])==180
assert [int(table[7][s])for s in ('before','after','extra_bookings')]==[7,21,2]
assert [base['before'] for base in table[8:]]==['8','8','26','5','4','8']
assert int(table[10]['example_extra_eur'])-int(table[9]['example_extra_eur'])==1080
assert table[12]['extra_bookings']=='2' and table[12]['after']=='6'
assert date(2027,1,3).weekday()==date(2027,2,21).weekday()==6
assert date(2027,2,5).weekday()==4 and date(2027,2,8).weekday()==0
home=(here.parent/'index.html').read_text(encoding='utf8')
urls=[n.text for n in ET.parse(here.parent/'sitemap.xml').findall('.//{*}loc')]
feed=ET.parse(here.parent/'studies.xml').findall('./{*}entry')
entries=[n.find('{*}id').text for n in feed]
assert len(urls)==len(set(urls)) and len(entries)==len(set(entries))
assert {u for u in urls if u.startswith(build.BASE)}=={build.canonical(i) for i in range(5)}
article_total=0
for i,slug in enumerate(build.SLUGS):
    text=(here/slug/'index.html').read_text(encoding='utf8')
    assert text==build.build(i) and '<html lang="'+build.LANGS[i]+'">' in text
    url=build.canonical(i)
    assert f'href="semester-gaps/{slug}"' in home
    assert entries.count(url)==1 and feed[entries.index(url)].find('{*}title').text==build.COPY['h1'][i]
    assert text.count('<h1>')==1 and f'<link rel="canonical" href="{url}">' in text
    ids=re.findall(r' id="([^"]+)"',text)
    assert len(set(ids))==len(ids) and set(['plan','method','examples','next'])<=set(ids)
    easy=unescape(text.split('<body')[1].split('<script')[0])
    assert build.COPY['intro'][i] in easy
    articles=re.findall(r'<article id="([^"]+)"',easy)
    assert articles==[item['id'] for item in build.CASES]
    article_total+=len(articles)
    assert easy.count('<th scope="row">')==14 and build.BILLING in easy
    assert text.count('rel="alternate" hreflang="')==6
    assert all(f'hreflang="{code}" href="{build.canonical(j)}"' in text for j,code in enumerate(build.LANGS))
    for row,case in zip(table,build.CASES):
        block=easy.split('<article id="'+case['id']+'">')[1].split('</article>')[0]
        assert '/'+case['market']+'"' in block
        assert case['facts'][i] in block and case['example'][i] in block and case['ask'] in block
        assert re.findall(r'datetime="(.*?)"',block)==case['dates']
        assert build.amt(row['example_extra_eur'],i) in block
    ld=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',text).group(1))
    assert ld['url']==url and ld['inLanguage']==build.LANGS[i]
    assert ld['author']['name']=='CatCasa' and ld['mainEntity']['isAccessibleForFree']
    assert ld['mainEntity']['url']==url+'#plan'
    assert all(('href="'+href+'"') in easy for href in ld['citation'])
    assert len(ld['citation'])==len(build.REFS['sources'])
    image=(here/ld['image'].rsplit('/',1)[-1]).read_bytes()
    assert image[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('!II',image[16:24])==(1200,630)
print(json.dumps(dict(examples=len(table),formulaChecks=checks,editions=len(build.SLUGS),
                      sitemap=len(urls),feed=len(entries),staticArticles=article_total)))
