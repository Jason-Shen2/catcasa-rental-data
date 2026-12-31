# CatCasa rental data library

[Find a rent figure](https://jason-shen2.github.io/catcasa-rental-data/rent-library/) · [Fourteen studies](https://jason-shen2.github.io/catcasa-rental-data/rent-library/#tables) · [CSV index](https://jason-shen2.github.io/catcasa-rental-data/rent-library/tables.csv) · [JSON-LD catalog](https://jason-shen2.github.io/catcasa-rental-data/rent-library/catalog.jsonld)

## What the reader can do

Choose a country, search area and type of home. The reader displays the middle half of monthly asking rents, the median, number of ads, observation date and exact filter keys. The two ends of the band are the lower and upper quartiles. A single marker with no band means the quartiles coincide. The chart has its own scale for each group. The text and CSV contain the amounts.

Copying a figure adds the original Atlas page, table and group keys. Each one-row CSV export preserves the source columns and values, including the original area label. The displayed area can be translated. For example the selection [Milano, private bedrooms](https://jason-shen2.github.io/catcasa-rental-data/rent-library/#rent=IT/milan/room) returns the key `IT/milan/room` across languages. The fragment specifies a selection on the device. Each language has one canonical page and one preview image for its initial example. Sharing a selection does not create a new page. The paper list and the initial example remain available with scripting disabled.

## How to read the numbers

The [26 December 2026 Rent Atlas](https://catcasa.io/en/rent-atlas) observed long-term ads at 14:03:51.896 UTC. The [source file](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv) and [source notes](https://catcasa.io/rent-atlas-data/2026-12-26/all.meta.json) give the snapshot and its boundaries. The reader uses the 265 euro groups from `rent_fit/eur.csv` plus the two yen groups in `library/sources.json`. There are 194 search area keys and 267 published groups, each with at least ten ads. The sum of group counts is 32,527. Prices are denominated in EUR or JPY. No currency conversion is applied. Quartiles use linear interpolation.

An ad is counted by listing ID. A dwelling can have multiple ads. Search areas may overlap, and similarly named area keys are retained separately. In particular, check both `barcelona` and `barcellona`. Private bedrooms can share facilities. Studios are separate from apartments with one or more separate bedrooms. In Tokyo only 73 private bedroom and 21 shared bedroom ads enter this table. The current Tokyo search opens all long-term types. Other market links request the matching category. Ads and availability can change after the observation. Confirm dates, deposits, charges and any starting price with the provider.

## Cite a study

Each study has an expandable reference in the language of the page. An editor can also download the whole set in [BibTeX](https://jason-shen2.github.io/catcasa-rental-data/rent-library/references/all.bib) or [CSL JSON](https://jason-shen2.github.io/catcasa-rental-data/rent-library/references/all.json). Both are [formats supported by Zotero](https://www.zotero.org/support/kb/importing_standardized_formats). Choose one format to avoid duplicates.

Each file uses the English title, corporate author and original study URL. All fourteen studies were published in 2026. The observation day appears separately in the note. The two December 30 datasets cover minimum rental periods and Milan metro filters. Source refreshes were incomplete for both. Neither table confirms availability. The minimum period data use the displayed Spacest offers. The metro counts use the public room filter across the Milan catalogue.

The 31 December additions answer two distinct questions. The [Japan table](https://jason-shen2.github.io/catcasa-rental-data/rent-library/#japan) gives starting rents, with furnished units and bedroom ads kept apart. The [campus table](https://jason-shen2.github.io/catcasa-rental-data/rent-library/#distance) compares the median of advertised monthly rents in straight-line distance bands. An outer band can be more expensive. Public institutions supply reference addresses. Their sites do not imply an endorsement of this library.

## Source and reuse

Each study has its own date, filters and method. The table index lists UTF-8 CSV URLs, byte lengths, row counts without the header, field names and SHA-256 hashes of the original files. The index includes two direct CatCasa downloads and 27 other files on this research site. Study filters use the country where the rental search takes place. Overlapping sets, modelled examples, grant scenarios and coverage tables cannot be combined to estimate housing stock.

When citing a figure include CatCasa, the study, observation date, area key, category, count, currency, metric and the original URL. Cite the underlying study and any other sources used. Check the terms of the source before reuse. Publication of an index does not grant redistribution rights. The repository's original citation file applies to the tables from 17 December.

## Reproduce

Use Python 3.10 or newer from the repository root. The checked-in charts are sufficient for a normal build.

```sh
python3 -B render.py
python3 -B verify.py
python3 -B -m library.verify
```

With Node.js, jsdom and axe-core available, `node library/sections.cjs` also verifies fragment switching, study filters and the controls with and without JavaScript.

The library check reads local files. It checks the fields of every single-row CSV export in 12 languages, data file hashes for the 27 repository tables, external checksums in the index, labels, exact filter URLs, language links, preview image dimensions, catalog, sitemap and Atom membership. To redraw the charts on macOS with Swift and CoreText, run `python3 -B -m library.cards` before rendering. The script reuses the drawing routines from `term_budget/chart.swift`.

Before updating a study, verify its observation time, scope, primary source and file digests. Preserve previously cited data at the original URL and name a new snapshot explicitly. Any new area, currency or filter type requires checking the corresponding search route and the published text.
