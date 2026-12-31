"""Build only from the archived anonymous group counts. No external requests."""
from pathlib import Path
from urllib.parse import urlencode
import json
import csv
import io

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'docs' / 'japan-rent'
SITE = 'https://jason-shen2.github.io/catcasa-rental-data/'
ROOT = SITE + 'japan-rent/'
HOST = 'https://catcasa.io'
SAMPLE = json.loads((HERE / 'sample.json').read_text(encoding='utf8'))
ROWS, CAPS = SAMPLE['rows'], SAMPLE['thresholds']
NAMES = json.loads((HERE / 'names.json').read_text(encoding='utf8'))
LABELS = {k:json.loads((HERE / 'lang' / (k+'.json')).read_text(encoding='utf8'))
          for k in 'en ja zh zh-hant ko vi id ne hi my si ta it de es fr pt nl'.split()}
KEYWORD = {'apt':'furnished apartment', 'private':'private room','shared':'shared room'}
FAQ = 'https://x-house.co.jp/{}/faq/service/45/'
JASSO = 'https://www.studyinjapan.go.jp/en/life/accomodation/'
CASE = 'この物件では、家賃のほかに毎月いくらかかりますか。水道・電気・ガス・インターネットは自分で契約しますか。入居時と退去時に一度だけ支払う費用も、項目ごとに教えていただけますか。'

def key(r):
    return r['city'] + ('' if r['type']=='apt' else '-'+r['type'])

def locale(tag):
    return {'zh':'zh-Hans', 'zh-hant':'zh-Hant', 'pt':'pt-PT'}.get(tag,tag)

def origin(tag):
    return ROOT + (tag+'/' if tag!='en' else '')

def dest(tag):
    return OUT if tag=='en' else OUT/tag

def source(tag):
    if tag=='ja':
        return 'ja', 'https://x-house.co.jp/faq/service/45/'
    k = {'ta':'en','nl':'en'}.get(tag,tag)
    return 'pt-BR' if k=='pt' else locale(k), FAQ.format({'zh':'cn','zh-hant':'tw'}.get(k,k))

def map_lang(tag):
    if tag in {'fr','it','zh'}:return tag
    return 'zh' if tag=='zh-hant' else 'en'

def guide_lang(tag):
    return 'ja' if tag=='ja' else map_lang(tag)

def guide(tag, r):
    return f"{HOST}/{guide_lang(tag)}/{r['city']}"

def hits(tag,r,limit):
    args = {'term':'long','query':KEYWORD[r['type']],'max':str(limit),'lang':map_lang(tag)}
    return HOST+'/cities/'+r['city']+'?'+urlencode(args)

def city_name(tag,row):
    d=NAMES[row['city']]
    return d.get(tag,d['en'])

def label(tag,r):
    return city_name(tag,r)+' · '+LABELS[tag][r['type']]

def money(t,n):
    if t=='ja':return f'{n:,}円'
    if t in ('zh','zh-hant'):return ('¥' + f'{n:,}')
    if t in ('it','de','nl','vi','id','es'):return f'{n:,}'.replace(',','.')+'\u00a0JPY'
    if t in ('fr','pt'):return f'{n:,}'.replace(',','\u202f')+'\u00a0JPY'
    return f'¥{n:,}'

def example(tag):
    row,budget,reserve = LABELS[tag]['preset']
    r=ROWS[row]
    net=budget-reserve
    full=r['atMost'][CAPS.index(budget)]
    left=r['atMost'][CAPS.index(net)]
    return dict(group=r, gross=money(tag,budget), reserve=money(tag,reserve), net=money(tag,net),
                before=full,after=left,loss=full-left)

def lead(tag):
    return LABELS[tag]['lead'].format(**example(tag))

def validate():
    assert len(ROWS)==9 and len({key(r) for r in ROWS})==9
    assert len(NAMES)==7 and {r['city'] for r in ROWS if r['type']=='apt'}==set(NAMES)
    assert all(r['type']=='apt' or r['city']=='tokyo' for r in ROWS)
    assert sum(r['n'] for r in ROWS if r['type']=='apt')==SAMPLE['sampledFurnished']==1437
    assert SAMPLE['visibleLongTerm']==1642 and SAMPLE['furnishedCount']==1529
    assert CAPS==list(range(50000,100001,10000))
    for r in ROWS:
        assert len(r['atMost'])==len(CAPS)
        values=[0,*r['atMost'],r['n']]
        assert all(type(n)==int for n in values) and values==sorted(values)
        assert r['n']>=SAMPLE['minimum']==20 and r['medianJPY']>0
        for cap,n in zip(CAPS,r['atMost']):
            if n*2<r['n']:assert r['medianJPY']>cap
            if n*2>r['n']:assert r['medianJPY']<=cap
    assert {p.stem for p in (HERE/'lang').glob('*.json')}==set(LABELS)
    for tag,copy in LABELS.items():
        assert copy['tag']==tag and set(copy)==set(LABELS['en'])
        e=example(tag)
        assert e['loss']>0 and e['after']>0
        assert all(f'{k}' in copy['lead'] for k in ('{before}','{after}','{gross}','{net}','{reserve}','{loss}'))
        assert copy['map'].count('{net}')==1
        assert copy['about'].count('{all}')==copy['about'].count('{units}')==1
        assert len(lead(tag))<490
    assert len({lead(tag) for tag in LABELS})==len(LABELS)
    assert len(set(map(locale,LABELS)))==len(LABELS)==18

def spreadsheet():
    output=io.StringIO()
    w=csv.writer(output,lineterminator='\n')
    w.writerow(['observation_utc','country','operator','city_filter','category','listings','median_starting_rent_jpy_per_month']+
               [f'at_most_{limit}_jpy' for limit in CAPS])
    for r in ROWS:
        w.writerow([SAMPLE['endUTC'],'JP',SAMPLE['source'],r['city'],KEYWORD[r['type']],r['n'],r['medianJPY'],*r['atMost']])
    return output.getvalue()
