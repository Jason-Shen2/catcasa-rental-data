"""Static bilingual rent-band explorer. The build never requests a listing or user data."""
import csv
from decimal import Decimal
from hashlib import sha256
from html import escape
from io import StringIO
import json
from pathlib import Path
from urllib.parse import urlencode
import re
import unicodedata

HERE = Path(__file__).resolve().parent
if __package__ in (None, ''):
    import sys
    sys.path.insert(0, str(HERE.parent))
from lease_bridge import anchor as rent_example
OUT = HERE.parent / 'docs' / 'rent-fit'
BASE = 'https://jason-shen2.github.io/catcasa-rental-data/rent-fit/'
SITE = 'https://catcasa.io'
OBS = '2026-12-26T14:03:51.896Z'
SOURCE = SITE + '/rent-atlas-data/2026-12-26/all'
TYPES = ('room', 'studio', 'apartment')
NATIONS = {'AT': ('Austria','奥地利'), 'BE': ('Belgium','比利时'), 'DE': ('Germany','德国'),
           'ES': ('Spain','西班牙'), 'FR': ('France','法国'), 'IT': ('Italy','意大利'), 'PT': ('Portugal','葡萄牙')}
UNITS = {'room': ('Private room','独用卧室'), 'studio': ('Studio','开间'), 'apartment': ('Apartment','一居及以上整套')}
PAIRS = [('room',600),('room',700),('room',900),('studio',1200),('apartment',1600)]
EXPECTED = [(154,21239,104,97,83),(154,21239,120,115,102),(154,21239,145,140,130),
            (34,2270,25,16,9),(77,8924,53,35,17)]
NAMES = {
    'milan': ('Milan','米兰'), 'rome': ('Rome','罗马'), 'lisbon': ('Lisbon','里斯本'), 'bruxelles': ('Brussels','布鲁塞尔'),
    'paris':('Paris','巴黎'), 'berlin':('Berlin','柏林'), 'porto':('Porto','波尔图'), 'vienna': ('Vienna','维也纳'),
    'madrid': ('Madrid','马德里'), 'barcelona': ('Barcelona', '巴塞罗那'), 'valencia': ('Valencia', '瓦伦西亚'),
    'munich': ('Munich','慕尼黑'), 'cologne': ('Cologne','科隆'), 'strasbourg': ('Strasbourg','斯特拉斯堡'),
    'bologna': ('Bologna','博洛尼亚'), 'venice': ('Venice','威尼斯'), 'florence': ('Florence','佛罗伦萨'),
    'padua': ('Padua','帕多瓦'), 'hamburg':('Hamburg','汉堡'), 'lyon':('Lyon','里昂'), 'nice':('Nice','尼斯'),
    'frankfurt-am-main':('Frankfurt am Main','美因河畔法兰克福'), 'graz':('Graz','格拉茨'),
    'grenoble':('Grenoble','格勒诺布尔'), 'turin':('Turin','都灵'), 'lille':('Lille','里尔'),
    'naples':('Naples','那不勒斯'), 'toulouse':('Toulouse','图卢兹'), 'bordeaux':('Bordeaux','波尔多'),
    'seville':('Seville','塞维利亚'), 'bilbao':('Bilbao','毕尔巴鄂'), 'granada':('Granada','格拉纳达'),
}

def esc(v):
    return escape(str(v), quote=True)

def cents(x):
    value = Decimal(x) * 100
    assert 0 < value == int(value)
    return int(value)

def euro(value):
    return '€' + format(Decimal(value)/100, ',.2f' if value%100 else ',.0f')

def key_text(s):
    return ''.join(c.lower() for c in unicodedata.normalize('NFKD',s) if not unicodedata.combining(c))

def read():
    data = (HERE/'eur.csv').read_bytes()
    assert sha256(data).hexdigest() == '4bc58f2f261371fe0e6300827dbd0e52b27319b6f9fe6fce750529a3fe8216ca'
    rows, names = {}, {}
    for x in csv.DictReader(StringIO(data.decode('utf8'))):
        typ, zone = x['listing_type'],x['area_id']
        assert re.fullmatch('[a-z0-9-]+',zone) and typ in TYPES
        assert x['currency']=='EUR' and x['observed_utc']==OBS and x['country_code'] in NATIONS
        assert x['source']==SITE+'/en/rent-atlas'
        n = int(x['listing_count'])
        price = [cents(x[k]) for k in ('monthly_p25','monthly_median','monthly_p75')]
        assert price==sorted(price) and n>=10 and (typ,zone) not in rows
        label = x['area_label']
        assert names.setdefault(zone,(x['country_code'],label))==(x['country_code'],label)
        rows[typ,zone]={'id':zone,'type':typ,'country':x['country_code'],'label':label,
                        'n':n,'low':price[0],'mid':price[1],'high':price[2]}
    assert len(rows)==265 and len(names)==193 and sum(r['n'] for r in rows.values())==32433
    return rows

def limits(rows):
    for i,(typ,cap) in enumerate(PAIRS):
        selected=[r for r in rows.values() if r['type']==typ]
        result=(len(selected),sum(r['n'] for r in selected),
                *(sum(r[k] <= cap*100 for r in selected) for k in ('low','mid','high')))
        assert result==EXPECTED[i]
        yield (typ,cap,*result)

def csv_export(rows):
    f=StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['observed_utc','housing_type','monthly_limit_eur','eligible_area_filters','included_ads',
                'p25_at_or_below','median_at_or_below','p75_at_or_below','source'])
    for row in limits(rows):
        w.writerow([OBS,*row,SOURCE+'.csv'])
    return f.getvalue()

def canonical(zh):
    return BASE + ('zh/' if zh else '')

def name(r,zh):
    return NAMES.get(r['id'],(r['label'],r['label']))[zh]

def label(r,zh):
    display=name(r,zh)
    other=r['label']
    return display if display==other else display+' · '+other

def browse(r,zh,limit=None):
    city=r['id']
    path={'milan':'/explore','paris':'/paris'}.get(city,'/cities/'+city)
    typ='one-bedroom,multi-bedroom' if r['type']=='apartment' else r['type']
    query=dict(term='long',types=typ,lang='zh' if zh else 'en')
    if limit is not None:
        query['max']=str(limit)
    return SITE+path+'?'+urlencode(query)

def city_link(r,zh):
    return SITE+('/zh/' if zh else '/en/')+r['id']+'#area-rents'

def json_safe(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def options(pairs,selected=None):
    return ''.join(f'<option value="{esc(key)}"'+(' selected' if key==selected else '')+
                   '>'+esc(val)+'</option>' for key,val in pairs)

CAMPUS = [
    ('milan','Politecnico di Milano','https://www.residenze.polimi.it/en/full-rate-accomodation/',
     'Check the first day you are charged',
     'For its 2026–27 full-rate residences, Politecnico di Milano bills from the start of the booked semester or year, even if you move in later. Ask a private landlord which dates count. Compare the total for the same stay.',
     '先问清从哪一天计费',
     '米兰理工大学 2026–27 学年全价宿舍按预订的整学期或学年计费。晚入住也从预订期首日算起。对照校外报价时，先问清起止日期，再比较同一段住宿要付的总额。'),
    ('valencia','Universitat de València','https://www.uv.es/uvweb/colegio-mayor-rector-peset/es/colegio-mayor-rector-peset/preinscripcion-col-legi-major-rector-peset-1285910232936/Novetat.html?id=1286493216536',
     'Account for meals as well as rent',
     'Rector Peset’s 2026–27 full-board offer includes meals every day, electricity, water and Eduroam. When comparing a private room, add only the food and bills you would pay separately.',
     '把包餐和另付的账单分开',
     '瓦伦西亚大学 Rector Peset 宿舍 2026–27 学年套餐含一周七天的膳食、水电和 Eduroam 网络。比较校外房间时，把需要另付的餐费和账单计入每月支出。'),
    ('strasbourg','Université de Strasbourg','https://international-welcome.unistra.fr/funding-your-mobility-in-strasbourg/budgeting/',
     'Separate setup charges from bills',
     'The University of Strasbourg lists possible connection charges for electricity, gas and Wi-Fi separately from regular bills. Check which services are already active. Enter each setup charge only once.',
     '开通费只算一次',
     '斯特拉斯堡大学把电、燃气和网络可能产生的开通费与每月账单分开列。先问清房间已经开通哪些服务。每笔需承担的开通费只计一次。'),
    ('cologne','Universität zu Köln · WiSo','https://wiso.uni-koeln.de/en/studium/international/incoming-exchange-at-wiso/nomination-info-for-coordinators',
     'Confirm your exchange route',
     'Cologne’s WiSo faculty excludes students nominated as early leavers from student housing on that route. For a private flatshare, ask what Warmmiete includes and how much you would pay separately for electricity and Wi-Fi.',
     '确认自己的交换项目资格',
     '科隆大学 WiSo 学院说明，以提前离校身份获提名的交换生不符合该项目的学生住房资格。看校外合租时，问清 Warmmiete 包含哪些费用，电费和网络费还要分摊多少。'),
]

def lessons(rows,zh):
    out=[]
    for city,source,url,en_title,en_text,zh_title,zh_text in CAMPUS:
        r=rows['room',city]
        sample=f'单间中位数 {euro(r["mid"])} · {r["n"]:,} 条' if zh else f'Private rooms · {euro(r["mid"])} median · {r["n"]:,} ads'
        out.append(f"""<article>
<div><h3><a href="{city_link(r,zh)}">{esc(name(r,zh))}</a></h3>
<p class="meta">{sample}</p></div>
<div><h4>{esc(zh_title if zh else en_title)}</h4><p>{esc(zh_text if zh else en_text)}</p>
<a class="reference" hreflang="{'es' if city=='valencia' else 'en'}" href="{esc(url)}">{esc(source)} ↗</a></div>
</article>""")
    return '\n'.join(out)

def initial_panel(r,side,zh):
    t=lambda a,b:b if zh else a
    link_to_stay=rent_example(t('en','zh-Hans'),SITE+'/'+t('en','zh')+'/'+r['id'],r['type'],5,700,place=name(r,zh))
    diff=70000-r['mid']
    gap=t('€5 below budget','比预算低 €5') if diff==500 else t('€35 over budget','比预算高 €35')
    assert diff in (500,-3500)
    upper=100000
    percent=lambda x: format(x*100/upper,'.4f')+'%'
    sample=t('ads','条挂牌')
    link=t('Find rooms up to €700','查找 €700 以内的单间')
    return f"""<article class="panel" id="place-{side}">
<div class="pair-title"><span class="dot" aria-hidden="true">{side.upper()}</span>
<h3><a data-place href="{city_link(r,zh)}">{esc(name(r,zh))}</a></h3><span class="sample" data-sample>{r['n']:,} {sample}</span></div>
<div class="fig"><strong data-median>{euro(r['mid'])}</strong> <span>{t('median','中位数')}</span>
<span class="delta {'over' if diff<0 else 'under'}" data-gap>{gap}</span></div>
<div class="ruler" aria-hidden="true">
<span data-band style="left:{percent(r['low'])};width:{percent(r['high']-r['low'])}"></span>
<i data-tick style="left:{percent(r['mid'])}"></i><b data-pin style="left:70%"></b></div>
<div class="fig-foot"><span data-range>{t('Middle 50%','中间 50%')} · {euro(r['low'])}–{euro(r['high'])}</span>
<a href="{esc(browse(r,zh,700))}" data-listings>{link} ↗</a></div>
<div class="fig-foot">{link_to_stay}</div>
</article>"""

def raw_table(rows,zh):
    order=lambda r:(TYPES.index(r['type']),key_text(name(r,zh)),r['id'])
    out=[]
    for r in sorted(rows.values(),key=order):
        zone,typ,cc=r['id'],r['type'],r['country']
        # Keep a stable anchor and enough data for the local controls.
        out.append(f"""<tr id="{typ}-{zone}" data-area="{zone}" data-unit="{typ}" data-country="{cc}" data-name="{esc(name(r,zh))}" data-label="{esc(r['label'])}" data-total="{r['n']}" data-low="{r['low']}" data-mid="{r['mid']}" data-high="{r['high']}"><th scope="row"><a href="{city_link(r,zh)}">{esc(label(r,zh))}</a><small>{NATIONS[cc][zh]}</small></th><td>{UNITS[typ][zh]}</td><td>{r['n']:,}</td><td>{euro(r['low'])}</td><td class="med">{euro(r['mid'])}</td><td>{euro(r['high'])}</td></tr>""")
    return '\n'.join(out)

def examples(rows,zh):
    out=[]
    for typ,cap,count,ads,lower,median,upper in limits(rows):
        out.append(f"""<tr><th scope="row">{UNITS[typ][zh]}<small>{euro(100*cap)}</small></th>
<td>{count}</td><td>{lower}</td><td class="med">{median}</td><td>{upper}</td></tr>""")
    return ''.join(out)

def same_median(rows,zh):
    a,b=(rows['room',zone] for zone in ('madrid','rome'))
    assert a['mid']==b['mid']==69500 and a['high']-b['high']==4500
    return ''.join(f"""<tr><th scope="row"><a href="{city_link(r,zh)}">{esc(name(r,zh))}</a></th>
<td>{r['n']:,}</td><td>{euro(r['low'])}</td><td class="med">{euro(r['mid'])}</td><td>{euro(r['high'])}</td></tr>"""
        for r in (a,b))

def build(rows,zh):
    t=lambda en,cn:cn if zh else en
    lang=t('en','zh-Hans')
    code=t('en','zh')
    prefix=t('','../')
    home=t('../','../../')
    url=canonical(zh)
    atlas=SITE+'/'+code+'/rent-atlas'
    compare=SITE+t('/en','')+'/guides/rent-comparison'
    title=t('Rent budget calculator for 193 European search areas | CatCasa','欧洲租房预算计算器 · 193 个地区的单间、开间与整套租金 | CatCasa')
    desc=t('Subtract bills and setup fees, compare two areas and see where a €700 limit reaches the median room rent. Based on 32,433 long-term ads in seven countries.',
           '扣除账单与开通费，算出每月能付的租金。按房型比较两地挂牌价，查看 700 欧元能否达到单间中位数。数据来自欧洲七国 32,433 条长租广告。')
    place=options([(k,v[zh]) for k,v in NATIONS.items()])
    title_text=t('How far will your rent budget go?', '每月能拿出多少钱付房租？')
    date=t('26 Dec 2026', '2026 年 12 月 26 日')
    csv=prefix+'budget-thresholds.csv'
    org={'@type':'Organization','name':'CatCasa','url':SITE+'/'}
    image=BASE+'compare-'+code+'.png'
    obj={'@context':'https://schema.org','@graph':[
         {'@type':'WebPage','@id':url,'url':url,'name':title,'description':desc,'inLanguage':lang,'image':image,
          'publisher':org,'mainEntity':{'@id':url+'#calculator'},'isBasedOn':SOURCE+'.meta.json',
          'citation':[c[2] for c in CAMPUS]},
         {'@type':'WebApplication','@id':url+'#calculator','url':url,'name':title_text,'inLanguage':lang,
          'applicationCategory':'UtilitiesApplication','operatingSystem':'Any','isAccessibleForFree':True,
          'description':desc,'publisher':org,'featureList':[
          t('Monthly rent after other costs','扣除其他费用后的月租上限'),
          t('Two-area comparison by housing type','同房型两地比较'),
          t('Dated sample sizes and quartiles','有日期的样本量与四分位数')]}]}
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{canonical(False)}">
<link rel="alternate" hreflang="zh-Hans" href="{canonical(True)}">
<link rel="alternate" hreflang="x-default" href="{canonical(False)}">
<link rel="alternate" type="text/csv" href="{BASE}budget-thresholds.csv" title="{t('Five budget scenarios','五档月租上限')}">
<link rel="icon" href="{home}studio-or-room/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}style.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CatCasa Rental Data">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{t('At €700, 115 of 154 rental areas had median room rents at or under budget.','月租上限 700 欧元时，154 个地区中有 115 个的单间挂牌中位数在预算内。')}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json_safe(obj)}</script>
<script defer src="{prefix}app.js?v=rent1"></script>
</head>
<body>
<a href="#calculator" class="skip">{t('Skip to rent comparison','跳到租金对比')}</a>
<header><div class="wrap bar"><a class="wordmark" href="{home}"><img alt="" src="{home}studio-or-room/mark.svg" width="34" height="34">CatCasa <span>{t('Rental data','租金研究')}</span></a>
<nav aria-label="{t('Explore','导航')}">
<a href="#areas">{t('All areas','地区表')}</a>
<a href="#method">{t('Method','统计口径')}</a>
<a class="lang" lang="{t('zh-Hans','en')}" hreflang="{t('zh-Hans','en')}" href="{canonical(not zh)}">{t('中文','English')}</a>
</nav></div></header>
<main id="main">
<section class="wrap start" id="calculator" aria-labelledby="title">
<p class="eyebrow"><span class="signal"></span>{t('European rent calculator','欧洲租房预算计算器')} <span class="slash">/</span> <time datetime="{OBS}">{date} · UTC</time></p>
<h1 id="title">{title_text}</h1>
<p class="intro">{t('Start with your monthly housing budget. Take out bills and spread one-off fees across the months you pay rent. Then compare two areas for the same type of home.',
'先扣掉每月另付的账单，再按计租月数分摊一次性费用。用剩下的钱，比较两个地区同一房型的月租。')}</p>
<noscript><p>{t('The example uses a monthly budget of €800. Read all 265 groups in the table below. Enable JavaScript to change the inputs.','下方示例的月预算为 800 欧元，全部 265 组数据可直接阅读。启用 JavaScript 后可自填金额。')}</p></noscript>
<div class="desk">
<div class="pad">
<div class="pad-head"><h2>{t('Your budget','你的预算')}</h2><button class="reset edit" id="reset" type="button">{t('Reset example','恢复示例')}</button></div>
<fieldset id="costs" class="edit"><legend class="visually">{t('Costs in euros','费用均为欧元')}</legend>
<label class="full">{t('Monthly housing budget','每月住房总预算')}<span class="entry"><span>€</span><input aria-describedby="privacy" inputmode="decimal" id="budget" maxlength="12" value="800" autocomplete="off"></span></label>
<label class="full">{t('Monthly bills paid separately','每月另付的账单')}<span class="entry"><span>€</span><input id="bills" inputmode="decimal" maxlength="12" value="80" autocomplete="off"></span></label>
<label>{t('One-off fees','一次性费用')}<span class="entry"><span>€</span><input id="oneoff" inputmode="decimal" maxlength="12" value="100" autocomplete="off"></span></label>
<label>{t('Billed months','计租月数')}<span class="entry"><input id="months" inputmode="numeric" value="5" maxlength="3" autocomplete="off"></span></label>
</fieldset>
<p class="hint">{t('Leave out refundable deposits. Keep cash available for them when you move in.','可退押金另备，不计入一次性支出。')}</p>
<div id="equation"><p class="cap-label">{t('Monthly rent limit','每月租金上限')}</p><output id="limit" for="budget bills oneoff months">€700</output>
<p id="math">€800 − €80 − (€100 ÷ 5)</p></div>
<p id="error" hidden role="alert"></p>
<p id="search-limit" class="hint" role="status" hidden>{t('The search accepts a monthly limit up to €50,000. You can still compare the historical samples below.','找房支持的月租上限最高为 €50,000，仍可在下方比较历史样本。')}</p>
<p class="privacy" id="privacy">{t('Your bills and fees stay on this device. A search sends the area, housing type and rent limit to CatCasa. Rent examples also use the number of months you enter, up to 12.','账单和一次性费用只在本机计算。打开找房链接会将地区、房型和月租上限传给 CatCasa。试算挂牌租金还会带上你填写的月数，支持 1 至 12 个月。')}</p>
</div>
<div class="comparison">
<div class="toolbar">
<h2>{t('Two places, one limit','两地对比')}</h2>
<label class="edit"><span class="visually">{t('Housing type for both places and the table','两个地区和下表所用的房型')}</span>
<select id="type">{options([(k,v[zh]) for k,v in UNITS.items()])}</select></label></div>
<div class="selectors edit">
<label>{t('Area A','地区 A')}<select id="a"></select></label>
<label>{t('Area B','地区 B')}<select id="b"></select></label></div>
<div class="presets edit"><span>{t('Try','试算')}</span>
<button type="button" data-preset="room/madrid/rome">{t('Rooms · Madrid and Rome','单间 · 马德里和罗马')}</button>
<button type="button" data-preset="studio/porto/lisbon">{t('Studios · Porto and Lisbon','开间 · 波尔图和里斯本')}</button>
<button type="button" data-preset="apartment/graz/vienna">{t('Apartments · Graz and Vienna','整套 · 格拉茨和维也纳')}</button>
</div>
<div id="comparison">
<p class="key"><span><i></i>{t('Middle 50%','中间 50%')}</span><span><em></em>{t('Median','中位数')}</span><span><b></b>{t('Your limit','租金上限')}</span><span id="scale">€0–€1,000</span></p>
{initial_panel(rows['room','milan'],'a',zh)}
{initial_panel(rows['room','madrid'],'b',zh)}
<p class="summary" id="gap" role="status">{t('The median room rent in Milan was €40 higher per month than in Madrid. Over five months, that is €200.','米兰的单间月租中位数比马德里高 40 欧元。五个月相差 200 欧元。')}</p>
<p class="hint">{t('Monthly asking rents on 26 December 2026. Dates, bills and current availability vary.','数据为 2026 年 12 月 26 日的挂牌月租。可租日期、所含费用和当前房态请另行确认。')}</p>
</div>
<p hidden id="stale">{t('Enter valid costs to compare the two areas.','请检查金额与计租月数，随后可查看两地对比。')}</p>
</div>
</div>
</section>

<section class="wide" id="areas"><div class="wrap">
<div class="section-head"><div><p class="eyebrow">{t('Seven countries · 193 area filters','七个国家 · 193 个地区筛选项')}</p>
<h2>{t('Where does the budget reach?','预算能覆盖哪些地区？')}</h2></div>
<a class="read" href="#method">{t('How to read the figures','怎么看这些数字')} ↓</a></div>
<p class="intro" id="area-intro">{t('An area can cover a city, a suburb or another search label. Some overlap. Each row is one area and one housing type.',
'地区可能是一座城市、近郊市镇或其他找房范围，彼此可能重叠。每行展示一个地区的一种房型。')}</p>
<fieldset class="filters edit">
<legend class="visually">{t('Filter the dated table','筛选历史样本')}</legend>
<label>{t('Housing type','房型')}<select id="table-type">{options([(k,v[zh]) for k,v in UNITS.items()])}</select></label>
<label>{t('Country','国家')}<select id="country"><option value="">{t('All countries','全部国家')}</option>{place}</select></label>
<label>{t('Sample size','样本量')}<select id="sample">{options([(n,t(f'{n} or more ads',f'至少 {n} 条')) for n in (10,30,100)])}</select></label>
<label>{t('Find an area','查找地区')}<input type="search" id="search" placeholder="{t('City or area','城市或地区')}" autocomplete="off" maxlength="70"></label>
</fieldset>
<div id="scope">
<p id="stat" class="edit" role="status"></p>
<div class="range-key edit" aria-hidden="true" id="segments"><span></span><span></span><span></span></div>
<div id="budget-key" class="edit"><span></span><span></span><span></span></div>
</div>
<div class="table-tools edit">
<label>{t('Show','展示')}<select id="coverage">
<option value="all">{t('All samples','所有样本')}</option>
<option value="median">{t('Median within limit','中位数在预算内')}</option>
<option value="lower">{t('Only P25 within limit','仅 P25 在预算内')}</option>
<option value="out">{t('P25 above limit','P25 高于预算')}</option>
</select></label>
<label>{t('Order by','排序')}<select id="sort">
<option value="area">{t('Area name','地名')}</option>
<option value="cheap">{t('Lowest median','中位数从低到高')}</option>
<option value="sample">{t('Largest sample','样本从多到少')}</option>
</select></label>
<label class="check"><input id="all-rows" type="checkbox">{t('Show all rows','显示全部匹配行')}</label>
<button class="clear" id="clear" type="button">{t('Clear table filters','重置表格筛选')}</button></div>
<p class="hint">{t('Open the area name for the corresponding CatCasa page. Compare Barcelona and Barcellona separately. The same applies to Alicante, Alacant and Alicante (Alacant). Their samples may overlap.','点击地名可查看对应的 CatCasa 地区页。Barcelona 与 Barcellona，以及 Alicante、Alacant 和 Alicante (Alacant) 都请分开查看，避免叠加样本。')}</p>
<div class="scroll" tabindex="0" role="region" aria-labelledby="caption">
<table id="data"><caption id="caption">{t('Monthly asking rent in euros · 265 area and housing groups','欧元挂牌月租 · 265 个地区与房型组合')}</caption>
<thead><tr><th scope="col">{t('Area','地区')}</th><th scope="col">{t('Type','房型')}</th>
<th scope="col">{t('Ads','挂牌数')}</th><th scope="col">P25</th><th scope="col">{t('Median','中位数')}</th><th scope="col">P75</th>
</tr></thead>
<tbody>{raw_table(rows,zh)}</tbody></table>
</div>
<p id="empty" hidden></p>
<div class="paging edit"><button type="button" id="prev">{t('← Previous','← 上一页')}</button>
<output id="paging"></output><button type="button" id="next">{t('Next →','下一页 →')}</button></div>
<small class="hint">{t('Austria has no private-room group with ten eligible ads here. Switch to studios or apartments for Austrian samples. A missing row gives no information about availability.',
'这份样本中，奥地利没有达到 10 条门槛的独用卧室组。切换至开间或整套可查看奥地利样本。缺少数据无法说明当地是否有房。')}</small>
</div></section>
<section class="wrap notes" id="five-limits">
<p class="eyebrow">{t('Fixed comparisons · 26 Dec 2026','固定对照 · 2026 年 12 月 26 日')}</p>
<h2>{t('What can €700 a month cover?','月租 700 欧元能覆盖多少地区？')}</h2>
<div class="columns">
<div><p class="fact">{t('At €700, <strong>115 of 154</strong> search areas had a private-room median at or below the limit. In five more, the lower quartile was within reach but the median was higher.',
'月租上限为 700 欧元时，<strong>154 个地区中有 115 个</strong>的单间中位数在预算内。另有 5 个地区的下四分位数在预算内，中位数则超过上限。')}</p>
<p>{t('At €600, the same test gave 97 areas. Increasing the limit by €100 added 18 area filters. Check current ads before choosing where to live.',
'按同一标准，600 欧元时为 97 个地区。上限增加 100 欧元，多了 18 个地区可查。确定住处前仍需核对当前的房源。')}</p>
<p><a href="#madrid-rome">{t('Compare Madrid and Rome','马德里与罗马对照')} ↓</a></p>
<p><a href="{csv}" download>{t('Download the five examples','下载五组对照数据')} · CSV ↓</a></p></div>
<div><div class="scroll" tabindex="0" role="region" aria-labelledby="example-caption">
<table class="compact"><caption id="example-caption">{t('Area filters at or below each monthly limit','各月租上限内的地区筛选项数')}</caption>
<thead><tr><th scope="col">{t('Type / limit','房型 / 上限')}</th><th scope="col">{t('Total','全部')}</th><th scope="col">P25</th>
<th scope="col">{t('Median','中位数')}</th><th scope="col">P75</th></tr></thead>
<tbody>{examples(rows,zh)}</tbody></table></div>
<p class="hint">{t('Each column counts area filters. Read one column at a time. An area can qualify at all three thresholds.','每列分别统计满足条件的地区数，三列会有重叠，同一地区可以同时满足三个条件。')}</p></div>
</div></section>
<section class="wrap notes" id="madrid-rome">
<p class="eyebrow">{t('Private rooms · Madrid and Rome','独用卧室 · 马德里与罗马')}</p>
<h2>{t('Same median, different price ranges','中位数相同，价格区间有何不同？')}</h2>
<div class="columns">
<div><p>{t('On 26 December, the median advertised room rent was €695 a month in both searches. The upper quartile was €45 higher in Madrid. Check whether bills are included before choosing a room at the top of either range.',
'12 月 26 日，两个地区的单间挂牌月租中位数均为 695 欧元，马德里的上四分位数比罗马高 45 欧元。如果看中的房间靠近区间上端，请先问清房租里含哪些账单。')}</p>
<p>{t('The groups are different sizes. Their ad counts cannot establish which city has more homes to rent.',
'两组样本量不同，无法据此判断哪座城市的实际可租住房更多。')}</p>
<p><a href="#calculator">{t('Return to the two-area calculator','返回两地比较工具')} ↑</a></p>
</div>
<div class="scroll" tabindex="0" role="region" aria-labelledby="pair-caption">
<table class="compact"><caption id="pair-caption">{t('Private-room asking rents per month · 26 Dec 2026','单间挂牌月租 · 2026 年 12 月 26 日')}</caption>
<thead><tr><th scope="col">{t('Area','地区')}</th><th scope="col">{t('Ads','挂牌数')}</th><th scope="col">P25</th><th scope="col">{t('Median','中位数')}</th><th scope="col">P75</th></tr></thead>
<tbody>{same_median(rows,zh)}</tbody></table></div>
</div></section>
<section class="wrap notes" id="student-housing">
<p class="eyebrow">{t('Before you sign','签约前核对')}</p>
<h2>{t('Four questions to take to campus','四所大学，四个预算问题')}</h2>
<p class="intro">{t('The figures below describe CatCasa room ads in the area. The universities explain their own policies and costs separately.','金额来自 CatCasa 当地单间挂牌样本。学校的具体收费和资格要求请看各校原文。')}</p>
{lessons(rows,zh)}
</section>

<section class="wrap notes" id="method">
<p class="eyebrow">{t('Data and limits','样本与限制')}</p>
<h2>{t('How to read the comparison','如何读懂这份对照')}</h2>
<div class="columns">
<div><h3>{t('What the sample covers','哪些挂牌进入了样本')}</h3>
<p>{t('On 26 December 2026 at 14:03 UTC, CatCasa’s published euro groups included 32,433 long-term ads in Austria, Belgium, France, Germany, Italy, Portugal and Spain. The 193 search areas contributed 265 groups with at least ten distinct ad IDs each. Multiple ads can describe the same home.',
'截至 2026 年 12 月 26 日 14:03 UTC，CatCasa 发布的欧元分组共纳入法国、德国、意大利、西班牙、葡萄牙、比利时和奥地利的 32,433 条长租挂牌。193 个地区构成 265 个可比组，每组至少 10 个不同广告编号。同一住房可能有多条广告。')}</p>
<p>{t('A private room may share a kitchen or bathroom. Studios are separate from apartments with at least one bedroom. Apartment figures cover the whole unit. They combine one-bedroom and larger homes.',
'单间为独用卧室，厨卫可能共用。开间独立统计。整套组包含一居室和多居室，租金按整套计算。')}</p>
<p>{t('Sample sizes are 21,239 private-room ads, 2,270 studio ads and 8,924 apartment ads. These are asking prices. Lease dates, furnishing, fees and current inventory vary.',
'样本含 21,239 条单间、2,270 条开间和 8,924 条整套广告。金额均为挂牌价，租期、配套、额外费用和当前供应会变化。')}</p>
</div>
<div><h3>{t('How the numbers are calculated','数字怎么算')}</h3>
<p>{t('Each month you can spend the budget minus separate bills and one share of the one-off fees. The search limit rounds down to a cent. It averages costs across months. If fees are due on day one you still need cash upfront.',
'月租上限等于月预算减去另付账单，再减去一次性费用除以计租月数，结果向下取到欧分。这里按月分摊。如果第一天就要付清，仍须备足现金。')}</p>
<p>{t('P25, the median and P75 mark the 25th, 50th and 75th percentiles. For n prices in ascending order, interpolate at (n − 1) × p, starting at position zero. Equal prices count as within the limit. Quartiles alone cannot tell you how many homes you could rent today.',
'P25、中位数和 P75 分别是第 25、50 和 75 百分位。将 n 条报价从低到高排序，从 0 开始，在 (n − 1) × p 的位置线性插值。与预算相等也计入。分位数无法推算今天能租到几套房。')}</p>
<p><a href="{atlas}#method">{t('Full Atlas method','完整统计口径')}</a> · <a href="{SOURCE}.csv">{t('Source data','源数据')} CSV</a> · <a href="{SOURCE}.meta.json">{t('Field definitions','字段说明')} JSON</a></p>
</div></div>
<p class="cite">{t('Suggested citation','引用方式')} · CatCasa, <cite>{esc(title_text)}</cite>, <time datetime="{OBS}">{date}</time>. <a href="{url}">{t('Permanent page','页面链接')}</a></p>
</section>
</main>
<footer><div class="wrap"><a class="wordmark" href="{home}">CatCasa</a>
<a href="{compare}">{t('Compare two offers','核算两份报价')}</a>
<a href="{atlas}/japan">{t('Tokyo rents in yen','东京日元样本')}</a>
<a href="{home}studio-or-room/" hreflang="en">{t('Room or studio?','单间和开间比较（英文）')}</a>
<a href="https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/rent_fit">{t('Reproduce the figures','复算方法')}</a>
</div></footer>
</body></html>
"""

def publish():
    rows=read()
    for zh in (False, True):
        directory=OUT/'zh' if zh else OUT
        directory.mkdir(parents=True,exist_ok=True)
        (directory/'index.html').write_text(build(rows,zh),encoding='utf8')
    (OUT/'budget-thresholds.csv').write_text(csv_export(rows),encoding='utf8')
    return [canonical(False),canonical(True)]

if __name__=='__main__':
    print(*publish(),sep='\n')
