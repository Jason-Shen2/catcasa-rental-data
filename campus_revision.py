"""Keep the 17 December sample intact while identifying a retired search centre."""
from html import escape
import re

EDITED = '2026-12-29T08:30:41Z'
SCHOOL = 'https://www.istitutomarangoni.com/en/milano-school-of-design-pre-arrival'
CURRENT = 'https://catcasa.io/{}/milan/near-marangoni-design'
TARGETS = {
    'milan-campus-map.html': 'en',
    'milan-design-rooms.html': 'zh',
    'explore.html': 'en',
    'milan-trois-ecoles.html': 'fr',
    'milan-campus-budgets.html': 'multi',
    'milan-naba-ied-sciesa.html': 'multi',
    'milan-campus-after-metro.html': 'interactive',
    'metro/index.html': 'en',
    'metro/it.html': 'it',
    'metro/zh.html': 'zh',
    'methods.html': 'en',
}

# These are the original CatCasa search conditions. The date is the date of the
# sample, not a claim that classes were still being held at Via Cerva.
COPY = {
    'en': (
        'Marangoni Design · Historical search area',
        'On 17 December 2026 CatCasa still measured the 2 km radius from the former site at Via Cerva 24. The seven room ads in that search refer to the old centre. For classes, check the address on your timetable. The school now lists Via Pietro Verri 4.',
        'Check the school address', 'See rents around Via Pietro Verri 4',
    ),
    'fr': (
        'Marangoni Design · Ancien périmètre',
        'Le 17 décembre 2026, CatCasa mesurait encore le rayon de 2 km à partir de l’ancien site, via Cerva 24. Les sept annonces de chambre de cette recherche correspondent à ce périmètre. L’école indique désormais via Pietro Verri 4. Vérifiez le lieu de chaque cours sur votre emploi du temps.',
        'Adresse indiquée par l’école', 'Loyers autour de la via Pietro Verri 4',
    ),
    'it': (
        'Marangoni Design · Area di ricerca storica',
        'Il 17 dicembre 2026 CatCasa misurava ancora il raggio di 2 km dalla vecchia sede di via Cerva 24. I sette annunci di stanze di quella ricerca si riferiscono a questo perimetro. La scuola ora indica via Pietro Verri 4. Controlla la sede di ogni lezione sul tuo orario.',
        'Indirizzo indicato dalla scuola', 'Affitti vicino a via Pietro Verri 4',
    ),
    'zh': (
        '马兰欧尼设计学院旧址的搜索范围',
        '2026 年 12 月 17 日，CatCasa 仍以旧址 Via Cerva 24 为圆心，统计直线两公里内的单间。那次搜索共找到 7 条挂牌。校方目前公布的地址是 Via Pietro Verri 4，看房前请按课表确认上课地点。',
        '核对校方地址', '查看 Via Pietro Verri 4 附近的租金',
    ),
}


def note(lang, switch=False):
    title, body, reference, link = map(escape, COPY[lang])
    tag = 'zh-Hans' if lang == 'zh' else lang
    variant = ' school-switch' if switch else ''
    return (
        f'<aside class="campus-revision{variant}" lang="{tag}" aria-label="{title}">\n'
        f'<strong>{title}</strong><p>{body}</p>\n'
        f'<a href="{SCHOOL}">{reference}</a>'
        f'<a href="{CURRENT.format(lang)}">{link}</a></aside>\n'
    )


def annotate(file, text):
    if file not in TARGETS:
        return text
    kind = TARGETS[file]
    assert 'class="campus-revision' not in text
    path = '../' if file.startswith('metro/') else ''
    css = f'<link rel="stylesheet" href="{path}campus-revision.css">\n'
    assert text.count('</head>') == 1
    text = text.replace('</head>', css + '</head>')
    if path:
        assert text.count('id="scopes"') == 1
        start = text.rindex('<div class="scroll"', 0, text.index('id="scopes"'))
        return text[:start] + note(kind) + text[start:]
    if file == 'methods.html':
        marker = '<h2 id="campus-pairs">'
        assert text.count(marker) == 1
        return text.replace(marker, note(kind) + marker)
    if kind == 'multi':
        langs = re.findall(r'<article[^>]*\blang="(.*?)"', text)
        assert langs == ['zh-Hans', 'it', 'en'] and text.count('</header>') == 3
        queue = iter(langs)
        return re.sub('</header>', lambda m: m.group() + '\n' + note(next(queue)[:2]), text)
    assert text.count('</header>') == 1
    notice = ''.join(note(lang, True) for lang in ('en','zh','it')) if kind == 'interactive' else note(kind)
    return text.replace('</header>', '</header>\n' + notice)
