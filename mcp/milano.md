# Cercare una stanza a Milano con due linee della metro

Con un tetto di **650 € al mese**, CatCasa ha contato 15 annunci di stanze sulla M1 e 10 sulla M5. Insieme le linee davano **18 codici distinti**, perché 7 annunci comparivano in entrambe le ricerche. La rilevazione riguarda i canoni richiesti su Spacest il 17 dicembre 2026. È un punto di partenza per scegliere i filtri.

## Aggiungere la seconda linea o alzare il tetto?

Chi parte dalla [M1](https://catcasa.io/it/milan/metro-m1) a 650 € può fare due prove. Estendendo la ricerca alla [M5](https://catcasa.io/it/milan/metro-m5) senza toccare il budget, guadagna tre codici. Portando a 700 € il limite sulla sola M1, ne guadagna otto. Se 650 € è un vincolo, la seconda prova serve solo a capire quanto pesa il prezzo sulla scelta.

| Canone massimo | M1 | M5 | Su entrambe | Almeno una linea | In più rispetto alla M1 allo stesso prezzo |
|---|---:|---:|---:|---:|---:|
| 650 € | 15 | 10 | 7 | 18 | 3 |
| 700 € | 23 | 15 | 11 | 27 | 4 |

La [tabella per coppie di linee](../docs/data/milan-line-pairs.csv) permette di ripetere il calcolo. Si sommano i primi due conteggi e si sottrae una volta la colonna comune. Due codici possono comunque descrivere la stessa abitazione. L’associazione a una linea non garantisce una fermata a pochi minuti a piedi.

## Se l’obiettivo è arrivare a lezione alle nove

Una stanza che compare due volte merita una sola riga nel confronto. Per scegliere il percorso conviene tenere due colonne, una per ciascuna alternativa, e usare l’ingresso effettivo del corso. Il tempo stimato di viaggio ha un significato diverso dal numero di annunci.

Ecco una richiesta per chi frequenta la Bicocca. La data e i limiti sono ipotesi di lavoro.

> Una persona cerca una stanza singola a Milano dal 1° febbraio 2027 per cinque mesi. Canone massimo 650 € al mese, utenze a parte. Usa CatCasa per trovare opzioni entro 30 minuti stimati con i mezzi dall’alloggio all’edificio U16 dell’Università di Milano-Bicocca. Se ci sono più destinazioni chiedimi di confermare l’ingresso. Per ogni codice indica canone, spese note, deposito, durata minima, data disponibile e collegamento. Non aumentare il budget e non presentare come verificati i dati mancanti.

Con un limite di mezz’ora, un percorso stimato in 28 minuti lascia solo due minuti di margine. La stima di CatCasa è di sola andata, senza attese e disservizi. Conviene controllare gli orari nel giorno concreto prima di prendere una decisione.

## Collegare l’assistente alla ricerca di CatCasa

Seguire la [guida in italiano](https://catcasa.io/ai?lang=it) e inserire questo URL in un client MCP compatibile con Streamable HTTP e OAuth.

```text
https://catcasa.io/api/agent/v1/mcp
```

Il [registro ufficiale](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0) riporta il nome `io.catcasa/rentals` e la versione 1.1.0. Il servizio richiede un account CatCasa e offre una quota gratuita. Le funzioni sono di sola lettura. Per confermare condizioni, costi e date bisogna aprire l’annuncio e verificare con il fornitore.

CatCasa · [Scheda tecnica](README.md) · [Tabelle e metodo](../README.md)
