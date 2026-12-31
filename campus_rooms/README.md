# Does a room cost less a little farther from campus?

[English](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/de/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/es/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/fr/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/it/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/pt/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/zh/)

On 31 December 2026 the median monthly asking rent near Lyon 2 fell by €80 when the search moved from within 2 km to the 2–4 km band. Around Palazzo Poggi in Bologna, it rose by €80. The table shows how much those comparisons change when several rooms share one point on a map.

| University reference | Inner ads / pins | Outer ads / pins | Median by ad, inner → outer | Median by map point, inner → outer |
| --- | ---: | ---: | ---: | ---: |
| [Lyon 2, Berges du Rhône](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/fr/#lyon-700) | 93 / 65 | 197 / 126 | €625 → €545 | €607.50 → €545 |
| [Bologna, Palazzo Poggi](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/it/#poggi-700) | 284 / 63 | 63 / 23 | €650 → €730 | €670 → €720 |
| [Rome, Sapienza](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/it/#roma-700) | 68 / 19 | 91 / 24 | €830 → €620 | €825 → €770 |
| [Porto, FCUP DCC](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/pt/#science-500) | 96 / 18 | 55 / 12 | €505 → €500 | €504.75 → €511.50 |

## What the figures measure

CatCasa counted 22,048 Spacest long-term private-room ads denominated in euros in seven national catalogues, from 11:30:10 to 11:30:52 UTC. Only three matching ads were available in Austria. We used 19 documented academic locations in the other six countries. Every row gives the name and source of its university reference point. Ten use [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) coordinates (CC0) with revision numbers. The other nine use coordinates published by the universities.

For each site, consider ads in the same country, including across city boundaries. Compute the Haversine distance to its published point with the reference rounded to six decimal places and Earth radius 6,371.0088 km. The inner band includes 2 km. The outer band starts just beyond 2 km and includes 4 km. Each row needs at least 20 ads and 10 distinct pins. Where one band fell short, we show a single group within 4 km if it cleared both thresholds. Five sites have this wider group. Catchments overlap. Adding the rows double-counts ads.

Take the midpoint of the two central values for an even sample. For the map-point comparison, group ads within each band by latitude and longitude rounded to four decimals with JavaScript `toFixed(4)`. Take the median rent at each point, then the median of those medians. A point is only a grouping key. It may cover several buildings or several rooms. An ad may be stale or repeated.

[CSV](../docs/campus-rooms/campus-rooms.csv) · [JSON with notes](../docs/campus-rooms/campus-rooms.json) · [Comparison script](compare.py)

* Each row is one site and band. Amounts are monthly asking rents in EUR. Check dates, included costs and the actual route before using them for a decision.
* `ads_le_700` and `pins_le_700` count ads and distinct points with at least one ad at €700 or less. Each of the six caps is cumulative. The amount columns use the full band.
* The 1.8 and 2.2 km columns show the inner median if that boundary moves by 200 m. A blank means the row is inapplicable or too small. It never indicates zero rent.
* Search links drop distance and can include other providers. A button explicitly indicates when the catalogue had no matching rooms at that cap and opens without a price filter.

## Reproduce the comparison

Run `python3 -B campus_rooms/compare.py` from the repository root. It reads the published CSV with the Python standard library. It calculates the outer median minus the inner one for each of the 14 pairs. The two ways of weighting agree on the direction in 11 cases.

| Unit with equal weight | Lower farther away | Higher farther away | Equal |
| --- | ---: | ---: | ---: |
| Ad | 8 | 5 | 1 |
| Map point | 7 | 6 | 1 |

For the UB historic building in Barcelona, a higher outer median becomes a tie. At Técnico Alameda in Lisbon a tie becomes a higher outer median. For the FCUP DCC in Porto the sign changes from −€5 to +€6.75. This describes a specific set of ads. It cannot identify the effect of moving a given room farther from campus.

`python3 -B render.py` renders the study from grouped values, `python3 -B -m campus_rooms.verify` checks data, metadata and links, and `python3 -B -m campus_rooms.cards --check` compares the charts on macOS with Swift. Test the controls with `node campus_rooms/test.cjs` (jsdom) and the accessibility checks with `node campus_rooms/access.cjs` (jsdom and axe-core). No addresses or individual listing records are included. Ad-level medians and distances cannot be reconstructed from this export.

Suggested credit — CatCasa (31 December 2026), [Monthly room rents near 19 European university sites](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/), Spacest private-room asking rents in the CatCasa catalogue.
