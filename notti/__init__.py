"""Build one self-contained worksheet in Italian and English, using local assets."""
from pathlib import Path
from html import escape
from shutil import copyfile
import json
wd=Path(__file__).resolve().parent
js=(wd/'model.cjs').read_text(encoding='utf-8').split('module.exports')[0].rstrip()+'\n'+(wd/'ui.js').read_text(encoding='utf-8').rstrip()
css=(wd/'style.css').read_text(encoding='utf-8')


def publish(docs,root):
    out=docs/'notti'
    base=root+'notti/'
    out.mkdir(exist_ok=True)
    for filename in ("esempi.csv","catalogue.csv"):
        copyfile(wd/filename,out/filename)
    for lang in ['en','it']:
        def t(en,it): return it if lang=='it' else en
        def field(key,name,value,kind='text',cls=''):
            extra='min="0001-01-01" max="9999-12-31"' if kind=='date' else 'inputmode="decimal" autocomplete="off" spellcheck="false"'
            if key.startswith("fee"):extra+=' placeholder="0"'
            else:extra+=' required'
            return f'<label class="tool-field-label {cls}">{name}<input class="tool-field-input" type="{kind}" id="{key}" value="{value}" {extra}></label>'
        def row(k,button=True):
            tag='<span class="date"></span>'
            if button:tag=f'<button type="button">{tag}</button>'
            cls=' class="current"' if not button else ''
            return f'<tr id="{k}"{cls}><th scope="row">{tag}</th><td></td><td></td><td></td></tr>'
        main=f"""<div id="cc-night" lang="{lang}" class="tool-wrapper">
    <div class="sheet">
    <div class="tools"><h2>{t("Shift your stay by a day","Sposta il soggiorno")}</h2><button id="reset" type="button">{t("Reset example","Ripristina esempio")}</button></div>
    <p class="note">{t("Enter the whole group’s prices in euros. The examples are fictional. Count the arrival night and exclude checkout.","Usa prezzi in euro per tutto il gruppo. I dati sono di esempio. Il calcolo esclude il giorno di partenza.")}</p>
    <div class="tool-form">
    <div class="grid dates">
    {field('arrive',t('Arrival','Arrivo'),'2027-06-30','date')}
    {field('leave',t('Departure','Partenza'),'2027-07-07','date')}
    {field('switchDay',t('B changes rate on','B cambia tariffa il'),'2027-07-01','date')}
    </div>
    <fieldset><legend>{t("A · Same price every night","A · Tariffa costante")}</legend>
    <div class="grid">
    {field('flat',t('Per night (€)','A notte (€)'),'94',cls='flat')}
    {field('feeA',t('One-time fee (€)','Spese una tantum (€)'),'35')}
    </div></fieldset>
    <fieldset><legend>{t("B · Two nightly rates","B · Due tariffe a notte")}</legend>
    <div class="grid">
    {field('before',t('Before change (€)','Prima del cambio (€)'),'84')}
    {field('after',t('From change (€)','Dal cambio (€)'),'103')}
    {field('feeB',t('One-time fee (€)','Spese una tantum (€)'),'0')}
    </div></fieldset></div>
    <p id="warning" role="alert" hidden></p>
    <div id="answer" class="answer tool-result" hidden>
    <div class="split"><span id="early-txt"></span><span id="late-txt"></span></div>
    <div class="rail" aria-hidden="true"><span id="early-band"></span></div>
    <div aria-live="polite" aria-atomic="true"><p id="outcome"></p><p id="average"></p></div>
    <table class="tool-table" aria-label="{t('Cost of stays of the same length','Costo di soggiorni di pari durata')}">
    <thead><tr><th scope="col">{t("Arrival","Arrivo")}</th><th scope="col">{t("Total A","Totale A")}</th><th scope="col">{t("Total B","Totale B")}</th><th scope="col">{t("Savings","Risparmio")}</th></tr></thead>
    <tbody>{row('prev')}{row('same',False)}{row('next')}</tbody>
    </table>
    <p class="note">{t("Choose −1 or +1 to move both dates. B changes price on the same night in all three rows. Confirm the fees and available dates with the host.","Seleziona −1 o +1 per spostare entrambe le date. Il giorno di cambio tariffa di B resta fisso. Conferma le spese e le date disponibili con chi affitta.")}</p>
    </div>
    <noscript>{t("Enable JavaScript to edit the comparison. The example totals are €693 for A and €702 for B.","Abilita JavaScript per cambiare le date. Nell’esempio A costa 693 € e B costa 702 €.")}</noscript>
    </div></div>"""
        block='<style>\n'+css+'</style>\n'+main+'\n<script>\n(function(){\n"use strict";\n'+js+'\n})();\n</script>\n'
        title=t('Nightly rental calculator for two quotes across a rate change','Quanto costa una settimana tra giugno e luglio? Confronta due preventivi')
        description=t("Compare two holiday rental quotes across a nightly rate change. Move arrival and departure together and include one-off charges.","Quanto costa un affitto di sette notti se il prezzo cambia il 1° luglio? Confronta due preventivi, sposta l’arrivo e conta una volta le spese fisse.")
        header='''<!doctype html>
    <html lang="'''+lang+'''">
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>'''+title+''' | CatCasa</title>
    <meta name="description" content="'''+escape(description)+'''">
    <meta name="author" content="CatCasa">
    '''
        actual=base+t('en.html','')
        meta={'@context':'https://schema.org','@type':'WebApplication','name':title,'description':description,'url':actual,'inLanguage':lang,'operatingSystem':'Any','applicationCategory':'TravelApplication','offers':{'@type':'Offer','price':'0','priceCurrency':'EUR'},'author':{'@type':'Organization','name':'CatCasa','url':'https://catcasa.io/'}}
        header+=f'<link rel="canonical" href="{actual}">\n<link rel="alternate" hreflang="it" href="{base}">\n<link rel="alternate" hreflang="en" href="{base}en.html">\n<script type="application/ld+json">'+json.dumps(meta,ensure_ascii=False)+'</script>\n'
        header+='''<style>
    body{margin:0;color:#142f4e;background:#f5f8fc;font:17px/1.57 'Avenir Next','Segoe UI',system-ui,sans-serif}main{max-width:800px;margin:auto;padding:clamp(10px,3.5vw,30px) clamp(8px,3vw,22px) 45px}h1{font-size:clamp(28px,4.8vw,43px);line-height:1.09;letter-spacing:-.035em;margin:19px 0 12px}a{color:#124299;text-underline-offset:3px}a:hover{text-decoration-thickness:2px}a:focus-visible{outline:3px solid #006a63;outline-offset:3px}main>p,article{max-width:67ch}main>p{margin:0 0 22px}nav,footer{font-size:15px}article{padding:4px 0}article h2{font-size:23px;line-height:1.26;margin:1.3em 0 .3em}article p{margin:0 0 12px}footer{margin-top:20px;border-top:1px solid #bccbdb;padding-top:16px}li{margin-bottom:6px}
    </style></head><body><main>'''
        footer=''
        if lang=='it':
            header+=f"""<nav><a href="https://jason-shen2.github.io/catcasa-rental-data/">CatCasa · Studi sugli affitti</a> · <a href="en.html" lang="en" hreflang="en">English</a></nav>
    <h1>Quanto costa una settimana tra giugno e luglio?</h1>
    <p>Dal 30 giugno al 7 luglio vince A per 9 €. Anticipando di un giorno sia l’arrivo sia la partenza, vince B per 10 €. Le notti sono sempre sette. Una sola cambia prezzo.</p>"""
            footer="""<article>
    <h2>Quale tariffa vale la sera del 30 giugno?</h2>
    <p>Se la tariffa nuova scatta il 1° luglio, la notte tra il 30 giugno e il 1° luglio si conta al prezzo di giugno. Il primo pernottamento alla tariffa nuova inizia la sera del 1° luglio. Il preventivo deve indicare da quale notte si applica il cambio.</p>
    <p>Nel primo preventivo si pagano 94 € a notte e 35 € una volta sola. In sette notti si spendono 658 € più 35 €, cioè 693 €. Nel secondo preventivo si pagano 84 € per il 30 giugno e 103 € per ciascuna delle altre sei notti. Il totale è 702 €.</p>
    <h2>Cosa cambia anticipando l’arrivo?</h2>
    <p>Dal 29 giugno al 6 luglio le notti a 84 € diventano due e quelle a 103 € scendono a cinque. Il totale di B scende di 19 €, a 683 €. Spostando invece la settimana dal 1° all’8 luglio, tutte le notti di B costano 103 €, cioè 721 € in totale.</p>
    <p>Se anche B chiede 10 € di pulizie, il vantaggio della settimana anticipata scompare. Inserisci le pulizie una volta fra le spese di B e verifica il pareggio. Se il costo è già compreso nel prezzo, lascia la voce a zero.</p>
    <h2>Prima di usare una cifra mensile</h2>
    <p>Nel <a href="catalogue.csv">conteggio di CatCasa del 19 dicembre 2026 alle 03:20 UTC</a>, Gaeta, Minturno, Montesilvano e Ostuni avevano ciascuna un annuncio per periodi lunghi e nessuno per soggiorni brevi. Il dato riguarda solo questo catalogo in quel momento. Non misura la disponibilità in città. I prezzi del calcolatore sono inventati.</p>
    <p>Un annuncio con canone mensile non dà un prezzo per sette notti. Chiedi un totale scritto per le date e il numero di persone. Controlla se include pulizia, biancheria e ogni altro costo obbligatorio. Verifica a parte l’eventuale deposito rimborsabile. Il foglio gestisce una sola variazione della tariffa di B e presuppone che gli altri importi restino uguali quando le date si spostano.</p>
    <p><a href="esempi.csv" download>Scarica 42 esempi in CSV</a> per soggiorni da cinque a dieci notti. Per ogni riga la colonna finale sottrae il totale di A da quello di B. Se il numero è negativo, B costa meno.</p>
    </article><footer>Calcoli di CatCasa, 19 dicembre 2026. Tutti gli importi sono ipotetici. Il foglio funziona anche offline dopo il salvataggio del file HTML e non invia gli importi inseriti. <a href="https://catcasa.io/it/cities">Consulta le città su CatCasa</a>.</footer>"""
        else:
            header+='<nav><a href="https://jason-shen2.github.io/catcasa-rental-data/">CatCasa rental studies</a> · <a href="./" lang="it" hreflang="it">Italiano</a></nav><h1>Which rental costs less when the nightly rate changes?</h1><p>For a week from 30 June to 7 July, A costs €9 less. Move the same seven nights one day earlier and B costs €10 less. One night at a different rate changes the answer.</p>'
            footer="""<article><h2>Which rate applies to the night of 30 June?</h2>
    <p>If the new rate starts on 1 July, the night beginning on 30 June still uses the old price. For a stay ending on 7 July, the last night begins on 6 July. Ask the host to specify the first night at the new rate.</p>
    <p>Offer A costs €94 for each of seven nights plus €35 once, a total of €693. Under offer B, one night costs €84 and the remaining six cost €103 each. That comes to €702.</p>
    <h2>How much could a cleaning fee change the answer?</h2>
    <p>Move the stay to 29 June through 6 July. B now includes two €84 nights and five €103 nights. Its total drops to €683. A €10 cleaning fee on B would produce a tie. Try adding that fee and selecting the earlier row. Leave it at zero if cleaning is already included.</p>
    <p>If the group arrives on 1 July and leaves on 8 July, all seven nights of B cost €103 each. The total rises to €721 before any fee. The calculator keeps one fixed rate for A, one price change for B and a single fee for each offer.</p>
    <h2>Start with a quote for the exact dates</h2>
    <p>At 03:20 UTC on 19 December 2026, <a href="catalogue.csv">CatCasa counted one long-term listing and no short stays</a> in each of Gaeta, Minturno, Montesilvano and Ostuni. Those counts describe this catalogue at that moment. Other offers may exist. All calculator prices are fictional.</p>
    <p>A monthly asking rent does not establish a nightly price. Ask for a written total for the whole group. Confirm the dates, mandatory extras and what changes if you arrive a day earlier. Track any refundable deposit separately from the cost of the stay.</p>
    <p><a href="esempi.csv" download>Download 42 worked examples as CSV</a> for five to ten nights. The last column is the total for B minus the total for A. Negative values mean B costs less.</p></article>
    <footer>CatCasa, 19 December 2026. All prices are hypothetical. Save the HTML file to work offline. The calculation keeps entered amounts on the device. <a href="https://catcasa.io/en">Browse rentals on CatCasa</a>.</footer>"""
        (out/('index.html' if lang=='it'else 'en.html')).write_text(header+block+footer+'</main></body></html>\n',encoding='utf-8')
    return [base,base+"en.html"]
