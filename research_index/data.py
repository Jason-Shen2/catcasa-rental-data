"""Join the public research tables by exact search key. No requests during a build."""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

from exam_dates.model import CASES
from first_pay.model import DATA as PAY_COPY
from japan_rent.model import NAMES as JAPAN, LABELS as JAPAN_COPY, lead as japan_lead
from library.model import DOCS, EDITIONS, SITE, area_label, atlas, language
from library.build import text
from subscriptions.atom import ATOM, articles, COMBINED_ONLY

HERE = Path(__file__).parent
EXTRA = {
    'leuven': ('BE', 'Leuven'), 'dresden': ('DE', 'Dresden'),
    'gaeta': ('IT', 'Gaeta'), 'alghero': ('IT', 'Alghero'),
    'montesilvano': ('IT', 'Montesilvano'), 'ostuni': ('IT', 'Ostuni'),
    'vimodrone': ('IT', 'Vimodrone'), 'mannheim': ('DE', 'Mannheim'),
    **{k:('JP',n['en']) for k,n in JAPAN.items() if k!='tokyo'},
}
EXONYMS = {
    'zh': {'gaeta':'加埃塔','alghero':'阿尔盖罗','montesilvano':'蒙特西尔瓦诺',
           'ostuni':'奥斯图尼','vimodrone':'维莫德罗内','mannheim':'曼海姆','fukuoka':'福冈'},
    'zh-hant': {'gaeta':'加埃塔','alghero':'阿爾蓋羅','montesilvano':'蒙特西爾瓦諾',
                'ostuni':'奧斯圖尼','vimodrone':'維莫德羅內','mannheim':'曼海姆','fukuoka':'福岡'},
    'ja': {'mannheim':'マンハイム','fukuoka':'福岡'}, 'ko': {'fukuoka':'후쿠오카','mannheim':'만하임'}
}
for tag in EDITIONS:
    keys = [q['city_filter'] for q in CASES]
    extra_names = json.loads((HERE.parent/'exam_dates'/'locales'/(tag+'.json')).read_bytes())['cities']
    for k in ('dresden','leuven'):
        assert k in keys
        EXONYMS.setdefault(tag,{})[k] = extra_names[k]
for tag,items in EXONYMS.items():
    items.update({k:n.get(tag,n['en']) for k,n in JAPAN.items() if k!='tokyo'})
# Only paths that have a landing page in the corresponding language.
LOCAL = {
    'de': 'berlin dresden dusseldorf frankfurt-am-main hamburg munich paris vienna bonn cologne essen graz kassel leipzig mannheim nurnberg offenbach-am-main potsdam stadtbergen stuttgart'.split(),
    'es': 'alicante barcelona bilbao madrid seville valencia alcala-de-henares almeria burjassot cartagena castello-de-la-plana fuenlabrada getafe granada malaga pamplona reus valladolid zaragoza'.split(),
    'pt': 'aveiro lisbon porto albufeira almada amadora braga cascais coimbra faro lagos matosinhos rio-tinto setubal tavira vila-nova-de-gaia'.split(), 'ja':list(JAPAN),
}
ISO_TO_KEY = {language(k): k for k in EDITIONS}
PRIORITY = ('room', 'studio', 'apartment')
TOWNS = {
    'florence':'Firenze', 'genoa':'Genova', 'naples':'Napoli', 'padua':'Padova',
    'reggio-emilia':"Reggio nell'Emilia", 'rome':'Roma', 'turin':'Torino', 'venice':'Venezia'
}
SKIP = {'litorale-nord', 'marina-di-caronia', 'vallevo'}
CAPS = {'milan': 'bocconi/room/850/M2/M4', 'paris': 'cnsmd-paris/room/1200/M11/M2'}
GROUPS = {'rent-deposit':'deposit', 'campus-lines':'campus', 'tokyo-lines':'rail',
          'studio-or-room':'studio', 'erasmus-rent':'grants'}

def csvfile(path):
    with (DOCS/path).open(encoding='utf-8',newline='') as source:
        return list(csv.DictReader(source))

def names():
    rows = {}
    for r in atlas():
        k = r['area_id']
        assert re.fullmatch('[a-z0-9-]+', k)
        titles = {tag:area_label(tag,r) for tag in EDITIONS}
        entry = dict(country=r['country_code'], original=r['area_label'], **titles)
        assert rows.setdefault(k,entry) == entry
    for k,(c,v) in EXTRA.items():
        assert k not in rows
        rows[k] = dict(country=c,original=v,**{tag:EXONYMS.get(tag,{}).get(k,v) for tag in EDITIONS})
    for tag in EDITIONS:
        assert len({(r['country'],r[tag].casefold()) for r in rows.values()})==len(rows)
    return dict(sorted(rows.items(),key=lambda x:(x[1]['country'],x[1]['en'].casefold())))

def istat(places):
    rows = defaultdict(list)
    for r in csvfile('italy-stays/istat-2025.csv'):
        rows[r['municipality_2025'].casefold()].append(r['istat_code'])
    codes = {}
    for k,v in places.items():
        if v['country']!='IT' or k in SKIP:
            continue
        title = TOWNS.get(k,v['original'])
        found = rows[title.casefold()]
        if len(found)!=1:
            raise ValueError('Check the Italian municipality '+k)
        codes[k] = found[0]
    return codes

def targets(places):
    areas = {k:dict(c=v['country']) for k,v in places.items()}
    typ = lambda s:min(s,key=PRIORITY.index)
    categories = defaultdict(set)
    for r in atlas():
        if r['listing_type'] in PRIORITY:
            categories[r['area_id']].add(r['listing_type'])
    minimum = defaultdict(set)
    for row in csvfile('minimum-stay/minimum-stay-2026-12-30.csv'):
        if row['monthly_cap_eur']=='all':
            minimum[row['area_id']].add(row['listing_type'])
    assert len(minimum)==90 and sum(map(len,minimum.values()))==119
    for k,units in minimum.items():
        areas[k]['minimum']=typ(units)
    for k,units in categories.items():
        u = typ(units)
        other = 'milan' if k!='milan' else 'madrid'
        assert u in categories[other]
        areas[k].update(u=u,b=other)
    for r in CASES:
        areas[r['city_filter']]['exam'] = r['id']
    for k,v in istat(places).items():
        areas[k]['istat'] = v
    from calendar_dates.audit import read as calendar_data
    for k,c in calendar_data()[1].items():
        assert areas[k]['c']==c
        areas[k]['leaseDates']=True
    for r in csvfile('lower-rent/by-area.csv'):
        data = areas[r['area_id']]
        data['lowerRent'] = typ([data.get('lowerRent',r['type']),r['type']])
    for r in csvfile('rent-deposit/pairs.csv'):
        data = areas[r['area_id']]
        data['deposit'] = typ([data.get('deposit',r['type']),r['type']])
    for row in csvfile('studio-or-room/studio-room.csv'):
        areas[row['area_id']]['both'] = True
    for k,v in CAPS.items():
        areas[k]['lines'] = v
    areas['munich']['gap'] = 'munich-lmu'
    areas['bruxelles']['gap'] = 'brussels-june'
    areas['leuven']['gap'] = 'leuven-friday'
    areas['dresden']['gap'] = 'dresden-two-stays'
    areas['lille']['gap'] = 'lille-welcome'
    areas['vienna']['gap'] = 'vienna-kickoff'
    areas['madrid']['gap'] = 'madrid-spring'
    areas['lisbon']['gap'] = 'lisbon-assessment'
    areas['padua']['gap'] = 'padua-welcome'
    areas['tokyo']['rail'] = True
    # The sending institution is an example. Never link to a domestic Erasmus+ trip.
    valid = {(r['area_id'],r['type'],r['profile']) for r in csvfile('erasmus-rent/comparisons.csv')}
    for k,r in areas.items():
        if 'u' not in r or r['c']=='JP':
            continue
        assert (k,r['u'],'utrecht') in valid
        r['grant'] = True
    for k,r in areas.items():
        # English and Italian exist everywhere. Gaeta has two languages.
        r['versions']=['en','it']+([] if k=='gaeta' else ['fr','zh'])
        r['versions'].extend(l for l,keys in LOCAL.items() if k in keys)
    from campus_rooms.model import LIST as campus_points
    for point in campus_points:
        for key, _ in point['search']:
            areas[key].setdefault('campusRooms',point['id'])
    areas['barcellona']['campusRooms']='roger'
    return areas

def covers(areas):
    fields = {'minimum-stay':'minimum','rent-library':'u', 'term-budget':'u', 'exam-rent':'exam',
              'italy-stays':'istat','rent-deposit':'deposit', 'lower-rent':'lowerRent', 'lease-dates':'leaseDates', 'studio-or-room':'both',
              'campus-lines':'lines', 'semester-gaps':'gap', 'tokyo-lines':'rail',
              'rent-fit':'grant','erasmus-rent':'grant'}
    by_topic = {key:[k for k,r in areas.items() if field in r] for key,field in fields.items()}
    # The payment schedule can be used anywhere. No city has a dedicated preset.
    by_topic['first-pay']=[]
    # No directory listing for the Oviedo case.
    by_topic['room-board']=['valencia','tokyo']
    # The selected area sets the initial message language and a direct local rental guide.
    by_topic['room-message']=list(areas)
    assert all(areas[k]['c']=='JP' for k in JAPAN)
    by_topic['japan-rent']=list(JAPAN)
    by_topic['campus-rooms']=[k for k,a in areas.items() if 'campusRooms' in a]
    by_topic['semester-lab']=['milan','berlin','tokyo','madrid','barcelona','porto','bruxelles','vienna','paris']
    by_topic['mietvergleich']=[]
    by_topic['read-rent']=[]
    assert 'lyon' in areas
    by_topic['fle-logement']=['lyon']
    by_topic['keys-at-eight']=['milan']
    by_topic['waseda-exchange']=['tokyo']
    from budget_steps.model import places as price_areas
    assert price_areas.keys()<=areas.keys()
    by_topic['budget-steps']=sorted(price_areas)
    return by_topic

def locale(tag):
    return json.loads((HERE/'ui.json').read_text())[tag]

def editions():
    # Manually curated cards already include these editions, including .html paths.
    from catalogue import OTHER
    curated = {link.split('#')[0]:lang for *_,links in OTHER for lang,link in links.items()}
    tools = defaultdict(dict)
    studies = {tag:text(tag)['studies'] for tag in EDITIONS}
    for tag,items in articles().items():
        for _,entry in items:
            path = entry.find(ATOM+'link').attrib['href'].removeprefix(SITE)
            if '/' not in path:
                continue
            if path in curated:
                assert tag == curated[path]
                continue
            key = path.split('/')[0]
            assert tag not in tools[key] and (DOCS/path/'index.html').is_file()
            if key in GROUPS:
                title, summary = studies[tag][GROUPS[key]]
            elif key=='term-budget':
                title, summary = locale(tag)['term']
            else:
                title = entry.findtext(ATOM+'title').removesuffix(' | CatCasa')
                summary = (locale(tag)['gaps'] if key=='semester-gaps' else entry.findtext(ATOM+'summary'))
            tools[key][tag] = (path,title,summary)
    for path,tag in COMBINED_ONLY.items():
        assert (DOCS/path/'index.html').is_file()
        if path=='first-pay/'+tag+'/':
            tools['first-pay'][tag]=(path,PAY_COPY[tag]['title'],PAY_COPY[tag]['news'])
        else:
            assert path=='japan-rent/'+tag+'/'
            tools['japan-rent'][tag]=(path,JAPAN_COPY[tag]['title'],japan_lead(tag))
    assert set(tools['first-pay'])==set(PAY_COPY)
    assert set(tools['japan-rent'])==set(JAPAN_COPY)
    return tools

def videos():
    films = defaultdict(dict)
    for row in json.loads((HERE/'films.json').read_text()):
        _,tag,folder,key = row['path'].split('/')
        assert folder=='rent-videos' and row['language'].split('-')[0]==tag
        assert tag not in films[key] and tag in EDITIONS
        title = re.sub(r' (?:\||·) CatCasa$', '', row['title'])
        films[key][tag] = ('https://catcasa.io'+row['path'],title,row['summary'])
    return films

def interactions(places,areas):
    labels = json.loads((HERE/'ui.json').read_text())
    countries = {tag:text(tag)['countries'] for tag in EDITIONS}
    for tag in EDITIONS:
        numbers = {f for f in ('{studies}','{tools}','{films}','{areas}') if f in labels[tag]['words'][2]}
        assert len(numbers)==4 and len(labels[tag]['words'])==13
    titles={}
    for k,row in places.items():
        titles[k] = {tag:row[tag] for tag in EDITIONS if tag=='en' or row[tag]!=row['en']}
        if row['original'] not in titles[k].values():
            titles[k]['native']=row['original']
    fx = {ISO_TO_KEY[r['lang']]:r['display_currency'] for r in csvfile('term-budget/comparisons.csv')}
    grant = {ISO_TO_KEY[r['language']]:r['profile'] for r in csvfile('erasmus-rent/examples.csv')}
    eligible = defaultdict(set)
    for row in csvfile('erasmus-rent/comparisons.csv'):
        eligible[row['destination']].add(row['profile'])
    return dict(areas=areas,names=titles,countries=countries,
                ui={tag:{k:v for k,v in t.items() if k not in ('term','gaps')} for tag,t in labels.items()},
                iso={tag:language(tag) for tag in EDITIONS},fx=fx,fromProfile=grant,
                eligible={c:sorted(v) for c,v in eligible.items()})
