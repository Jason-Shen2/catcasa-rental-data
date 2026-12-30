# Milan room listings by metro line

[English](https://jason-shen2.github.io/catcasa-rental-data/metro/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/metro/it.html) · [中文](https://jason-shen2.github.io/catcasa-rental-data/metro/zh.html) · [Download the 352 aggregate counts](https://jason-shen2.github.io/catcasa-rental-data/metro/milan-room-lines-2026-12-30.csv)

At a monthly limit of €650, 392 listings matched M1 and 256 matched M2 in CatCasa’s 30 December 2026 catalogue. The combined search returned 524. The overlap was 392 + 256 − 524 = 124. If you already checked M1, looking on M2 would therefore add **132** listings. The other options from M1 added 111 on M3, 76 on M5 and 44 on M4. Each compares one further line with the same starting line. Never sum those four gains.

## What the numbers mean

* The 30 December table uses the public Milan long-term room filter across the catalogue. Each of the five lines is a search filter. A match on any selected line counts once per listing ID. A listing can match multiple lines. Door-to-door travel time and a short walk to a station are separate questions.
* Counts were collected from 09:52:56 to 09:55:52 UTC. A separate check combined listing IDs for the city and five individual lines at each budget. It reproduced all 352 totals. Only aggregate counts are published here.
* Source refreshes were incomplete. Prices, dates and availability require confirmation. Two listings can describe the same dwelling. Expenses beyond monthly rent are outside these ceilings. Map links open the current catalogue, which can change.
* The December 17 archive uses a narrower Spacest sample and has its own downloads. Its definitions and dates differ. Comparing the two editions as a time series would be misleading.

## Use and reproduce

The CSV records the inclusive monthly maximum in euros or `all` without a ceiling. `city` applies no line filter. A plus sign means a union of lines, for example `M1+M2`. Ten ceilings and one uncapped search give eleven sets of 32 counts. [An example of the public count endpoint](https://catcasa.io/api/browse?view=count&city=milan&term=long&types=room&max=650&lines=M1%2CM2) returns the current count.

Run these commands at the repository root with Python 3.9 or later, with assertions enabled. The second command checks both editions, all complement bins, charts, internal destinations and machine-readable metadata. The JavaScript exercise needs Node and jsdom. Neither check fetches the live catalogue.

```sh
python3 -B render_metro.py
python3 -B -m metro_search.verify
node metro_search/test.cjs
```

On macOS with Swift and Core Text, `python3 -B -m metro_search.cards` redraws the PNGs. The December 30 file has SHA-256 `9286fe7a7b812cfb5e7e2075e867f5df6cd633586b59eb41ef38d93e7d628564`. Unversioned links such as `#line=M2&rent=650` keep their original December 17 context. Shared calculator settings include `sample=17` or `sample=30`. A clean URL opens the newer sample.

Suggested citation — CatCasa, *Milan long-term room listings by metro line and monthly rent limit*, 30 December 2026, [counts and method](https://jason-shen2.github.io/catcasa-rental-data/metro/#milano-20261230). Include the budget, chosen lines and observation date when quoting a figure.
