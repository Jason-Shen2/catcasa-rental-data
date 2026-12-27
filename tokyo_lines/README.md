# Tokyo furnished apartment searches by train line

[English](https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/ja/) · [中文](https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/zh/) · [All 7,590 comparisons](../docs/tokyo-lines/tokyo-line-pairs.csv)

At a starting rent of ¥80,000 a month or less and a ten-minute station walk, 15 ads matched the Yurakucho Line and 14 the Fukutoshin Line. The overlap was 13. Searching both returned 16 different ads. Keeping the rent limit and allowing 15 minutes returned 37. These are city-filter totals. They do not measure door-to-door journeys or availability at any campus.

## Source and coverage

CatCasa counted public long-term Tokyo-area ads at 16:14 UTC on 27 December 2026, which was 01:14 on 28 December in Japan. Of 1,049 long-term ads, 955 were XROSS HOUSE ads with the explicit furnished apartment description. The matching [live catalogue](https://catcasa.io/cities/tokyo?term=long&query=furnished+apartment&lang=en) changes over time. Shared and private bedrooms were excluded. The category does not identify a floor plan.

Use the lowest advertised monthly rent in JPY before extra charges. A line matches when a station in the ad lists that line and the same station meets the walking limit. A second station can meet the second line's test. Deduplicate by ad ID within and between lines. A property can have multiple ads. Of 955 ads, 695 had station information, 265 had multiple lines and 692 matched at least one of the 23 lines with at least 10 ads before applying limits. The other 260 without station information count towards the area total only when the walk is unrestricted.

The [aggregate input](counts.json) contains no addresses, contacts or individual listing IDs. Each matrix uses the order in `roster`. The diagonal counts ads on one line and off-diagonal cells count intersections. The `controls` array holds 180 direct union counts for six pairs under 30 sets of limits. New searches do not recreate a past snapshot. The published aggregates let readers reproduce the comparisons without access to individual listings.

## CSV columns

| Field | Definition |
| --- | --- |
| `observed_utc` | Snapshot time in UTC |
| `max_yen`, `walk_minutes` | Inclusive upper limits. Empty fields mean unrestricted. |
| `area_ads` | All matching ads in the Tokyo filter before selecting lines |
| `with_station`, `covered_by_23` | Area matches with usable station information and matches on any of the 23 selected lines |
| `a_code`, `a_name`, `b_code`, `b_name` | Line abbreviations used here and Japanese names for search. Pair order follows the roster. |
| `ads_a`, `ads_b` | Counts separately for each line |
| `only_a`, `both`, `only_b` | Counts in three mutually exclusive groups. Adding B after A yields `only_b` additional ads. |
| `union` | `ads_a + ads_b − both`, counting each ad ID once |

There are 253 pairs, six rent settings and five walking settings. Different rows may include the same ads. Avoid adding the rows. When reversing a pair, swap the two line columns and the two exclusive counts.

## Check the release

From the repository root, use Python 3.9 or later.

    python3 -B tokyo_lines/build.py
    python3 -B tokyo_lines/verify.py

Run `python3 -B render.py` to regenerate the full index, feed and sitemap. To redraw the three share charts on macOS, run `swift tokyo_lines/chart.swift docs/tokyo-lines`. The optional offline UI test uses Node 22 and jsdom 26.1.0. Run `node tokyo_lines/verify-ui.cjs` with that dependency installed. The input SHA-256 is `3e4d3255fa3ecd590618812e2eda1e446f55d3c9ac148ad941dd36935878b35e`.

The selected line codes, rent cap and walking limit can be shared in the URL fragment. This calculator stores no cookies or personal details and makes no background search requests. Opening a CatCasa search link sends the selected filters and language to CatCasa. The university route links describe one end of each commute, independently of the rental figures.
