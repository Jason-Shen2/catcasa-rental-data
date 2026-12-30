# One month’s rent plus the security deposit

[Compare 101 groups](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/) · [Paired amounts and tests](pairs.csv) · [Coverage by country](coverage.csv) · [Reference method](methods.py)

CatCasa publishes this first-party analysis of long-term rental advertisements. An example from Milan shows why keeping both numbers from each ad matters. Among 1,940 usable private-room records, €735 was the median monthly rent and €1,067.50 the median deposit. Adding those two medians gives €1,802.50. Adding the two figures from each ad first and taking the median gives **€1,825**. The middle half of the individual sums ran from €1,493.75 to €2,325.

At €800 per month, 1,357 ads fitted the monthly limit. Of those, 685 also fitted €1,600 for a full month plus the entire deposit. The difference of 672 counts ads that meet only the rent limit. This comparison cannot establish how much must be paid on a given day. A deposit can be refundable, and instalments, bills, fees, advance payments and the agreement itself can change the cash needed.

## A dated sample

At 15:41:35 UTC on 28 December 2026 the public CatCasa catalogue contained 36,733 long-term ads. Each ID counted once. One dwelling, building or operator may have several ads. This is a convenience sample of advertised amounts in the catalogue. No weights or adjustments were applied for the neighbourhood, furnished status or lease conditions. It cannot establish local market rates, availability, legal compliance, completed transaction prices or household spending.

- The 1,642 yen offers all gave starting rents. They are excluded from the euro table. The [Study in Japan guide](https://www.studyinjapan.go.jp/en/life/accomodation/) explains possible additional costs.
- Across the seven euro destinations, 1,837 of 35,091 ads lacked deposit data. We did not replace missing amounts with zero.
- To reduce the influence of unit mistakes, we used monthly rent of at least €100 and a deposit of at least €10 between 5% and 600% of rent, inclusive. These analyst choices followed inspection of the distributions. They removed 90 more numeric pairs. True low deposits can also be excluded. These thresholds have no legal significance.
- We grouped the remaining 33,164 pairs by exact area filter and housing type. Of 1,422 observed groups, 1,308 had fewer than 30 usable pairs. Nine more were below 80% coverage. Four more had fewer than five distinct monthly rents. The final 101 groups cover 78 search IDs, with 27,376 pairs among 27,955 ads. Some boundaries and translated names overlap. Barcelona and Barcellona remain distinct filter IDs. Do not add overlapping geographical samples and describe the result as a city census.
- One Austrian group contains apartments in Vienna. The two Belgian groups cover rooms in Liège and studios in Brussels. Cross-country rankings would conflate inventory and home type.
- The public inputs are the **two group tables**. We distribute no ad IDs, listing text, raw offers, addresses or contact records here. The [earlier Rent Atlas](https://catcasa.io/en/rent-atlas) is a separate rent-only snapshot from 26 December. It cannot reproduce these paired medians.

## Reading pairs.csv

Amounts are euros. Each record has an observation timestamp, two-letter country, exact area ID, area label, and one of three types. A room is a private bedroom, a studio stands alone, and apartment refers to a unit with a separate bedroom or bedrooms. The table gives the original count as `listed` and the number of usable pairs as `matched`. We use linear interpolation on the sorted values at zero-based position (n − 1) × p for each percentile.

| Fields | Meaning |
| --- | --- |
| rent_mid, deposit_mid | Separate medians on the same retained set |
| pair_q1, pair_mid, pair_q3 | Quartiles of the per-ad sum |
| all_pairs_mid | Median of the sums before the amount checks, still excluding missing data. Nine group medians changed. See the notes below the table. |
| concentrated | 1 if at least half of the matched ads had the very same sum. Two groups met this criterion. |
| above_one | Number whose deposit exceeded their own monthly rent. A count of 1–9 on either side suppresses the result. A printed 0 is an observed zero. |
| cap | Rent median rounded up to a multiple of €100, leaving exact multiples unchanged. A reproducible illustration. |
| within_rent, within_both | Ads at or below cap, and the subset also at or below twice the cap after adding their deposit. |

For the second test we publish cap and both counts only when at least ten ads fall into each of three disjoint bands. The bands are above the rent limit, passing just the rent limit, and passing both. A blank means withheld. The 31 groups with visible tests are selected for this condition and do not represent the other 70. Treat the 31 examples as individual comparisons. Do not combine them to estimate the probability of finding a home.

## Timing and local guidance

[German civil code, section 551](https://www.gesetze-im-internet.de/bgb/__551.html) discusses three equal monthly instalments when that provision applies to a cash deposit. The [French government guide](https://www.service-public.gouv.fr/particuliers/vosdroits/F34759) explains the prohibition on a security deposit with a bail mobilité. See also [Spain’s tenancy law, article 36](https://www.boe.es/buscar/act.php?id=BOE-A-1994-26003#a36), [Brussels rental guarantees](https://be.brussels/fr/logement/location/bail-dhabitation/garantie-locative), [Vienna’s housing guidance](https://www.wien.gv.at/video/4460/Wohnungsmiete-in-Wien), [Portugal’s rent receipts](https://info.portaldasfinancas.gov.pt/pt/apoio_ao_contribuinte/Cidadaos/Casa_e_propriedades/Arrendamento/Recibos/Paginas/default.aspx), and [the University of Bologna’s expense examples](https://www.unibo.it/it/studiare/vivere-luniversita-e-la-citta/vivere-in-citta/costo-della-vita-a-bologna). These sources inform the questions to ask. They do not supply or endorse the ad counts. Check the terms that apply to the intended property and contract.

The examples on the nine pages are hypothetical. The separate calculator uses a full month, the part of the deposit due on the same date and other charges you enter. Enter actual amounts from one offer. It excludes the balance of the deposit from today's sum and shows it separately. Entered amounts stay in the tab. Only a search area and housing type appear in a shared fragment.

## Rebuild and check

From the root of this repository with Python 3.10 or newer, run `python3 -B rent_deposit/methods.py` for the method on synthetic data, `python3 -B -m rent_deposit.build` for the nine static pages and `python3 -B rent_deposit/verify.py` for the independent coverage, caption, filter, link, example, chart and distribution checks. The initial dataset assembly requires a private point-in-time catalogue. The public checks work from the disclosed aggregates. The social charts are included. To redraw them on macOS, run `python3 -B -m rent_deposit.chart_data | swift rent_deposit/chart.swift docs/rent-deposit`. Optional Node 22 checks use jsdom 26.1 with `node rent_deposit/verify-ui.cjs` and do not make external requests.

Suggested citation — CatCasa, *One month’s rent plus the security deposit*, 28 December 2026, search area, type and matched count, [study and files](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/).

## From the dated study to individual examples

The “Set a rent + deposit limit” link opens a CatCasa price page in the selected area. On 30 December 2026, we chose the page with the most usable rent and deposit pairs for each of the 101 groups in that day's catalogue. For ties, we chose the page closest to the middle of the group's rent order, then the earlier page. The [page numbers and available languages](examples.json) are the only navigation data added to the study. The public page can change and can include other property types. For a property-type search, use the existing listings link.

The link carries no entered amounts. On the price page you can limit monthly rent, rent plus the full deposit or both. The limits apply on that page alone. Rows with no usable pair stay visible until a combined limit is applied. Check the actual payment schedule with the provider. The 28 December study and both CSV files have their original sample and reference date.
