"""Budget scenarios for incoming exchanges at Waseda. All amounts are whole yen."""
import json, csv, io, re
from pathlib import Path
from datetime import date,datetime,timezone
from html import escape as h
from library.model import SITE, HOST, DOCS, PROJECT, PUBLISHER, EDITIONS, path, language

HERE=Path(__file__).resolve().parent
slug='waseda-exchange'
out=DOCS/slug
base=SITE+slug+'/'
checked='2027-01-01'
stamp='2027-01-01T10:00:47Z'
budget,power=80000,3000
tags=('en','ja','zh','zh-hant','ko','fr','it')
name={k:EDITIONS[k][1]for k in tags}
def origin(tag):return base+path(tag)
def sound(tag):return out/path(tag)/'index.html'
def market(tag):return HOST+'/'+({'ko':'en','zh-hant':'zh'}.get(tag,tag))+'/tokyo'
def reader(tag):return {'zh-hant':'zh','ko':'en','it':'en','fr':'en'}.get(tag,tag)
def prefix(tag):return '../' if tag!='en' else './'
def read(f):return json.loads((HERE/f).read_text())
prices=read('fees.json')
keys=tuple(prices)
assert keys==('sodai-n','sodai-s','hoshien-3','hoshien-5','nishi-r','nishi-l')
fixed=('linen','fire','registration','cleaning')
dates=('20270125T010000Z','20270205T010000Z')
directory='https://www.waseda.jp/inst/rlc/'
sites=[
  "https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/",
  "https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/waseda-univerisity-student-house/",
  "https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/waseda-houshien/",
  "https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/nishi-waseda-international-students-house/",
  "https://www.waseda.jp/inst/rlc/student_dormitory/exchange/",
  "https://www.waseda.jp/inst/rlc/student_dormitory/exchange/info/",
  "https://www.waseda.jp/inst/rlc/student_dormitory/exchange/info-2/",
  "https://www.waseda.jp/inst/rlc/student_dormitory/exchange/info-3/",
  "https://www.waseda.jp/inst/rlc/en/undergraduate/application/exchange/",
  "https://www.waseda.jp/inst/rlc/assets/uploads/2026/12/2027_Spring_Guideline.pdf",
  "https://www.waseda.jp/inst/rlc/en/faq/exchange/"
]
assert all(p.startswith(directory)for p in sites)
def links(tag):
    first=sites[4:8]if tag=='ja'else sites[:4]
    return first+sites[8:]
def fmt(n):
    assert type(n) is int and 0<=n<=9999999
    return '¥'+format(n,',')
def display(t,s):
    if t not in ('it','fr'):return s
    def yen(m):
        digits=m.group(1).replace(',','.' if t=='it' else '\u202f')
        return digits+'\u00a0¥'
    return re.sub(r'¥(\d{1,3}(?:,\d{3})*)',yen,s)
def span(interval):
    l,r=interval
    return fmt(l)+(' – '+fmt(r)if l!=r else '')
def category(v,cap):
    return 'under' if v[1]<=cap else 'partial' if v[0]<=cap else 'over'
def numbers(k,extra=power,b=budget):
    assert type(extra) is type(b) is int and 0<=extra<=99999 and 1<=b<=999999
    p=prices[k]
    additional=p['utilities']+p.get('service',0)+(extra if p.get('power')else 0)
    fees=sum(p.get(key,0)for key in fixed)
    month=[x+additional for x in p['rent']]
    four=[x*4+fees for x in month]
    return dict(monthly=month,other=fees,four=four,category=category(month,b))
def csvdata():
    s=io.StringIO(newline='')
    writer=csv.writer(s,lineterminator='\n')
    writer.writerow(['observed','room_group','currency','power_input_jpy','service_monthly_assumption_jpy',
                     'monthly_low','monthly_high','one_semester_extras','four_full_months_plus_extras_low',
                     'four_full_months_plus_extras_high','recurrent_cap','recurrent_fit','details','method'])
    for i,k in enumerate(keys):
        n=numbers(k)
        writer.writerow([checked,k,'JPY',power if prices[k].get('power')else 0,prices[k].get('service',0),
            *n['monthly'],n['other'],*n['four'],budget,n['category'],sites[1+i//2],base+'#method'])
    return s.getvalue()
def ics(tag,copy):
    """Two transparent zero-duration instants. Plain file only. No organizer, invitations or alerts."""
    def quote(s):return s.replace('\\','\\\\').replace('\n','\\n').replace(',','\\,').replace(';','\\;')
    def wrap(s):
        line=''
        for ch in s:
            if len((line+ch).encode('utf-8'))>75:
                end=line.rstrip(' ')
                yield end
                line=' '+line[len(end):]
            line+=ch
        yield line
    result=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//CatCasa//Tokyo Exchange Dates//EN','CALSCALE:GREGORIAN']
    for i,(key,at)in enumerate(zip(('open','close'),dates)):
        result+=['BEGIN:VEVENT','UID:waseda-exchange-spring-2027-'+key+'@catcasa.io',
                 'DTSTAMP:'+stamp.replace('-','').replace(':',''),'DTSTART:'+at,'TRANSP:TRANSPARENT',
                 'SUMMARY;LANGUAGE='+language(tag)+':'+quote(copy['calendar'][i]),
                 'DESCRIPTION;LANGUAGE='+language(tag)+':'+quote(copy['calendar'][2]),'URL:'+sites[8],'END:VEVENT']
    result+=['END:VCALENDAR']
    return '\r\n'.join(item for line in result for item in wrap(line))+'\r\n'
def text(tag):
    assert tag in tags
    return read('locales/'+tag+'.json')
