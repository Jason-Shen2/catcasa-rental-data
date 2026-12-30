# Compare a monthly rent limit across European search areas

[English](https://jason-shen2.github.io/catcasa-rental-data/rent-fit/) · [中文](https://jason-shen2.github.io/catcasa-rental-data/rent-fit/zh/) · [Five example limits](../docs/rent-fit/budget-thresholds.csv)

This study uses a single [CatCasa public catalogue snapshot](https://catcasa.io/en/rent-atlas#method) from 26 December 2026 at 14:03 UTC. Out of 267 published housing groups, 265 used the euro. Their 32,433 ads covered 193 search filters across Austria, Belgium, France, Germany, Italy, Portugal and Spain. The [full source CSV](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv) also includes two Tokyo groups in yen. [Metadata, definitions and checksums](https://catcasa.io/rent-atlas-data/2026-12-26/all.meta.json) identify the original files.

Each group contains at least ten distinct ad IDs. One home can have more than one ad. Areas can overlap or have similar names. The selected menu item identifies a particular search filter. The code preserves each exact area ID, including separate entries for Barcelona and Barcellona. The samples cover asking rents reported in the catalogue. They do not measure current vacancies or the prices of signed leases.

For a €700 monthly limit, 115 of 154 private-room groups had a median at or below the limit. Another five had a lower quartile within it and a higher median. No frequency of individual ads at that limit is inferred. P25, the median and P75 are linearly interpolated at position (n − 1) × p in a sorted zero-based array.

## Reproduction

Use Python 3.9 or newer from the repository root. The included [EUR subset](eur.csv) keeps all 265 original euro rows in source order. The source CSV SHA-256 is `c6eeba3648f7e14bf1c89e1ad39d9ae8084751e6fe8313a50ad97470062ba5b4`.

    python3 -B rent_fit/build.py
    python3 -B rent_fit/verify.py

If you have saved the full original as `all.csv`, pass `--atlas all.csv` to the verifier. It compares the source hash and every selected field. The examples count how many area filters reach a quartile at a given limit. The thresholds include exact matches. The HTML contains all rows, so reading them needs no scripts. To reproduce the charts with CoreText on macOS, run `swift rent_fit/chart.swift docs/rent-fit`.

For the optional offline interaction tests, make jsdom 26.1.0 available to Node 22 and run `node rent_fit/verify-ui.cjs`. The tests evaluate only the local script. They exercise both languages, five thresholds, search aliases, validation, exact prices, the no-script tables and 530 search links.

## Reader inputs

The calculator divides non-refundable one-off costs across the billed months. The monthly limit in cents is the floor of ((budget − separate bills) × months − one-off fees) ÷ months. A refundable deposit still requires cash. The comparison does not model the timing of payments.

No cookies, storage or analytics are used by the calculator. It does not save or submit the budget components. Opening a filtered listing link sends the chosen rent limit, housing type, term and language with the destination area to CatCasa. Opening a [rent example](../lease_bridge/README.md) also carries the selected number of months if it is between 1 and 12. Neither action includes individual bills or fees. The historical table has its own independent country, sample-size and text filters. Links to universities explain the cost items in their respective programmes. CatCasa provides the rental sample.
