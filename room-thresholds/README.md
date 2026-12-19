# What an extra €50 in monthly rent covers in eight European cities

**CatCasa research note · 19 December 2026**

[One-page PDF](catcasa-room-budgets-2026-12-19.pdf) · [City counts in CSV](room-thresholds.csv) · [Offline checks](check.py) · [Study method](https://jason-shen2.github.io/catcasa-rental-data/methods.html)

Across 181 room ads, 113 met a monthly asking-rent ceiling of €700. Raising the ceiling to €750 added 15 ads. Moving from €750 to €800 added 26. Rome and Florence accounted for 19 of that second group.

| Monthly asking rent | Ads in that band | Total at or below the top of the band |
|---|---:|---:|
| Up to €700 | 113 | 113 |
| Above €700 to €750 | 15 | 128 |
| Above €750 to €800 | 26 | 154 |
| Above €800 | 27 | 181 |

## How much information does a median leave out?

Rome and Madrid each had a median advertised room rent of €750. In Rome, an extra €50 beyond that amount took the count from 22 to 34 out of 41 ads. The Madrid count stayed at 6 out of 11. The same budget change made no difference in Porto or Valencia for another reason. Every eligible room ad in those two cities already fell within €700.

The results describe the listings in one catalogue. They do not measure citywide supply, typical rents paid by tenants, occupancy or how much a landlord could charge. A household with €800 to spend on rent and bills would need to reserve any separately charged bills before selecting a rent ceiling.

## Which ads were included?

On 19 December, from 08:34:29 to 08:34:47 UTC, CatCasa repeated the check on the eight euro-denominated cities with at least eight eligible room ads in the [17 December study](../docs/data/asking-rents.csv). It used its public long-term room search in Florence, Lisbon, Madrid, Milan, Padua, Porto, Rome and Valencia.

The searches returned 188 records. Seven Milan results had no city value and were excluded. Each remaining ad ID had the requested city and type, a positive monthly rent in euros, a public listing URL in the sitemap and no demo flag. The sitemap listing ID set matched at the start and end. All 181 eligible ad IDs were distinct and came from one supplier, Spacest, through CatCasa. The study used only the CatCasa catalogue. No supplier pages were queried for this update.

Each city's count, median and three threshold counts matched the [earlier budget table](../docs/data/budget-counts.csv) and asking-rent table. Identical aggregate results do not show that individual ads stayed the same. Availability, minimum stays and extra charges were not checked.

## Reproducing the comparison

Run `python3 room-thresholds/check.py` in the repository root. It compares the 19 December aggregate table against the two previous CSV files, recalculates the bands and checks the totals. It does not need an internet connection or individual rental records.

All price columns use euros per month. The three `at_most` columns include their upper limits. The `over_700_to_750` and `over_750_to_800` columns exclude their lower limits. The final column counts only rents above €800. Different cities have different sample sizes. The pooled counts weight each eligible ad once.

When citing the result, please include CatCasa, the 19 December 2026 observation date, the eight-city sample of 181 room ads and the two ceilings being compared.
