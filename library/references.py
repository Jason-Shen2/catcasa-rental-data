"""Bibliographic files identify a study. The observation and publication dates may differ."""
import json
import re
from html import escape
from .model import DATA_LABELS, GROUPS, OUT, HERE

def reference(key):
    title,abstract=json.loads((HERE/'locales/en.json').read_bytes())['studies'][key]
    date,_,_,source,_=DATA_LABELS[key]
    assert re.fullmatch('[a-z]+',key) and date.startswith('2026-12-')
    return {'id':'CatCasa'+date.replace('-','')+key.title(),
            'type':'dataset','title':title,'author':[{'literal':'CatCasa'}],
            'issued':{'date-parts':[[2026]]},'language':'en','URL':source,
            'note':'Observation on '+date+' UTC. '+abstract}

def bib(r):
    # Controlled ASCII fields. Preserve the group author and title in bibliography styles.
    fields={'author':'{'+r['author'][0]['literal']+'}', 'title':'{'+r['title']+'}',
            'year':str(r['issued']['date-parts'][0][0]), 'url':r['URL'], 'note':r['note']}
    for v in fields.values():
        assert v.isascii() and not any(c in v.strip('{}') for c in '\\&%{}$~^_\r\n')
    return '@misc{'+r['id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())+'\n}\n'

def files():
    rows={k:reference(k) for k in GROUPS}
    assert len(rows)==len({v['id']for v in rows.values()})==14
    assert len({v['URL']for v in rows.values()})==len(rows)
    sets={k:[row] for k,row in rows.items()}
    sets['all']=list(rows.values())
    for name,items in sets.items():
        yield name+'.bib','\n'.join(bib(i)for i in items)
        yield name+'.json',json.dumps(items,indent=2,ensure_ascii=False)+'\n'

def publish():
    folder=OUT/'references'
    folder.mkdir(exist_ok=True)
    for name,data in files():
        (folder/name).write_bytes(data.encode('utf8'))

def formats(key,tag):
    assert key=='all' or key in GROUPS
    stem=('./' if tag=='en'else '../')+'references/'+key
    return (f'<a href="{stem}.bib" download="catcasa-{key}.bib" type="application/x-bibtex">BibTeX</a>'
            f'<a href="{stem}.json" download="catcasa-{key}.json" type="application/json">CSL JSON</a>')

def panel(key,tag,t):
    caption,observed,_,_=map(escape,t['references'])
    title=escape(t['studies'][key][0])
    date,_,_,source,_=DATA_LABELS[key]
    return (f'<details class="reference"><summary>{caption}</summary>'
            f'<p>CatCasa (2026). <cite>{title}</cite>. {observed} · {date} UTC. '
            f'<a href="{escape(source)}">{escape(source)}</a></p>'
            f'<div class="ref-links">{formats(key,tag)}</div></details>')

def toolbar(tag,t):
    _,_,label,help_text=map(escape,t['references'])
    return (f'<div id="references"><div class="ref-links"><strong>{label}</strong>'
            f'{formats("all",tag)}</div><p>{help_text}</p></div>')
