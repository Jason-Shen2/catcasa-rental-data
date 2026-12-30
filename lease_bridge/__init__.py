"""No live requests. Render the initial rent example link, including its two labels."""
from pathlib import Path
from urllib.parse import urlparse,urlencode
from html import escape
import json,re

WORDS=json.loads((Path(__file__).parent/'labels.json').read_bytes())
TYPES={'room':'room','studio':'studio','apartment':'one-bedroom,multi-bedroom'}

def anchor(locale,guide,kind,months,ceiling=None,*,place):
    first,plural=WORDS[locale]
    attrs=f'data-stay data-one="{escape(first)}" data-many="{escape(plural)}"'
    if guide.endswith('/tokyo') or kind not in TYPES or not (1<=months<=12):
        # Shared bedrooms in Japan do not have a matching euro trial.
        return f'<a {attrs} hidden></a>'
    host=urlparse(guide)
    assert host.scheme=='https' and host.netloc=='catcasa.io'
    assert re.fullmatch('/(de|es|pt|zh|it|en|fr)/[a-z0-9-]+',host.path)and not(host.params or host.query or host.fragment)
    src=locale.split('-')[0]
    code=host.path.split('/')[1]
    params={'term':'long','types':TYPES[kind],'rentMonths':months}
    if ceiling is not None:
        assert isinstance(ceiling,int)and 0<ceiling<=50000
        params['max']=ceiling
    href=guide+'?'+urlencode(params)+'#rent-budget'
    text=(first if months==1 else plural.format(n=months))+(' · '+code.upper()if code!=src else '')
    return f'<a {attrs} href="{escape(href)}" hreflang="{code}" aria-label="{escape(text)} · {escape(place)}">{escape(text)} ↗</a>'
