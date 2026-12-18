# Affitto a Ostuni per un anno

[Calcolatore in italiano](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html) · [English](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#zh) · [12 canoni in formato CSV](canoni-2027.csv)

## Perché il totale è 27.770 €?

CatCasa ha confrontato [l’unico risultato di lunga durata a Ostuni](https://catcasa.io/it/ostuni) e la sua [scheda pubblica](https://catcasa.io/it/listings/spacest-171952) con [l’offerta di Spacest](https://spacest.com/rent-listing/171952). Il rilievo si è svolto il 18 dicembre 2026, tra le 17:16 e le 17:21 UTC. La scheda del fornitore indicava un periodo minimo di dodici mesi. L’esempio riguarda un solo immobile e non rappresenta i canoni della città.

| Voce | Come è stata calcolata | Importo |
|---|---|---:|
| Canone di confronto per 12 mesi | 12 × 2.070 € | 24.840 € |
| Undici mesi, escluso giugno | 11 × 2.070 € | 22.770 € |
| Canone di giugno 2027 | 1 × 5.000 € | 5.000 € |
| Somma da gennaio a dicembre | 22.770 € + 5.000 € | 27.770 € |
| Differenza rispetto al confronto | 27.770 € − 24.840 € | 2.930 € |
| Giorno aggiuntivo nel riepilogo | 1° gennaio 2028 | 67 € |
| Canoni con il giorno extra | 27.770 € + 67 € | 27.837 € |
| Deposito separato dai canoni | Da confermare prima dell’ingresso | 5.000 € |

Le righe sono passaggi dello stesso calcolo. Non vanno sommate tra loro. Le utenze a consumo, il deposito, i costi del contratto, il servizio della piattaforma e ogni altra spesa sono esclusi dai totali dell’affitto. La scheda considera incluse le spese condominiali.

## Come controllare le date

1. Aprire la scheda Spacest e annotare l’intervallo indicato nel selettore. Durante entrambe le letture riportava ingresso il 1° gennaio 2027 e uscita il 1° gennaio 2028.
2. Aprire il prospetto dei costi. Nella sezione dei pagamenti, l’uscita era il 2 gennaio 2028. La voce finale riportava 67 € per un solo giorno. La differenza è visibile nei due prospetti. La causa e l’importo che verrebbe richiesto vanno verificati direttamente con il fornitore.
3. Contare gennaio 2027 una sola volta. Il calendario mostrava due elementi etichettati gennaio, mentre la ripartizione dei pagamenti mostrava una sola mensilità di gennaio 2027. Per giugno, la riga da 5.000 € coincideva con l’importo speciale valido dal primo al 30 giugno. Il deposito di pari importo era una voce distinta.
4. Richiedere la conferma scritta delle date e dei costi applicabili. La verifica non comprende una richiesta di prenotazione. Le condizioni pubblicate possono cambiare.

## Distanza dal mare

L’annuncio riporta 15 km dal mare. Il [Comune di Ostuni](https://www.comune.ostuni.br.it/vivere-il-comune/luoghi/villanova/) descrive Villanova come località costiera e indica circa 7 km fra Villanova e la stazione. Sono distanze con estremi diversi. La [linea 1 di STP](https://www.stpbrindisi.it/index.php/ostuni/1067-corse-scolastiche-2) serve Ostuni, la stazione e Villanova. Non è stato verificato un percorso diretto dall’immobile alla spiaggia né un orario per il 2027.

## Campi e controlli

- `checked_utc` è la data del rilievo. `month` è il mese civile di competenza. Sono presenti solo le dodici mensilità del 2027. Il singolo giorno di gennaio 2028 non entra nella media.
- `rent_eur` è la rata indicata nel prospetto, `base_eur` è il canone di confronto e `difference_eur` è la prima cifra meno la seconda. Il CSV della pagina è il prospetto originale. Il pulsante nel calcolatore genera un altro CSV relativo ai valori presenti al momento del clic.
- Il file del calcolatore distingue `ostuni_2027` e `user_scenario`. Le righe `rent` sono i dodici canoni. Le altre righe riportano separatamente cifra di confronto, totali, media, differenza, eventuali giorni extra e deposito escluso. I totali e il deposito non sono mensilità aggiuntive. I valori inseriti sono elaborati in centesimi nel browser. La media arrotonda al centesimo più vicino, con il mezzo centesimo arrotondato per eccesso. Nessuna cifra inserita è trasmessa dal calcolatore.

Dal repository si possono verificare i dati con `python3 -B ostuni.py` e ricostruire le pagine con `python3 -B render.py`. [Sorgente dei calcoli](annuale.js) · [Altri dati di CatCasa](../../README.md)
