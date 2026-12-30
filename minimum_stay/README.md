# How minimum rental periods change the shortlist

[Compare two areas](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/) · [租期与月租一起比较](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/zh/) · [CSV](../docs/minimum-stay/minimum-stay-2026-12-30.csv)

## How much difference does one month make?

In the Bologna search area, 341 room ads asked €800 a month or less. The minimum stay was at most five months in 168 of them. At six months the count reached 322. Changing the rent limit alone to €900 would have put 172 ads within both limits for five months.

That distinction matters if classes last five months and travel dates are fixed. Ask which dates the lease covers, when the keys can be returned, and how much you will be billed for the last month. Paying for six months can cost more than paying a higher monthly amount for five. The comparison shows the number of ads that meet each condition. It does not calculate a final bill or recommend extending a contract.

## What was counted

CatCasa observed the public listings shown on its website at **2026-12-30 06:08:49 UTC**. Of 36,736 published ads, 35,073 were long-term Spacest entries priced in euros in Austria, Belgium, France, Germany, Italy, Portugal and Spain. Source updates were incomplete at the time. The observation reflects the site as displayed, with different refresh dates across ads. It does not establish current availability or a single synchronized provider inventory.

We grouped ads by the site's exact area filter and the provider's category of room, studio or apartment. Groups with fewer than 30 ads before any rent or duration filter were omitted. The 119 remaining groups cover 90 area keys and 29,988 ads. All included ads had a positive minimum stay in whole months. One entry outside these groups lacked that field. We did not infer a duration from descriptions. One property may have several ads. A room category does not guarantee sole use of every facility. Check the actual layout and floor plan.

| Country | Qualifying groups | Ads |
| --- | ---: | ---: |
| Austria | 1 | 368 |
| Belgium | 2 | 97 |
| France | 31 | 3,569 |
| Germany | 14 | 2,042 |
| Italy | 33 | 9,583 |
| Portugal | 11 | 4,199 |
| Spain | 27 | 10,130 |

These totals reflect one provider's mix on CatCasa and the group threshold. No inference about national rental supply follows from the difference between countries. Filters including `alacant`, `alicante` and `alicante-alacant` are deliberately kept separate. The same applies to `barcelona` and `barcellona`. Area keys are useful for repeating a search and may overlap geographically.

## How to read the file

[The public CSV](../docs/minimum-stay/minimum-stay-2026-12-30.csv) and [the build input](brackets.csv) have identical bytes. Each row describes a group and one inclusive monthly rent ceiling in euros. The 13 fixed ceilings run from €400 to €2,500. A fourteenth row, `all`, removes the ceiling. Rows are cumulative and must not be summed across ceilings or durations.

- `observed_utc` is the website reading time. `country_code`, `area_id`, `area_label` and `listing_type` identify the group.
- `monthly_cap_eur` and `ads` give the chosen ceiling and the number of ads at or below that rent. Water, energy, fees, deposits and other expenses are outside this test.
- `minimum_le_5m` counts those ads with a stated minimum of at most five months. The same test is applied at each whole month from 1 through 12.
- `minimum_missing` counts ads without a usable minimum. It is zero in all included groups. Subtract the selected cumulative count and any missing entries from `ads` to find the number requiring a longer stay.

The two changes in each comparison start from the same selected conditions. Changing the duration holds the rent ceiling fixed. Changing the ceiling holds the duration fixed. Do not add the differences. The comparison does not test a maximum term, exact arrival date, occupancy, eligibility or whether the ad is still available.

## Reproduce the Bologna comparison

```python
import csv
from pathlib import Path
with (Path('minimum_stay')/'brackets.csv').open(encoding='utf8') as source:
    example = {r['monthly_cap_eur']: r for r in csv.DictReader(source)
               if r['area_id']=='bologna' and r['listing_type']=='room'}
a, b = example['800'], example['900']
assert (int(a['ads']), int(a['minimum_le_5m']), int(a['minimum_le_6m'])) == (341, 168, 322)
assert int(b['minimum_le_5m']) == 172
```

This repository contains aggregates only. The table was independently checked by grouping listings into rent and duration bands before adding the cumulative counts. The CSV can be used to reproduce the comparisons, but a later public search will not reconstruct the frozen provider data. Check the terms of the original sources before redistributing content.

## Opening the research from a city

A directory link supplies just the first area and home type. It opens a five-month comparison with no price ceiling. The second area uses the same category, preferring the same country and then the largest eligible group by ad count. For example, [Lecco](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/it/#compare/lecco.room) has 55 room ads whose minimum is six months. A zero count for five months does not mean that Lecco has no rentals.

## Keeping the lease length when opening listings

[Try four months in Valencia and Madrid](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/es/#compare/valencia.room/madrid.room/4/800). The two cards show counts from the dated sample. Each card also offers two ways to continue the search.

- **Examples for this stay** opens a [city calculation](https://catcasa.io/es/valencia?term=long&max=800&types=room&rentMonths=4#rent-budget) using the exact area, rental category, one to twelve months and optional rent ceiling. The examples use the current public catalogue. They can include providers outside the study. A longer minimum is flagged without a total. Where a minimum is missing, check with the provider before relying on an estimate.
- **Rental map** carries the area, category and price ceiling. The map cannot check the lease length. It may show a different set of listings.

The output language appears beside each link. The shared URL contains both groups, the number of months and the rent ceiling in its fragment. Only the selected group's search settings go into its link. No move-in date, name, address or income is requested. Check actual dates, charges and availability with the provider.

Run `python3 -B render.py` and `python3 -B -m minimum_stay.verify` from the repository root. With jsdom available, run `node minimum_stay/test.cjs` for interactive checks. The 12 static share charts are included. To redraw them from the same data on macOS with Swift, run `python3 -B -m minimum_stay.cards`.

## Suggested citation

CatCasa, *Minimum rental periods for students in Europe*, 30 December 2026. Public Spacest listings on CatCasa, 90 search areas, 119 groups, 29,988 ads. [Methodology and multilingual tool](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/#data). Include the area key, type, monthly ceiling and duration for any individual count.
