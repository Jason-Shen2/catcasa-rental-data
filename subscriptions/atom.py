"""One Atom feed per language, retaining the original publication record."""
from copy import deepcopy
from datetime import datetime
from html import escape
from xml.etree import ElementTree as ET
import hashlib
import json
import re
from pathlib import Path

from library.model import DOCS, SITE, EDITIONS, canonical, language

LANG = '{http://www.w3.org/XML/1998/namespace}lang'
NS = 'http://www.w3.org/2005/Atom'
ATOM = '{'+NS+'}'
XML = 'application/atom+xml'
ET.register_namespace('', NS)

# Do not syndicate the two older supplier quotations under review.
# Reviewed 1 Jan 2027. Both former quotation pages now use original illustrative cases.
HOLD = set()
# Title, housing category, budget, transport, dates and market data.
TERMS = {
    'en': ('Student housing and rental data', 'Housing', 'Budgeting', 'Public transport', 'Academic calendars', 'Rental data'),
    'zh': ('留学生租房与租金数据', '住房', '租房预算', '公共交通', '校历', '租金数据'),
    'zh-hant': ('留學生租屋與租金資料', '住宅', '租屋預算', '大眾運輸', '行事曆', '租金資料'),
    'it': ('Alloggi per studenti e dati sugli affitti', 'Abitare', 'Bilancio personale', 'Trasporti pubblici', 'Calendari accademici', 'Dati sugli affitti'),
    'fr': ('Logement étudiant et données sur les loyers', 'Logement', 'Budget', 'Transports en commun', 'Calendriers universitaires', 'Données sur les loyers'),
    'es': ('Alojamiento para estudiantes y datos de alquiler', 'Vivienda', 'Presupuesto', 'Transporte público', 'Calendarios académicos', 'Datos de alquiler'),
    'pt': ('Alojamento para estudantes e dados sobre rendas', 'Habitação', 'Orçamento', 'Transportes públicos', 'Calendários académicos', 'Dados sobre rendas'),
    'de': ('Studentisches Wohnen und Mietdaten', 'Wohnen', 'Budgetplanung', 'Nahverkehr', 'Semestertermine', 'Mietdaten'),
    'ja': ('学生の部屋探しと家賃データ', '住まい', '家計管理', '公共交通', '学年暦', '家賃データ'),
    'nl': ('Studentenhuisvesting en huurprijzen', 'Wonen', 'Budgetteren', 'Openbaar vervoer', 'Academische kalenders', 'Huurprijzen'),
    'ko': ('유학생 주거 정보와 임대료 자료', '주거', '예산 관리', '대중교통', '학사 일정', '임대료 자료'),
    'id': ('Hunian mahasiswa dan data biaya sewa', 'Hunian', 'Anggaran', 'Transportasi umum', 'Kalender akademik', 'Data biaya sewa'),
}
SUBTITLES = {
    "en": "What does a room cost for a semester? Compare advertised rents, minimum stays and the extra nights you may need if your lease ends before exams.",
    "it": "Cerchi una stanza a Milano con 650 € al mese? Confronta gli annunci lungo le cinque linee della metro. Per un semestre in Europa, verifica anche la durata minima e calcola le spese.",
    "zh": "在米兰或东京租房，多查一条地铁线能找到多少新挂牌？按月租上限比较搜索结果，另有欧洲留学最短租期、押金和考期住宿费试算。",
    "zh-hant": "交換一學期，租約能涵蓋最後一場考試嗎？比較各地的開價與最短租期，試算延住費用，並以港幣比較東京和米蘭的租金。",
    "fr": "Un bail qui se termine avant les examens peut coûter quelques nuits de plus. Comparez les loyers affichés, la durée minimale et le budget à prévoir pour le semestre.",
    "es": "¿Te alcanza la beca para alquilar una habitación todo el semestre? Compara los precios de los anuncios, la estancia mínima y el coste de quedarte hasta el último examen.",
    "pt": "Quanto custa arrendar um quarto até ao último exame? Compare as rendas anunciadas, a duração mínima do contrato e as despesas que a bolsa pode não cobrir.",
    "de": "Wie viel kostet ein Zimmer für ein Semester? Vergleiche Angebotsmieten, Mindestmietzeiten und die Kosten für zusätzliche Nächte bis zur letzten Prüfung.",
    "ja": "東京で部屋を探すとき、沿線を変えると候補はどれだけ増える？ 募集家賃や初期費用を比べ、欧州への留学では最低入居期間と試験日程も確認できます。",
    "nl": "Past een kamer binnen je Erasmusbudget? Vergelijk de gevraagde huur, de minimale huurperiode en de kosten van extra nachten tot je laatste tentamen.",
    "ko": "교환학생으로 한 학기를 보내려면 월세가 얼마나 들까요? 베를린과 뮌헨의 방값을 원화로 비교하고 최소 임대 기간과 시험 전까지 더 머물 비용을 계산해 보세요.",
    "id": "Berapa biaya sewa kamar selama satu semester? Bandingkan harga sewa di Paris dan Lyon dalam rupiah, cek masa sewa minimum dan hitung biaya menginap hingga ujian terakhir."
}
KINDS = {
    'metro':3, 'minimum-stay':2, 'exam-rent':4, 'semester-gaps':5, 'campus-lines':3, 'tokyo-lines':3,
    'budget-steps':2, 'waseda-exchange':2, 'room-board':2, 'lower-rent':2, 'lease-dates':5, 'rent-deposit':2, 'term-budget':2, 'erasmus-rent':2, 'rent-fit':2,
    'studio-or-room':2, 'mietvergleich':2, 'rent-library':5, 'italy-stays':5,
}
TO_TAG = {language(k):k for k in EDITIONS}
TO_TAG['pt'] = 'pt'
# These translations are in the combined feed until a dedicated subscription exists.
COMBINED_ONLY = {'japan-rent/'+k+'/':k for k in ('vi','ne','hi','my','si','ta')}

COMBINED_ONLY.update({'first-pay/'+k+'/':k for k in ('fa','ar','tr','vi')})

def slots(entry):
    """Read the permanent ID. Never derive a new article URL from a feed title."""
    url = entry.findtext(ATOM+'id', '')
    if not url.startswith(SITE):
        raise ValueError('Unexpected host or base path')
    part = url[len(SITE):]
    if not re.fullmatch(r'[a-z0-9-]+(?:/[a-z0-9-]+)*(?:\.html|/)', part):
        raise ValueError('Unrecognized path')
    stamp = entry.findtext(ATOM+'updated')
    first = entry.findtext(ATOM+'published')
    if not (url == entry.find(ATOM+'link').attrib['href'] and
            datetime.fromisoformat(first.replace('Z','+00:00')) <= datetime.fromisoformat(stamp.replace('Z','+00:00'))):
        raise ValueError('Article date or address mismatch')
    lang = entry.attrib[LANG]
    if part in COMBINED_ONLY:
        if lang != COMBINED_ONLY[part]:
            raise ValueError('Translation path does not match the feed language')
        return lang, part, stamp
    return TO_TAG[lang], part, stamp

def shorten(part, tag, original, items):
    note = items.get(part)
    if not note:
        if len(original) > 380:
            raise ValueError('Add a short abstract for '+part)
        return original
    if note['language'] != tag or note['source'] != hashlib.sha256(original.encode()).hexdigest():
        raise ValueError('Review the source and abstract of '+part)
    summary = note['summary']
    if not 30 <= len(summary) <= 340:
        raise ValueError('Check the abstract length of '+part)
    return summary

def abstracts():
    return json.loads(Path(__file__).with_name('abstracts.json').read_bytes())

def articles():
    source = ET.parse(DOCS/'studies.xml').getroot()
    notes = abstracts()
    seen = set()
    sets = {k:[] for k in EDITIONS}
    for entry in source.findall(ATOM+'entry'):
        tag, part, updated = slots(entry)
        if part in seen:
            raise ValueError('Duplicate article ID')
        seen.add(part)
        if part in HOLD:
            continue
        leaf = DOCS/part
        if part.endswith('/'):
            leaf /= 'index.html'
        body = leaf.read_text(encoding='utf-8')
        if ('<link rel="canonical" href="'+SITE+part+'">' not in body or
                'noindex' in body.lower() or '<html lang="'+entry.attrib[LANG]+'"' not in body):
            raise ValueError('Check the language and indexing status of '+part)
        if part in COMBINED_ONLY:
            if not entry.findtext(ATOM+'title') or not entry.findtext(ATOM+'summary'):
                raise ValueError('Empty translation')
            continue
        copy = deepcopy(entry)
        abstract = copy.find(ATOM+'summary')
        abstract.text = shorten(part, tag, abstract.text, notes)
        # Some readers show a byline only when present on the individual item.
        copy.append(deepcopy(source.find(ATOM+'author')))
        category = KINDS.get(part.split('/')[0])
        if category:
            ET.SubElement(copy, ATOM+'category', term=TERMS[tag][category])
        sets[tag].append((updated,copy))
    if not set(notes) <= seen - HOLD:
        raise ValueError('Abstract without a matching public article')
    return sets

def filename(tag):
    return 'feeds/'+tag+'.xml'

def title(tag):
    return 'CatCasa · '+TERMS[tag][0]

def badge(tag):
    return 'Atom · '+escape(EDITIONS[tag][1])

def metadata(tag):
    return f'<link rel="alternate" type="{XML}" href="{SITE}{filename(tag)}" title="{escape(title(tag))}">'

def footer(tag):
    return f'<a href="{SITE}{filename(tag)}" type="{XML}" rel="alternate">{badge(tag)}</a>'

def chooser():
    anchors = []
    for tag, (_, label, *_) in EDITIONS.items():
        anchors.append(f'<a href="{filename(tag)}" type="{XML}" hreflang="{language(tag)}" lang="{language(tag)}">{escape(label)}</a>')
    # Remains available with JavaScript disabled.
    return ('<details id="rd-feeds" lang="en"><summary>Follow one language in your feed reader</summary>\n'
            '<p>Copy a link below into your reader. Each Atom feed links to the original studies in that language.</p>\n'
            '<div class="rd-editions">' + ' '.join(anchors) + '</div></details>')

def feed(tag, items):
    url = SITE+filename(tag)
    root = ET.Element(ATOM+'feed', {LANG:language(tag)})
    ET.SubElement(root, ATOM+'id').text = url
    ET.SubElement(root, ATOM+'title').text = title(tag)
    ET.SubElement(root, ATOM+'subtitle').text = SUBTITLES[tag]
    ET.SubElement(root, ATOM+'link', href=url, rel='self', type=XML)
    ET.SubElement(root, ATOM+'link', href=canonical(tag), rel='alternate', type='text/html')
    owner = ET.SubElement(root, ATOM+'author')
    ET.SubElement(owner, ATOM+'name').text = 'CatCasa'
    ET.SubElement(owner, ATOM+'uri').text = 'https://catcasa.io/'
    ET.SubElement(root, ATOM+'updated').text = max(when for when,_ in items)
    ET.SubElement(root, ATOM+'category', term=TERMS[tag][1])
    for _,item in sorted(items,key=lambda row:row[0],reverse=True):
        root.append(item)
    ET.indent(root,space='  ')
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)+b'\n'

def publish():
    groups = articles()
    (DOCS/'feeds').mkdir(exist_ok=True)
    for tag,rows in groups.items():
        (DOCS/filename(tag)).write_bytes(feed(tag,rows))
    return {k:len(v) for k,v in groups.items()}

if __name__ == '__main__':
    print(publish())
