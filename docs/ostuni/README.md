# Affitto annuale a Ostuni con due preventivi inventati

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#it) · [English](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#zh)

**Aggiornamento del 1° gennaio 2027.** Questo esercizio sostituisce il vecchio esempio tratto da un singolo annuncio. Le cifre sono inventate e non descrivono immobili disponibili, prezzi correnti o pratiche degli operatori. I link in lingua restano invariati. La colonna `basis` dei nuovi CSV identifica la versione `fictional_example_v2`. Il file mensile usa lo stesso indirizzo della prima versione e uno schema diverso.

## Due soluzioni per lo stesso periodo

- [A, dodici canoni variabili](canoni-2027.csv). Quattro mesi da 720 €, tre da 800 €, due da 960 €, un mese da 1.140 €, uno da 1.380 € e uno da 1.580 € danno 11.300 €.
- B costa 930 € al mese per dodici mesi, 11.160 € in tutto.
- Nell’esempio la casa serve per altre due notti. A richiede 55 € per notte, B ne richiede 38. I costi passano a 11.410 € e 11.236 €. B fa risparmiare 174 €.
- Se il deposito è interamente restituito, cambia il denaro da anticipare. Alla firma si versano il primo mese e il deposito. Per A servono 720 € più 600 €, per B 930 € più 1.250 €. B richiede quindi 860 € in più alla firma. Prima del rimborso, i pagamenti cumulati sono 12.010 € e 12.486 €. [Tabella dei totali](annual-costs.csv).
- Il limite di B per pareggiare o spendere meno di A è (11.410 − 76) ÷ 12, cioè 944,50 € al mese. Se rimane una frazione di centesimo si arrotonda per difetto. Se il limite è negativo, nessun canone non negativo di B raggiunge l’obiettivo.

Il foglio accetta da 0 a 31 notti extra, il prezzo concordato per ogni notte, i due depositi e le mensilità. Uniforma prima le spese comprese nei preventivi. Le date di addebito intermedie non sono modellate. Nel CSV personale, `gap` indica costo A meno costo B e `cap` il massimo canone di B. Se si modificano i dati, la copia reca `user_scenario_v2`. I calcoli avvengono nel dispositivo.

## Come controllare la posizione

Il [Comune di Ostuni](https://www.comune.ostuni.br.it/vivere-il-comune/luoghi/villanova/) indica circa sette chilometri tra la stazione ferroviaria e Villanova. Chiedi la posizione del portone e cerca la fermata utile. Il [comunicato comunale dell’aprile 2025](https://www.comune.ostuni.br.it/novita/nuovo-servizio-urbano-stp/) descrive il percorso della linea 1. Controlla gli orari per il giorno del viaggio. Le fonti comunali riguardano i luoghi e i trasporti. Tutti gli importi sono ipotesi di CatCasa.

[Calcoli](../../quote_cases.py) · [Controlli](../../verify_valencia.py) · [Interazioni](../../verify_valencia.cjs)
