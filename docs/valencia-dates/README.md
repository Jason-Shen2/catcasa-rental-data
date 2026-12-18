# Valencia · Ingresso in maggio, uscita il 30 giugno 2027

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html) · [Español](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#es) · [English](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#zh)

## What was checked

On 18 December 2026 UTC, CatCasa found 15 listings in the [Valencia long-term search](https://catcasa.io/en/valencia) and zero in the short-stay search. Three long-term reads between 18:51 and 19:23 agreed. Of those 15 ads, 8 were rooms. Each of the remaining 4 apartment ads and 3 studio ads had a Spacest link. The seven provider pages were checked twice. The advertised minimum was one month for two, two months for one and three months for four. Only the first two ads were used to compare stays starting in May and ending in June. This does not establish that a nightly booking is possible.

CatCasa selected 1, 8, 14, 15, 16, 17, 23 and 30 May 2027, each with 30 June 2027 selected for departure. One more check used 1 and 31 May to read the full-month figure for each ad. Each of these 18 schedules was read twice on the public page between 19:15 and 19:23 UTC. No request was sent. The example uses the provider's rent lines directly. Check the current dates and charges directly with the provider.

## Tables

- [Minimum terms](minimum.csv) lists public sources, listing types, minimum and maximum months, advertised monthly euro amounts and billing policies. The [apartment](https://spacest.com/rent-listing/127512) was shown at €1,850 in the CatCasa search and €1,860 in the provider breakdown for May. The [studio](https://spacest.com/rent-listing/188298) showed €1,400 for May. Utilities were marked as included in both.
- [Rent](rent.csv) shows the selected start and end alongside the first day billed and the end date printed at the top of the summary. The header was one day later than the selected date. The last rent line ended on the selected date. A blank June amount marks a May-only check. The euro rent column sums only the rent lines. The advance is reported separately so it is not added twice. The deposit may be refundable under the contract. The fee for tenant protection was still to be calculated at payment. Confirm how the advance is credited before relying on a schedule.
- [Moves](moves.csv) compares all 28 pairs of start dates separately within each home. Both runs use 30 June for departure. Each row counts the nights between starts and shows both rent sums. A positive difference means less rent for the later start. The whole-cent nightly limit divides that difference by the number of nights and rounds down. The final column deducts €80 per intervening night. The €80 is an editable example. A negative result means the later move costs more with that temporary stay. The amounts exclude relocation and service charges.

Run `python3 -B verify_valencia.py` from the repository root to reconcile all three tables. Run `python3 -B render.py` and `node verify_valencia.cjs` to check the four-language page, amount parser and date calculations offline. All calculations run locally. The share link contains the language, selected May days and user-entered nightly cost in cents.

The 18 December study is separate from the [room comparison](../valencia-habitaciones.html) based on the preceding day. Students can also consult the [UPV exchange housing guidance](https://www.upv.es/entidades/OPII/infoweb/pi/info/1213255normalc.html). UPV did not supply or endorse the rental observations.
