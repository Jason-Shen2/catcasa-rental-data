"""Compare a five-month mobility lease with five months under a furnished lease."""
from pathlib import Path
from html import escape
import json
import csv

ROOT = Path(__file__).resolve().parent
SLUG = "paris-studio-cinq-mois"
FOLDER = "paris-budget"
STAMP = "2026-12-18"
COPY = json.loads((ROOT / "paris_budget_copy.json").read_text(encoding="utf8"))
NOTE = dict(COPY["fr"], slug=SLUG, updated="2026-12-18T22:19:00Z")
BASE = "https://jason-shen2.github.io/catcasa-rental-data/"
REFS = [
    "https://www.service-public.gouv.fr/particuliers/vosdroits/F34759",
    "https://www.service-public.gouv.fr/particuliers/vosdroits/F39713/1",
    "https://www.anil.org/votre-besoin/louer/type-de-location/location-meublee/renouvellement-du-bail/",
    "https://www.anil.org/parole-expert-logement-fin-de-bail-location-meuble/",
    "https://teleservices.paris.fr/encadrementdesloyers/",
    "https://www.anil.org/votre-besoin/louer/type-de-location/bail-mobilite/quest-ce-que-le-bail-mobilite/"
]
VERIFY = "https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/verify_paris_budget.cjs"
DEFAULT = [1220,1180,80,60,30,70,1180,0,0,2000]
EXAMPLE = [[1300,2420],[1330,1310],[6650,7730],[0,1180],[6650,6550]]


def export():
    """Each row is a hypothetical scenario. Every monetary column is in whole euros."""
    fields = "rent_a rent_b fixed_a fixed_b bills_a bills_b deposit_b extra_a extra_b cash_limit first_a first_b monthly_a monthly_b before_return_a before_return_b net_a net_b max_deposit_b short_a short_b".split()
    rows = []
    for monthly in range(30,131,10):
        for dep in [0,760,1180,2360]:
            for move in [0,50,100,120,200]:
                for cap in [1200,1240,1300,1800,2000,2420,3600]:
                    b = 1240+monthly
                    cost = 5*b + move
                    largest = min(2360,cap-1240) if cap >= 1240 else ""
                    rows.append([1220,1180,80,60,30,monthly,dep,0,move,cap,
                                 1300,1240+dep,1330,b,6650,cost+dep,6650,cost,
                                 largest,max(0,1300-cap),max(0,1240+dep-cap)])
    assert len(rows)==1540
    assert [r[10:] for r in rows if r[:10]==DEFAULT] == [[1300,2420,1330,1310,6650,7730,6650,6550,760,0,420]]
    with (ROOT / "docs" / FOLDER / "scenarios.csv").open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(fields)
        w.writerows(rows)


def view(k,t):
    def tr(key):
        return escape(t[key])

    def euros(v):
        return f"{v:,}".replace(","," ")+" €" if k=="fr" else f"€{v:,}"

    def msg(key,letter,value):
        return tr(key).replace("{id}",letter).replace("{x}",euros(value))

    def field(ix,name):
        return f'<input type="text" inputmode="decimal" autocomplete="off" data-field="{ix}" value="{DEFAULT[ix]}" aria-label="{escape(name)}" aria-describedby="pb-error-{k}" required>'

    def plot(which,i):
        costs=EXAMPLE[i]
        content=""
        for j,v in enumerate(costs):
            d=1180 if not i and j else 0
            base=(v-d)/max(costs)*100
            dep=d/max(costs)*100
            content+=f'<div class="pb-line"><strong>{"AB"[j]}</strong><span aria-hidden="true"><i style="width:{base:.5f}%"></i><em style="width:{dep:.5f}%"></em></span><b>{euros(v)}</b></div>'
        return f'<div data-plot="{which}"><h3>{tr("start" if not i else "net")}</h3>{content}</div>'

    labels=["A · "+t["a"], "B · "+t["b"]]
    header='<div class="pb-row pb-head"><span>'+tr("currency")+'</span>'+''.join(f'<b>{escape(s)}</b>'for s in labels)+'</div>'
    inputs=""
    for i,pair in enumerate([(0,1),(2,3),(4,5),(None,6),(7,8)]):
        labels_for_pair=[n+", "+t["input"][i].lower() for n in labels]
        cells="".join(field(ix,labels_for_pair[j])if ix is not None else f'<span class="pb-zero">{tr("fixed")}</span>'for j,ix in enumerate(pair))
        inputs+=f'<div class="pb-row"><span>{escape(t["input"][i])}</span>{cells}</div>'
    arithmetic="".join(f'<div class="pb-row" data-line="{ix}"><span>{escape(t["rows"][ix])}</span><strong>{euros(a)}</strong><strong>{euros(b)}</strong></div>' for ix,(a,b)in enumerate(EXAMPLE))
    rules="".join(f'<div><h3>{escape(q)}</h3><p>{escape(a)}</p></div>'for q,a in t["rules"])
    sources="".join(f'<li><a href="{u}">{escape(title)}</a></li>'for u,title in zip(REFS,t["refs"]))
    metro={"fr":"metro","zh":"metro-zh","en":"metro-en"}[k]
    city='https://catcasa.io/'+k+'/paris'
    return f"""<article class="pb" id="{k}" lang="{tr('lang')}">
<header><span class="pb-label">{tr('eyebrow')}</span><h1>{tr('title')}</h1><p>{tr('sub')}</p></header>
<section class="pb-shell">
<div class="pb-quotes"><div class="pb-title"><h2>{tr('compare')}</h2></div>
{header}{inputs}<label class="pb-limit"><span>{tr('cap')}</span>{field(9,t['cap'])}</label>
<p class="pb-note">{tr('info')}</p><div class="pb-actions"><button type="button" data-extra>{tr('tryX')}</button><button type="button" data-reset>{tr('reset')}</button></div>
<p class="pb-note">{tr('private')}</p>
<noscript><p>{tr('noscript')}</p></noscript></div>
<div class="pb-result"><h2>{tr('result')}</h2>
<p class="pb-message" role="alert" data-msg id="pb-error-{k}" hidden></p>
<div data-result>
<div aria-live="polite" aria-atomic="true"><p class="pb-fit" data-fit>{msg("within","A",0)} {msg("short","B",420)}</p><p data-max>{msg('max','',760)}</p></div>
{plot("first",0)}<div class="pb-key"><span>{tr('cashLegend')}</span><span>{tr('deposit')}</span></div>
<p class="pb-gap" data-early>{msg('over','B',1120)}</p>
{plot("net",4)}<div aria-live="polite" aria-atomic="true"><p class="pb-net" data-final>{msg("saves","B",100)}</p><p data-flip>{msg("flip","B",100)}</p></div>
</div></div></section>
<section class="pb-math" data-result><h2>{tr('details')}</h2><div>{header}{arithmetic}<p class="pb-note">{tr('scope')}</p></div></section>
<section class="pb-text"><div><span class="pb-label">{tr("byline")}</span><h2>{tr('worked')}</h2></div><div><p>{tr('reason')}</p><p>{tr('reason2')}</p></div></section>
<section class="pb-rules"><h2>{tr('before')}</h2><div>{rules}</div></section>
<section class="pb-text pb-sources"><div><h2>{tr('method')}</h2><p>{tr('caveat')}</p></div>
<div><ul>{sources}</ul>
<p><a href="{FOLDER}/scenarios.csv" download>{tr("download")} ↓</a> · <a href="{VERIFY}">{tr('code')}</a></p>
<p><a href="paris-petit-echantillon.html#{metro}">{tr('related')}</a> · <a href="{city}">{tr('home')}</a></p></div></section></article>"""


def publish(page,as_json,org):
    export()
    tabs=''.join(f'<a href="#{k}" lang="{t["lang"]}">{t["name"]}</a>'for k,t in COPY.items())
    body=f'<div class="pb-langs" role="group" aria-label="Langue" translate="no">{tabs}</div>'
    dictionary={}
    for k,t in COPY.items():
        assert set(t)==set(NOTE)-{"slug","updated"} and len(t["refs"])==len(REFS)
        body+=view(k,t)
        dictionary[k]={n:t[n] for n in "lang title invalid capErr within short max low saves tie flip over equalStart".split()}
    body+=f'<script type="application/json" id="pb-copy">{as_json(dictionary)}</script><script defer src="{FOLDER}/plan.js"></script>'
    schema={"@type":"Article","headline":NOTE["title"],"datePublished":STAMP,"dateModified":STAMP,"author":org,
            "citation":REFS,"inLanguage":[t["lang"]for t in COPY.values()],
            "about":{"@type":"City","name":"Paris","containedInPlace":{"@type":"Country","name":"France"}},
            "hasPart":{"@type":"DigitalDocument","name":"1,540 hypothetical Paris studio cost examples","encodingFormat":"text/csv","url":BASE+FOLDER+"/scenarios.csv"}}
    page(SLUG+".html",NOTE["title"],NOTE["intro"],body,"fr",schema)
