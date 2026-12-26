# Room or studio for a semester?

[Try the tool](https://jason-shen2.github.io/catcasa-rental-data/studio-or-room/) · [Read the table](../docs/studio-or-room/studio-room.csv) · [Get the machine-readable results](../docs/studio-or-room/studio-room.json)

In Porto, 188 room ads had a median monthly asking rent of €500. The median for 96 studio ads was €1,327.50. In Lisbon the same figures were €570 for 3,036 rooms and €1,150 for 136 studios. A student comparing the two room medians would budget €350 less over five months in Porto. A student comparing studio medians would budget €887.50 more. Both calculations leave bills out.

A median difference compares two separate samples. For a more concrete decision, put two actual quotes into the calculator. Add only the recurring charges missing from each quoted rent. The form runs in the browser. The share link carries the area only. Use the [move-in budget calculator](https://catcasa.io/en/guides/rent-comparison) to check one-off costs and refundable deposits as well.

## Scope

CatCasa recorded its long-term catalogue at 14:03 UTC on 26 December 2026. The table covers every search area with at least 30 positive euro asking rents in each of two categories, private rooms and studios. It counts distinct public ad IDs per area and category. The same home can appear in multiple ads. Locations, amenities and provider coverage differ between groups. These data cannot establish signed rents, vacancy, market trends or the price of extra privacy for two otherwise identical homes.

CatCasa calculates percentiles by linear interpolation at zero-based position (n − 1) × p after sorting prices. This study subtracts the room median from the studio median and the room 75th percentile from the studio 25th percentile. A positive second difference separates the middle halves of the two samples. Some individual prices could still overlap.

## Check the data

Run these commands in the repository root with Python 3.9 or newer. The first command checks the delivered page and downloads against the local aggregates. The last two check every qualifying group against the dated [public rent atlas CSV](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv).

```shell
python3 -B studio/studio_compare.py
curl --fail --location https://catcasa.io/rent-atlas-data/2026-12-26/all.csv --output /tmp/catcasa-atlas-20261226.csv
python3 -B studio/studio_compare.py --atlas /tmp/catcasa-atlas-20261226.csv
```

To rebuild the table, JSON and HTML, run `python3 -B studio/studio_compare.py --write`. The full site build also generates these files. The social chart is prebuilt. It can be regenerated on macOS with `swift studio/chart.swift studio/source.json docs/studio-or-room/porto-lisbon.png`.

Cite CatCasa, *Room or studio?*, 26 December 2026, [study and data](https://jason-shen2.github.io/catcasa-rental-data/studio-or-room/). Mention the search area, ad type and sample size for any figure used.
