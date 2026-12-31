# What happens to a lower rent when the deposit changes?

[Read the comparison](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/) · [Try two quotes](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/#compare) · [Download the tables](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/#data)

CatCasa recorded the public rental catalogue shown on its own website on 31 December 2026. The observation ran from 21:36:30 to 21:36:49 UTC. Of **71,524** comparable links to ads at lower rents, **21,160 (29.6%)** led to a higher sum of one month's rent and the full deposit. Another 50,188 led to a smaller sum and 176 to the same sum. The extra amount reached €500 in 5,854 comparisons.

The practical question is how much to set aside if both amounts have to be paid together. A deposit may be refunded, split into instalments or due on a different date. The figures omit taxes, utilities, commissions, reservation fees, refunds, prepaid rent and partial months. Check the payment dates, location, availability and terms for each address.

## A worked example

In the fictional quotes in the calculator, A asks for €820 a month and a €650 deposit. B asks for €770 a month and a €1,100 deposit. The €50 monthly saving on B comes with an extra €450 in the deposit. Adding one month and the deposit gives €1,470 for A and €1,870 for B. At five months the two figures are €4,750 and €4,950. If the stay lasts nine months without a deposit refund, the two running sums meet at €8,030. A full refund of both deposits would change that comparison. Changing the example values stays in your browser.

## What the study counted

- An observation is a directed link from a starting ad to one cheaper alternative. A starting ad can have up to three alternatives. An alternative can appear on many starting pages. Each link counts once, regardless of the language of the page. The figures do not measure unique dwellings, tenants, bookings or visits.
- The catalogue had 36,734 long-term ads, including 35,092 in the seven European countries reported here. The 1,642 Japanese ads had no eligible pairs. The seven countries have different coverage. In Austria, for example, every included comparison was for an apartment in the Vienna search area. The numbers cannot establish a national ranking. The public catalogue contained ads with different refresh dates. Some provider updates had been delayed. A reader checking live offers later may see different prices, terms, availability or links.
- CatCasa used the same search-area and home-type keys as its [earlier rent and deposit study](../rent_deposit/README.md). These 101 combinations determined eligibility, but this observation read each ad's own current displayed amounts. Neither a city median nor a default number of months was substituted. Search areas follow exact catalogue identifiers. Two identifiers can name the same municipality. The ads may not describe the same neighbourhood, quality or furnishings.
- Both ads had to be public, long term, in the same search area and housing category, and have fixed euro rents and known positive minimum stays in whole months. A cheaper alternative could be at most 20% below the starting rent and could require no longer a minimum stay. Ads marked rented or waitlisted and starting-price quotations were ineligible. This does not confirm availability on a particular date.
- Both sides had to show amounts usable to the cent. The rent had to reach €100 a month and the deposit had to reach €10 and be between 5% and 600% of rent inclusive. The thresholds screen for possible unit errors. They can exclude genuine offers. A missing, zero or excluded deposit did not count as a known deposit in the study. In the separate calculator, a reader may enter a confirmed zero.
- Of 30,871 starting ads with cheaper alternatives and 83,710 links, 25,829 starting ads and 71,524 links met the amount criteria. The latter involved 17,873 different alternative ads. The two sets of ads overlap. Spacest supplied nearly all of the ads with a usable deposit in the catalogue. This study offers a view of that particular mix of ads and does not estimate rates for the wider market.

## Reuse a single comparison

[Getafe rooms](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/#getafe-room) and [Porto studios](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/pt/#porto-studio) illustrate how the area links work. Pick a percentage to open the breakdown. Link to the row itself or copy the figures and the original observation date. The €500 group is part of the €100 group. A count of comparisons can be larger than the number of starting ads.

The area name opens the rent table. The home type opens the current long-term catalogue with that filter. Today’s catalogue can differ from the snapshot in date, price, deposit coverage and the number of available options. The public links carry only the area, housing type, term and interface language. There’s no need to send a budget or the figures you enter in the calculator.

Each of the 85 rows has a stable fragment in all nine editions. With JavaScript disabled, follow the percentage link to reveal the figures in the table. With JavaScript enabled, the page can also copy a dated citation and keep your row when you switch editions. To test the citations, run `node lower_rent/reader.test.cjs` with jsdom 26 available.

## Selection and comparison

1. Take ads in the published order for that search area, by ascending price. Use the one-based row position, including ties and ineligible ads, before screening.
2. Look at up to eight distinct lower price levels in descending order within the 20% limit. At a level with *n* tied ads, in pass *j* starting at zero, use zero-based index `(position + floor(j × n / min(8,n))) mod n`. Check each level once before trying another ad at a level with no match. Skip a level once it has a match. Stop after eight additional reads or three distinct matched rents. A missing deposit may still use a slot because the page matches rent and minimum stay before looking at deposits.
3. For eligible amounts, subtract the rent saving from the increase in the deposit. A positive result means the cheaper ad has a higher subtotal. A zero result is recorded separately. All calculations use integer cents. Percentages are rounded only for display.
4. Keep those same 25,829 starting ads and check *every* eligible lower-priced ad, including several at the same lower rent. This removes the display limit, read limit and tie selection. It creates 6,284,288 pairs. Of these, 1,423,737 (22.7%) have a higher subtotal. The two percentages use different weights and neither is a probability for a renter. Areas with many offers can dominate the expanded comparison.
5. Counting starting ads instead, 12,843 of 25,829 (49.7%) had at least one displayed alternative with a higher subtotal. Of 23,403 starting ads with two or three displayed alternatives and usable deposits throughout, 2,518 (10.8%) had higher subtotals for **every** displayed alternative. This stricter calculation excludes one-option pages and any page with a missing amount. There is no statistical independence assumption.

## Tables and fields

[Countries](by-country.csv) counts seven country groups. [Areas](by-area.csv) shows only the 85 area and home-type combinations with at least 30 distinct starting ads and at least 30 distinct alternatives. They cover 67 search filters and 25,337 starting ads. The withheld groups with 492 starting ads are included in the country totals. [Savings bands](by-saving.csv) covers all eligible displayed pairs and uses a strict lower bound and an inclusive upper bound in cents. The blank last upper bound means no ceiling.

| Field | Unit and interpretation |
| --- | --- |
| observed_utc | End of catalogue observation, UTC |
| country, area_id, area_label, type | Two-letter country code, search filter, display name and housing category. Room means a private bedroom, studio means one open living and sleeping space and apartment means separate bedrooms |
| listed, pages, links | Long-term ads, starting ads with any lower offer, and displayed links before amount screening |
| starts, differentTargets | Distinct starting ads and distinct alternative ads after amount screening, counted in their respective roles |
| paired, higher, equal, lower | Comparable links and the three outcomes for the lower-rent option |
| extra100, extra500 | Positive differences of at least €100 and €500, including equality. The latter is a subset of the former |
| some | Starting ads with at least one higher subtotal |
| complete, completeSome, completeAll | Starting ads with usable amounts for every displayed option, then those with at least one or with all subtotals higher |
| multiple, multipleSome, multipleAll | The same three counts limited to two or three displayed options |
| expanded, expandedHigher | All eligible pairs for the same starts and the count with higher subtotals |
| expandedSome, expandedAll | Starting ads with at least one or with all higher subtotals in the expanded comparison |

## Reproduce the aggregates

Run `python3 counts.py` in this directory. It checks the SHA-256 of each table, count relationships, totals, thresholds and rounded percentages. Run `node --test replay.test.mjs` for ten synthetic cases. [replay.mjs](replay.mjs) implements the selection and counts for an ordered set of ads in one area. Its input fields are monthly rent and deposit in cents, minimum stay in months, housing category and eligibility. Use null for an unusable deposit. The reverse pass counts every eligible cheaper ad for the expanded comparison.

Two implementations agreed on the 101 group totals and 28 country-by-saving-band counts before publication. The aggregate tables allow independent recalculation of the published headline rates. The tables alone cannot reconstruct the original ad pairings or establish that an address was available. No individual listings, contact records, click histories or visitor data are distributed.

[Suggested citation](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/citation.bib) · [CSL JSON](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/citation.json)

## Build and check

Run `python3 -B render.py` from the repository root to regenerate the full site. After installing Beautiful Soup 4 in an isolated environment, run `python3 -B -m lower_rent.verify` from the root. The page checks cover translated headings, the public examples, the two types of denominators, the download files, the language links, the feeds and local destinations. The optional `node lower_rent/test.cjs` checks use jsdom 26 and axe-core 4.10. The public calculator has no third-party runtime dependency.
