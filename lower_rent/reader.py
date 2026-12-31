"""A single reusable report below the selected housing type. Rows stay useful without JS."""
from urllib.parse import urlencode
from .model import anchor, ratio, code, count, feature, h, json, language, origin, root

reader=json.loads((root/'local.json').read_bytes())
fields=dict(n='starts',p='paired',hi='higher',m='multiple',some='multipleSome',all='multipleAll',
            hundred='extra100',five='extra500')
routes={'room':'room','studio':'studio','apartment':'one-bedroom,multi-bedroom'}

def live(l,r):
    area=r['area_id']
    path={'milan':'/explore','paris':'/paris'}.get(area,'/cities/'+area)
    return 'https://catcasa.io'+path+'?'+urlencode(dict(term='long',types=routes[r['type']],lang=code(l)))

def measures(l,r):
    assert r['multiple']>=1 and 0<=r['multipleAll']<=r['multipleSome']<=r['multiple']
    return {k:count(l,r[col])for k,col in fields.items()}

def area_row(l,t,r,price,kind,country,values):
    w=reader[l]
    numbers=' '.join(f'data-{k}="{h(x)}"'for k,x in measures(l,r).items())
    key=anchor(r)
    title=f"{r['area_label']} · {kind} · {country}"
    locale=language(code(l))
    percent=ratio(l,r['higher'],r['paired'])
    values=values.replace('<b>'+percent+'</b>',
        f'<a class="read-anchor" aria-label="{h(percent)} · {h(w["read"])} · {h(title)}" href="#{key}"><b>{percent}</b></a>')
    plain=''
    if key!=anchor(feature(l)):
        figures=measures(l,r)
        plain=(f'<tr class="fixed-figures"><td colspan="5">'
            f'<p>{h(w["quote"].format(**figures))}</p>'
            f'<p>{h(w["over100"])} — {figures["hundred"]} · {h(w["over500"])} — {figures["five"]}</p>'
            f'<p>{h(w["subset"].format(**figures))}</p><p>{h(w["limit"])}</p></td></tr>')
    return (f'<tr id="{key}" tabindex="-1" class="area-row" data-heading="{h(title)}" {numbers}>'
        f'<th scope="row"><a title="{h(t["browse"])}" hreflang="{locale}" href="{h(price)}">{h(r["area_label"])}</a></th>'
        f'<td><a class="direct-search" href="{h(live(l,r))}" hreflang="{locale}" aria-label="{h(kind)} · {h(r["area_label"])} · {h(w["find"])}">'
        f'{h(kind)}</a></td>{values}</tr>{plain}')

def local_card(l,t,kind,country):
    r=feature(l)
    w=reader[l]
    numbers=measures(l,r)
    title=f"{r['area_label']} · {kind} · {country}"
    source=f"CatCasa · {t['stamp']}"
    quote=w['quote'].format(**numbers)
    subset=w['subset'].format(**numbers)
    url=origin(l)+'#'+anchor(r)
    cite='\n'.join([title,quote,f"{w['over100']} — {numbers['hundred']} · {w['over500']} — {numbers['five']}",
                   subset,t['scope'],w['limit'],source,url])
    return f'''<tr id="local-card"><td colspan="5">
    <section id="evidence" aria-labelledby="area-title" data-copy="{h(w['copy'])}" data-copied="{h(w['copied'])}"
      data-help="{h(w['fallback'])}" data-label="{h(w['read'])}" data-scope="{h(t['scope'])}"
      data-quote="{h(w['quote'])}" data-subset="{h(w['subset'])}">
      <div class="area-heading"><h3 id="area-title">{h(title)}</h3><span id="area-stamp">{h(source)}</span></div>
      <p id="area-count">{h(quote)}</p>
      <dl class="area-bands">
        <div><dt>{h(w['over100'])}</dt><dd id="amount-100">{numbers['hundred']}</dd></div>
        <div><dt>{h(w['over500'])}</dt><dd id="amount-500">{numbers['five']}</dd></div>
      </dl>
      <p id="area-starts">{h(subset)}</p>
      <p class="area-caution">{h(w['limit'])}</p>
      <div class="area-actions">
        <a id="area-search" href="{h(live(l,r))}" hreflang="{language(code(l))}">{h(w['see'])} ↗</a>
        <a id="area-source" href="{h(url)}">{h(w['url'])}</a>
        <button id="area-copy" type="button" hidden>{h(w['copy'])}</button>
      </div>
      <p id="copy-state" role="status" aria-live="polite"></p>
      <details id="area-citation">
        <summary>{h(w['show'])}</summary>
        <p id="area-text">{h(cite)}</p>
      </details>
    </section></td></tr>'''
