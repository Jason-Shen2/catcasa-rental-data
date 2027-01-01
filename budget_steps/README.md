# Does raising a rent cap add more private rooms?

[Compare two budgets](https://jason-shen2.github.io/catcasa-rental-data/budget-steps/) · [Monthly count table](https://jason-shen2.github.io/catcasa-rental-data/budget-steps/counts.csv) · [Grouped observations](bins.json)

In Porto, raising a monthly ceiling from €700 to €800 brings ten more advertisements into budget. One is a private room, six are studios and three are apartments. In Tokyo, raising the ceiling from ¥70,000 to ¥80,000 adds 390 furnished apartments. The count of private rooms stays at 73.

## What the numbers measure

CatCasa observed the public long-term rental catalogue on 1 January 2027 from 11:53:53 to 11:53:54 UTC. The public listing set contained 36,741 ads. Two were short-term. Among the 36,739 long-term ads, 32,890 belonged to the 110 search areas with at least 30 long-term ads in the snapshot. Each included ad had a positive monthly asking rent. A separate cumulative count checked all 4,776 observed category and price combinations with a nonempty category in that area.

This is a point-in-time reading of the CatCasa catalogue. Provider updates happen at different times. The observation date does not establish when an ad was posted, last updated by a provider or available. Several ads can describe one building or similar units. Some rents are starting rates. Ask about move-in dates, fees, utilities and minimum terms before comparing offers. The sample cannot estimate a local market share, probability of finding a room, signed contract price or number of vacant homes.

- 104 search areas in Austria, Belgium, France, Germany, Italy, Portugal and Spain contained 31,376 EUR listings. The rent grid runs from €300 through €2,000 in steps of €100.
- Six search areas in Japan contained 1,514 JPY listings. Their separate grid runs from ¥30,000 through ¥130,000 in steps of ¥10,000. No amounts were converted.
- A search area is an exact filter key. For example, `alacant`, `alicante` and `alicante-alacant` give separate results. `barcelona` and `barcellona` are also separate keys. Do not add the rows to estimate unique housing in these cities.

## Reproduce a comparison

Look up `area_id` and both `monthly_ceiling_inclusive` values in the CSV. Use the same currency and room column. Subtract the lower count from the higher one. The difference counts ads strictly above the lower price and at or below the higher price. A zero is a measured count. Blank cells mark categories outside that market’s classification. `all_at_any_price` includes listings above the highest ceiling and repeats for each row of the area. Do not sum it across thresholds.

In `bins.json` the first value is the count at or below the first ceiling. The interior values count the subsequent disjoint intervals. The final value counts prices above the last ceiling. The public CSV has 1,938 rows with cumulative counts. The next increase shown by the tool is the first **tested** higher cap that adds an ad of the chosen type.

| Column | Meaning |
| --- | --- |
| `room` | A private bedroom. The kitchen or bathroom may be shared. |
| `studio` | A studio, counted separately in the European catalogue. |
| `apartment` | A European apartment grouped with units marked one-bedroom or multi-bedroom. |
| `furnished` | A furnished apartment as labelled by XROSS HOUSE in Japan. |
| `shared_room` | A shared bedroom as labelled by XROSS HOUSE in Japan. |

The three Japanese categories follow matching lines in the English, Japanese and Chinese descriptions. Links use category keywords. A provider label cannot establish a 1R or 1K layout. Live searches can return different counts as listings change. A search at an upper cap includes all matches at or below that amount.

## How often did the room count stay flat?

Each area contributes one pair for each adjacent step. The denominator in the last column is the number of steps that increased the total ad count. A step can add several types at once.

| Scope | Areas | Adjacent comparisons | Steps adding ads | Of these, no extra private room |
| --- | ---: | ---: | ---: | ---: |
| EUR | 104 | 1,768 | 937 | 423 |
| EUR areas with private rooms at any price | 101 | 1,717 | 919 | 405 |
| JPY | 6 | 60 | 36 | 27 |
| JPY areas with private rooms at any price | 5 | 50 | 30 | 21 |

The restricted rows are subsets. Do not add them to their parent rows. Steps within the same market share the same underlying ads. Treat these as descriptive counts of grid steps, with no independence assumption.

## Local checks

Run `python3 -B -m budget_steps.model` and `python3 -B -m budget_steps.verify` from the repository root. `python3 -B render.py` rebuilds the research site without a live listing feed. `node budget_steps/test.cjs` uses jsdom and axe-core to check the interaction and 26 accessibility rules. Charts are included and can be reproduced with `python3 -B -m budget_steps.cards --check` on macOS with Swift and the same system fonts.

The comparison runs locally in the page. A shared link includes the search key, lower and upper rent ceilings and selected category in its fragment. No sign-in or analytics script is required. The page and table publish aggregates only. No separate data licence is asserted here.

## Suggested citation

CatCasa, *Monthly asking rent ceilings by listing category in 110 search areas*, observed 1 January 2027, 11:53 UTC, [study and data](https://jason-shen2.github.io/catcasa-rental-data/budget-steps/#dataset). Include the search key, rent thresholds, currency, category and observation date with any figure.
