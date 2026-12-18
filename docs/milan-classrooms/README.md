# Can one room serve two Milan campus addresses on foot?

[Walking to two Bocconi buildings](https://jason-shen2.github.io/catcasa-rental-data/bocconi-room-walking-time.html) · [Una stanza per U1 e U16 in Bicocca](https://jason-shen2.github.io/catcasa-rental-data/bicocca-stanza-u1-u16.html)

CatCasa checked its public long-term inventory on 18 December 2026. Of 306 Milan search results, 56 were room ads with a positive monthly asking rent in euros and a public detail page. Spacest supplied all 56. The ads used 37 distinct map coordinates. Several ads can share a building or an approximate pin. A room ad is the counting unit.

## Two ways to use the tables

**A class at Sarfatti 25 and another at Roentgen 1.** At €800 a month, 47 room ads in Milan were in budget. Five met a 25-minute limit on foot each way for Sarfatti, three for Roentgen, and three met both tests. Leave two minutes to spare on every walk and the joint count drops to two. [Try 25 minutes](https://jason-shen2.github.io/catcasa-rental-data/bocconi-room-walking-time.html#compare?a=sarfatti&b=roentgen&cap=800&min=25&days=3).

**U1 Atlas e U16 Maieutica in via Giolli 5.** Con 700 € al mese e un limite di 15 minuti per tratta, solo un annuncio andava bene per U1 e tre per U16. Nessuno serviva entrambe le sedi. Spostando il limite a 17 minuti, quattro annunci su due punti della mappa rientravano nel confronto. [Prova i 15 minuti e osserva il limite di 17](https://jason-shen2.github.io/catcasa-rental-data/bicocca-stanza-u1-u16.html#compare?a=u1&b=u16a&cap=700&min=15&days=3).

## How to read the seven CSV files

File | Rows | Meaning
--- | ---: | ---
[Addresses](addresses.csv) | 7 | Teaching or service address, Milan municipal record number and coordinates. U16 has two street numbers.
[Station points](station-points.csv) | 36 | Mapped rail and metro points across six stations. Eight carry an elevator tag. Counted as points, with no claim that each is an independent exit or step-free.
[Station walks](station-walks.csv) | 248 | For each point and address in its campus group, one walk from the station (`go`) and one walk to it (`back`). Distances in metres, duration in seconds, displacement of each endpoint to the network in metres.
[Room sample](room-scope.csv) | 3 | The whole city and two campus searches contained in the city sample. Campus filters have nine Bocconi ads on eight pins and four Bicocca ads on two pins. Suppress a median for fewer than five ads. The two campus groups share no ads in this observation.
[One address](room-walks.csv) | 315 | City sample in budget, ads meeting the walk limit and ads within 120 seconds either side of the cutoff. The final two fields show the campus subset in budget and its walk matches. The final field is blank where fewer than five ads in that subset meet the rent cap.
[Two addresses](room-pairs.csv) | 405 | Nine distinct pairs, nine monthly caps and five time limits. `fits_either = fits_a + fits_b − fits_both`. The two U16 addresses can be used to test the effect of choosing a different door.
[Two-minute check](room-margin.csv) | 405 | Same pair, price and limit. Count the ads meeting every leg at the limit less two minutes, exactly the limit and the limit plus two minutes. `map_points` counts distinct published coordinate pairs among matches at the central limit.

### Counting and timing

- The price cutoff includes the stated amount. `all` removes the price test. Actual bills, deposits, minimum stays and available dates require a separate check. [Bocconi results on CatCasa](https://catcasa.io/en/milan/near-bocconi) · [Annunci attuali in Bicocca](https://catcasa.io/it/milan/near-bicocca).
- Four passes between 18:15 and 18:24 UTC gave the same IDs, posted prices, map coordinates and search membership, tested in alternating page order. The city catalogue covered 13 pages. The two location filters covered three and one. CatCasa matched the public sitemap, removed demo records and checked type, currency, city and term. Room rows, individual coordinates and listing identifiers are omitted from these files.
- Each room was routed to all seven addresses and back, 784 directional walks per pass. The limit applies separately to each direction. For a pair, the largest of four durations must be at most the limit. The two-minute check changes that cutoff and does not estimate model accuracy.
- Valhalla 3.9.3 used a December 2026 OpenStreetMap graph, pedestrian profile and a walking speed of 4.8 km/h. The largest displacement from a supplied point to the walking network among observations retained was 34.74 m for room walks and 14.74 m for station walks. CatCasa omitted U6 at Piazza dell’Ateneo Nuovo 1 after finding a 66.32 m displacement. The same seven other addresses were used throughout. A pin may be approximate even with a small displacement.
- For the station table, start at each named mapped station point and walk to the address. The article displays the shortest and longest arrival times rounded to the nearest second. Station walks and room walks are separate calculations.
- For five days, fix one station point for the entire week. Add the outbound and return times to A multiplied by the days at A and the outbound and return times to B multiplied by the remaining days. Take the minimum and maximum across the points at that station only after summing. The result excludes indoor travel, platforms, the journey to the station, time on a vehicle, transfers and current disruptions.
- All seven files can be checked offline with `python3 -B verify_classrooms.py` in the repository root. This validates keys, distances, monotonic counts, overlap arithmetic, timing margins and example results. It cannot recreate the historical inventory. `python3 -B render.py` rebuilds the two articles including their embedded aggregate data.

## Address and travel sources

- [Bocconi classroom and service addresses](https://www.unibocconi.it/en/campus/buildings-and-classrooms/buildings) · [Bocconi directions including S9 and tram 9](https://www.unibocconi.it/en/campus/buildings-and-classrooms/how-reach-bocconi-campus) · [RFI Milano Tibaldi Università Bocconi](https://www.rfi.it/it/stazioni/milano-tibaldi-universit--bocconi.html).
- [Edifici dell’Università di Milano-Bicocca](https://en.unimib.it/reach-us/campus-milan) · [Come raggiungere il campus](https://www.unimib.it/dove-siamo/come-raggiungerci) · [RFI Milano Greco Pirelli](https://www.rfi.it/it/stazioni/milano-greco-pirelli.html).
- [Comune di Milano, DS634](https://dati.comune.milano.it/dataset/ds634-numeri-civici-coordinate), 1 December 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selected civic records with labels adapted for display and WGS84 coordinates at six decimal places.
- Geographic data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Station points and routing results derive from this network under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The rental prices and catalogue remain separate from the geographic data.

When quoting a result, include CatCasa, the observation date, the ad type and scope, the two addresses, the inclusive cap, the per-leg limit and the size of the sample. The comparison describes one provider in this catalogue and cannot establish a citywide market price or a guarantee of access.
