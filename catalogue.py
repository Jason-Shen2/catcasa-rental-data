"""Generate a crawler-readable reading list. Filters only narrow existing links."""
import json
from html import escape as esc
from pathlib import Path
from subscriptions.atom import chooser as feed_chooser

ROOT = Path(__file__).resolve().parent
PLACES = {
    "berlin":"Berlin", "bologna":"Bologna", "florence":"Florence", "gaeta":"Gaeta",
    "lisbon":"Lisbon", "madrid":"Madrid", "milan":"Milan", "montesilvano":"Montesilvano",
    "ostuni":"Ostuni", "padua":"Padua", "paris":"Paris", "pescara":"Pescara", "porto":"Porto",
    "rome":"Rome", "tokyo":"Tokyo", "turin":"Turin", "valencia":"Valencia", "vimodrone":"Vimodrone", "alghero":"Alghero",
}
NAMES = {"en":"English","it":"Italiano","zh":"中文","fr":"Français","es":"Español",
         "pt":"Português","ja":"日本語","de":"Deutsch"}
CITIES = {
    "milan-naba-ied-sciesa":"milan",
    "vimodrone-milano-m2":"milan vimodrone",
    "milan-campus-budgets":"milan",
    "paris-studio-cinq-mois":"paris",
    "madrid-roma":"madrid rome", "polimi-bovisa-leonardo":"milan", "tokyo-room-budget":"tokyo",
    "porto-lisboa":"porto lisbon", "milan-metro-overlap":"milan", "berlin-warmmiete":"berlin",
    "milan-design-rooms":"milan", "paris-petit-echantillon":"paris",
    "italy-flatmates":"turin bologna florence", "florence-padua-rome":"florence padua rome",
    "porto-studio":"porto", "bocconi-budget":"milan", "milan-line-coverage":"milan",
    "bicocca-linee":"milan", "valencia-habitaciones":"valencia madrid",
    "city-weights":"porto lisbon padua milan rome florence madrid",
    "milan-campus-coverage":"milan", "bovisa-villa-simonetta":"milan", "bocconi-naba":"milan",
    "milan-trois-ecoles":"milan", "ostuni-affitto-annuale":"ostuni",
    "bocconi-room-walking-time":"milan", "bicocca-stanza-u1-u16":"milan",
    "valencia-affitto-maggio":"valencia", "montesilvano-pescara-ultima-v1":"montesilvano pescara",
    "milan-room-comparison-calculator":"milan", "ostuni-appartamenti-famiglie":"ostuni",
    "milan-campus-after-metro":"milan", "ostuni-villanova-autobus-famiglie":"ostuni",
}
LOCAL = {
    "milan-naba-ied-sciesa":"sciesa",
    "vimodrone-milano-m2":"vimodrone",
    "milan-campus-budgets":"milan_limits",
    "paris-studio-cinq-mois":"paris_budget",
    "paris-petit-echantillon":"paris_access", "ostuni-affitto-annuale":"ostuni",
    "valencia-affitto-maggio":"valencia", "montesilvano-pescara-ultima-v1":"v1",
    "milan-room-comparison-calculator":"cash", "ostuni-appartamenti-famiglie":"family",
    "milan-campus-after-metro":"cross", "ostuni-villanova-autobus-famiglie":"bus",
}
# Each entry is one resource, even if it has several language versions.
OTHER = [
    ("Italy · Nightly rates","gaeta montesilvano ostuni",
     "Which offer costs less if a seven-night trip moves by one day?",
     "Change arrival and departure across two nightly rates. Count cleaning once and compare three arrival dates.",
     {"en":"notti/en.html","it":"notti/"}),
    ("Student rent · Four decisions","alghero lisbon tokyo florence madrid milan padua porto rome valencia",
     "Four student budgets for exam dates, rent shares, bills and fees",
     "Try four student budgets, including the number of room ads within reach after bills in eight cities.",
     {"en":"rent-decisions/","it":"rent-decisions/it.html#alghero","pt":"rent-decisions/pt.html#lisboa","zh":"rent-decisions/zh.html#bills","ja":"rent-decisions/ja.html#tokyo"}),
    ("Milan · Metro","milan","How does a second metro line change the shortlist?",
     "Check all 31 combinations of the five Milan lines. Set a ceiling for the rent and count each ad once.",
     {"en":"metro/","it":"metro/it.html","zh":"metro/zh.html"}),
    ("Milan · Walking time","milan","A 20-minute walk to Polimi?",
     "Explore four campus addresses. Compare the walk from five stations or check the listings that fit a time limit.",
     {"en":"polimi-walk/","it":"polimi-walk/it.html","zh":"polimi-walk/zh.html"}),
    ("Milan · Map","milan","Where do searches around two campuses overlap?",
     "Choose two of 13 Milan campuses on the map and count shared listings at different rent ceilings.",
     {"en":"milan-campus-map.html"}),
    ("Student budget","","How much rent can you afford for one term?",
     "Calculate a monthly rent limit in six languages. The English workbook also compares two rooms over five months.",
     {"en":"workbook.html#rent-limit","zh":"workbook.html#rent-limit-zh","it":"workbook.html#rent-limit-it",
      "fr":"workbook.html#rent-limit-fr","pt":"workbook.html#rent-limit-pt","es":"workbook.html#rent-limit-es"}),
    ("Lisbon · Metro","lisbon","Can one room work for two study locations in Lisbon?",
     "Choose two destinations from a list of ten and compare Metro access across four lines.",
     {"en":"lisboa/en.html","pt":"lisboa/","it":"lisboa/it.html","zh":"lisboa/zh.html"}),
    ("Tokyo · Move-in costs","tokyo","Can ¥80,000 a month cover a five-month stay?",
     "Set aside move-in and move-out charges before deciding which monthly rents you can afford.",
     {"en":"tokyo-stay/","ja":"tokyo-stay/ja.html","zh":"tokyo-stay/zh.html","it":"tokyo-stay/it.html"}),
    ("Tokyo · Station walks","tokyo","Which Tokyo rooms fit ¥65,000 after listed fees?",
     "Compare walking times to stations and apartment costs across 21 wards and cities.",
     {"en":"tokyo/","ja":"tokyo/ja.html","zh":"tokyo/zh.html"}),
    ("Gaeta · Summer","gaeta","What does a summer rental in Gaeta cost by month?",
     "Shift a three-month stay or enter a separate quote to compare the cost of different dates.",
     {"en":"gaeta/en.html","it":"gaeta/","zh":"gaeta/zh.html"}),
]
SUMMARY = {
    "notti/en.html":{"it":"Sposta le date tra giugno e luglio. Confronta due tariffe a notte e aggiungi le pulizie una volta sola."},
    "rent-decisions/":{"it":"Confronta una proroga a luglio, le quote dei coinquilini, le bollette in otto città e le spese fisse.",
    "pt":"Divida uma renda entre duas pessoas e compare despesas, prazos e custos de uma estadia em julho.",
    "zh":"计算七月续租上限、两人合租分摊、八城账单预算和东京租期差价。",
    "ja":"7月の延長料、2人の家賃分担、8都市の光熱費、東京での契約期間を比べる。"},
    "metro/":{"it":"Confronta le 31 combinazioni delle linee di Milano con un limite di affitto e conta ogni annuncio una volta.","zh":"对比米兰地铁的 31 种组合，按租金上限查看去重后的挂牌数。"},
    "polimi-walk/":{"it":"Scegli tra quattro indirizzi e controlla il tragitto da cinque stazioni o dagli alloggi.","zh":"选定校区的具体地址，再从五座车站或各个房源比较步行时间。"},
    "lisboa/en.html":{"pt":"Escolhe dois de dez destinos e compara os percursos nas quatro linhas de metro.","it":"Scegli due mete fra dieci e confronta i collegamenti sulle quattro linee della metro.","zh":"在十个地点中选两处，比较四条地铁线的通勤选择。"},
    "tokyo-stay/":{"ja":"入居時と退去時の費用を先に確保してから、月々の家賃の上限を確認。","it":"Sottrai i costi di ingresso e di uscita per trovare il canone mensile sostenibile.","zh":"先扣除入住和退房费用，再算每个月可以用来付房租的钱。"},
    "tokyo/":{"ja":"21の区と市で駅までの徒歩時間と毎月の費用を比較。","zh":"比较 21 个区市的房源费用和步行到车站的时间。"},
    "gaeta/en.html":{"it":"Sposta la data di arrivo di un soggiorno di tre mesi o confronta un altro preventivo.","zh":"把三个月的行程前后挪动，或另填一份报价进行对比。"},
    "workbook.html#rent-limit":{"it":"Scegli la durata e sottrai le spese fisse. Il foglio in inglese confronta anche due stanze.","fr":"Fixez la durée et retirez les frais fixes. Le carnet en anglais compare aussi deux chambres.","es":"Elige la duración y resta los gastos fijos. El cuaderno en inglés permite comparar dos habitaciones.","pt":"Escolhe a duração e retira os custos fixos. O caderno em inglês também compara dois quartos.","zh":"按住宿时长和固定费用估算月租上限。英文工作簿还可比较两间房。"},
}
# Short labels for the dedicated tools. A language link goes directly to that edition.
TITLES = {
    "notti/en.html":{"it":"Sette notti tra giugno e luglio. Se cambi le date, quale preventivo conviene?"},
    "rent-decisions/":{"it":"Quattro calcoli per affitto, proroga, bollette e spese fisse",
    "pt":"Quatro contas para dividir a renda e comparar prazos e despesas",
    "zh":"学生租房的四笔账怎么算？",
    "ja":"初期費用と家賃の分担など、部屋探しで使える4つの計算"},
    "metro/":{"it":"Su quale linea cercare ancora?", "zh":"米兰五条地铁线，下一条搜哪里？"},
    "polimi-walk/":{"it":"Al Polimi a piedi in 20 minuti?", "zh":"步行 20 分钟能到米兰理工大学吗？"},
    "lisboa/en.html":{"pt":"Um quarto para estudar em dois locais de Lisboa", "it":"Una stanza per due sedi a Lisbona", "zh":"在里斯本找一间兼顾两处校址的房"},
    "tokyo-stay/":{"ja":"東京に5か月、月8万円で暮らせる？","it":"Cinque mesi a Tokyo con 80.000 yen al mese","zh":"在东京住五个月，每月 8 万日元够吗？"},
    "tokyo/":{"ja":"東京で月6万5千円に収まる個室は？","zh":"东京租单间，每月 6.5 万日元够吗？"},
    "gaeta/en.html":{"it":"Quanto costa un affitto a Gaeta mese per mese?","zh":"加埃塔夏季租三个月，哪几个月划算？"},
    "workbook.html#rent-limit":{"it":"Qual è il canone massimo per un semestre?", "fr":"Quel loyer prévoir pour un semestre ?",
        "es":"¿Cuánto se puede pagar de alquiler por un semestre?", "pt":"Quanto se pode pagar de renda por um semestre?", "zh":"交换一学期，每月房租上限是多少？"},
}


def lang(k):
    return "zh-Hans" if k == "zh" else k


TOPICS = {
    "milan-naba-ied-sciesa": {
        "zh":"米兰 · NABA 与 IED Sciesa", "it":"Milano · NABA e IED Sciesa", "en":"Milan · NABA and IED Sciesa"
    },
    "vimodrone-milano-m2": {
        "it":"Vimodrone · Milano e la M2", "en":"Vimodrone · Milan and the M2", "zh":"Vimodrone · 米兰 M2 沿线"
    },
    "milan-room-comparison-calculator": {
        "en": "Milan · Deposit and commute",
        "it": "Milano · Deposito e tragitto",
        "zh": "米兰 · 押金与通勤",
        "fr": "Milan · Dépôt et trajet"
    },
    "milan-campus-after-metro": {
        "en": "Milan · Metro and campus",
        "it": "Milano · Metro e atenei",
        "zh": "米兰 · 地铁与校区"
    },
    "milan-campus-budgets": {
        "zh":"米兰 · 两个校区的房租预算", "it":"Milano · Affitto vicino a due sedi", "en":"Milan · Two campus budgets"
    },
    "paris-studio-cinq-mois": {
        "fr":"Paris · Dépôt et premier loyer", "en":"Paris · Deposit and first rent", "zh":"巴黎 · 押金与首月房租"
    },
    "paris-petit-echantillon": {
        "fr": "Paris · Jussieu et le métro",
        "en": "Paris · Jussieu and the metro",
        "zh": "巴黎 · Jussieu 校区与地铁"
    },
    "ostuni-villanova-autobus-famiglie": {
        "it": "Ostuni · Bus per Villanova",
        "en": "Ostuni · Bus to Villanova",
        "zh": "奥斯图尼 · 海湾公交"
    },
    "ostuni-appartamenti-famiglie": {
        "it": "Ostuni · Parcheggio",
        "en": "Ostuni · Parking",
        "zh": "奥斯图尼 · 停车与午休"
    }
}

def card(place, cities, editions, direct=None):
    places = TOPICS.get((direct or "").removesuffix(".html"), {})
    primary = next(iter(editions))
    href, title, intro = editions[primary]
    choices = []
    for key,(link,heading,description) in editions.items():
        code = lang(key)
        choices.append(f'<a href="{esc(link)}" lang="{code}" hreflang="{code}" data-code="{key}" '
                       f'data-place="{esc(places.get(key, place))}" data-title="{esc(heading)}" data-summary="{esc(description)}">{NAMES[key]}</a>')
    assert all(x in PLACES for x in cities.split())
    return f"""<li data-cities="{cities}" data-langs="{' '.join(editions)}">
<small><span>{esc(places.get(primary,place))}</span></small>
<h3 lang="{lang(primary)}"><a href="{esc(direct or href)}">{esc(title)}</a></h3>
<p lang="{lang(primary)}">{esc(intro)}</p>
<div class="rd-editions">{''.join(choices)}</div></li>"""


def study(n):
    slug = n["slug"]
    first = n["lang"].split("-")[0]
    file = slug + ".html"
    editions = {first:(file, n["title"], n["intro"])}
    if slug in LOCAL:
        key = LOCAL[slug]
        copies = json.loads((ROOT / (key+"_copy.json")).read_text(encoding="utf-8"))
        for lang_key, t in copies.items():
            fragment = ("metro" if lang_key=="fr" else "metro-"+lang_key) if key=="paris_access" else lang_key
            if lang_key == first:
                editions[first] = (file + "#" + fragment, n["title"], n["intro"])
            else:
                editions[lang_key] = (file + "#" + fragment, t.get("title") or t.get("heading"),
                                      t.get("intro") or t.get("blurb"))
    return card(n["place"], CITIES[slug], editions, file)


def tool(row):
    location, cities, title, intro, links = row
    variants = TITLES.get(links["en"], {})
    editions = {key:(url, title if key=="en" else variants[key], intro if key=='en' else SUMMARY[links['en']][key]) for key,url in links.items()}
    return card(location, cities, editions)


def catalogue(notes):
    missing = {n["slug"] for n in notes} - set(CITIES)
    if missing:
        raise ValueError("Add the cities for these studies: " + ", ".join(sorted(missing)))
    # Put the most frequently requested calculations within one click of the top.
    priority = ["milan-campus-budgets", "milan-campus-after-metro", "milan-room-comparison-calculator",
                "ostuni-villanova-autobus-famiglie","paris-studio-cinq-mois","ostuni-appartamenti-famiglie"]
    index = {v["slug"]: v for v in notes}
    first = [study(index[k]) for k in priority]
    other_notes = [study(n) for n in reversed(notes) if n["slug"] not in priority]
    items = first + [tool(n) for n in OTHER] + other_notes
    assert len(items) == len(notes) + len(OTHER)
    options = lambda values: "".join(f'<option value="{k}">{esc(v)}</option>' for k,v in values.items())
    return f"""<section id="studies" class="block rd">
<div class="rd-label"><h2>Studies and tools</h2><a href="studies.xml">Subscribe via Atom</a></div>
<p>Explore {len(notes)} studies and {len(OTHER)} calculators, maps and worksheets. Choose a city or language to narrow the list. Each language link opens that edition.</p>
{feed_chooser()}
<div id="rd-filters" hidden>
<label><span id="rd-city-label">City</span><select id="rd-city"><option value="">All cities</option>{options(PLACES)}</select></label>
<label><span id="rd-lang-label">Language</span><select id="rd-lang"><option value="">All languages</option>{options(NAMES)}</select></label>
<label><span id="rd-search-label">Search this collection</span><input type="search" autocomplete="off" id="rd-keywords" placeholder="Bocconi, Jussieu, deposit…"></label>
<button type="button" id="rd-clear">Clear filters</button>
</div>
<div class="rd-status" hidden><span role="status" aria-live="polite" id="rd-count"></span>
<details id="rd-share" hidden><summary id="rd-link">Link to this selection</summary>
<input type="text" id="rd-url" aria-labelledby="rd-link" autocomplete="off" readonly></details></div>
<p id="rd-empty" hidden>No matches. Try another term or change the city or language.</p>
<ul id="rd-list" class="articles" data-studies="{len(notes)}" data-tools="{len(OTHER)}">{''.join(items)}</ul>
</section>"""
