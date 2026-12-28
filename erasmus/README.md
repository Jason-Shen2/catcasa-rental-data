# Erasmus+ rent comparisons for a five-month study exchange

[Use the calculator](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/) or inspect the [eight examples](../docs/erasmus-rent/examples.csv), [funding assumptions](../docs/erasmus-rent/profiles.csv) and [1,855 possible pairs](../docs/erasmus-rent/comparisons.csv). CatCasa prepared these comparisons independently on 28 December 2026. No university or EU institution sponsors this work.

## Why the number of funded days matters

A monthly rate can look sufficient for one room payment even when the total for the stay falls short. The [Utrecht example](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/nl/) models a single 2026/27 study period of five months with the regular maximum of 112 funded days. Nine out of 154 eligible price samples have a median private-room asking rent at or below one monthly grant rate. Only one median remains within budget over five payments.

That one case is [Jerez de la Frontera](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/nl/#from=utrecht&area=jerez-de-la-frontera&unit=room&rent=5). At €245 a month in a sample of 25 ads, five payments come to €1,225. At €330 per 30 days, the model provides €1,232. The difference is only €7 before utilities or other costs. No exchange partnership or room availability has been assumed.

The [Lille example](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/fr/) illustrates a different rule. On a five-month exchange to Madrid, Lille’s two-month reduction leaves three funded months. At €225 each, the estimated basic grant totals €675. Five median payments of €695 cost €3,475. Allocating the entire grant to rent leaves €2,800 for the student to cover, even though only part of the grant may have arrived at check-in.

## Scope of each rate

These are sending-institution examples for study mobility in the 2026/27 academic year, checked on 28 December 2026. The European Commission describes [how the grants contribute to expenses](https://erasmus-plus.ec.europa.eu/opportunities/individuals/students/studying-abroad). Students should check eligibility, the signed grant agreement, academic dates, conditions and payment schedule with the institution. We assume one continuous semester with no earlier funding used. We exclude placements, short mobility, travel, special grants, top-ups, institutional and national supplements, rent deposits, utility adjustments and one-off costs. Funding budgets and final awards can change.

| Sending institution and sources | Assumed grant days out of 150 | Basis |
| --- | ---: | --- |
| [KU Leuven rates](https://www.kuleuven.be/english/education/student/outgoing-mobility/scholarshipamounts2026-2027) and [period](https://www.kuleuven.be/english/stuvo/education/student/outgoing-mobility/erasmus-grants-programmecountries-uk) | 150 | Standard study rate and an assumed five full months of compulsory presence in one semester. Extra lease days alone do not extend the grant. |
| [Université de Lille, p. 2](https://international.univ-lille.fr/fileinternational-2/user_upload/Mobilite_internationale/Documents/Bourses/BoursesULille-etudes-2026-27.pdf#page=2) and [budget page](https://international.univ-lille.fr/partir-a-linternational/je-suis-etudiant-en-mobilite-a-linternational/je-prepare-mon-budget) | 90 | Lille reduces a five-month study period by two funding months. The first instalment is conditional on the start formalities. |
| [Utrecht University](https://students.uu.nl/en/study-abroad/funding-and-grants/erasmus/erasmus-grants-for-studies) and [Dutch version](https://students.uu.nl/studeren-in-het-buitenland/financiering-en-beurzen/erasmus-grants/erasmus-grants-for-studies) | 112 | Regular ceiling of three months and 22 days. The Global Challenges for Sustainability exception is excluded. |
| [Universität Wien](https://international.univie.ac.at/waehrend-des-studiums-ins-ausland/erasmus-studienaufenthalte/finanzielles) | 115 | Upper limit in the main nomination round. A nomination in the remaining-place round does not carry an award at nomination. |
| [Università di Bologna, PDF pp. 27 and 29](https://www.unibo.it/it/allegati/informazioni-preliminari-per-vincitori-erasmus-per-sedi-ue-svizzera-e-uk-a-a-2026-27/%40%40download/file/Guida%20studenti%20Vincitori%20Erasmus%2B%20per%20studio%20UE_CH_UK_2627_ITA.pdf#page=27) | 150 | Assumes five certified months under the EU base component only. |
| [UPV/EHU call, p. 7](https://www.ehu.eus/documents/d/nazioarteko-harremanak/convocatoria-movilidad_2026-2027-gb-firmado-1#page=7) | 120 | One-term ceiling for the standard category, subject to available funds. We use the country groups at publication of the call. Check the final agreement. |
| [Ciências ULisboa, p. 4](https://ciencias.ulisboa.pt/multimedia/faculdade-ciencias/edital_candidaturas-erasmus-2027-2028_pt.pdf#page=4) and [funding conditions](https://ciencias.ulisboa.pt/estudar-no-estrangeiro/estudar-na-europa-erasmus) | 90 | Hypothetical partial funding. The 2027/28 call labels these reference rates as 2026/27. The faculty may award fewer days than the study period, including zero. |
| [Freie Universität Berlin rates](https://www.fu-berlin.de/studium/international/studium_ausland/erasmus/dokumente/foerderraten.html) and [funding rules](https://www.fu-berlin.de/studium/international/studium_ausland/erasmus/dokumente/index.html) | 90 | Hypothetical partial funding. The number of funded days is decided by year. |

For the two hypothetical 90-day cases, that number is a modelling input only. The scenarios do not estimate the probability or typical duration of an award. None of the columns should be used to rank institutions. They include different destinations and funding assumptions.

## Data and arithmetic

The [CatCasa Rent Atlas](https://catcasa.io/en/rent-atlas) [snapshot](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv) is dated 26 December 2026, 14:03:51 UTC. It records asking prices. All calculations reuse the [frozen EUR subset](../rent_fit/eur.csv). Its 32,433 included ads form 265 groups of 10 or more long-term listings in 193 search areas across Austria, Belgium, France, Germany, Italy, Portugal and Spain. Counts do not establish the number of distinct dwellings, occupancy or an area-wide rent. Preserve the original filter IDs, even for similar place names. Only a type with a published group is offered. For example, Vienna has no qualifying private-room group in this snapshot.

- Each of the 265 groups pairs with seven of the eight institutions after removing domestic pairs. This yields 1,855 illustrative combinations using the same rental sample.
- Use the basic monthly rate for the destination, multiplied by the assumed funded days and divided by 30. This is a standardised comparison. The signed award may use additional conditions or a different rounding convention.
- Multiply the area and type median by five. Subtract the model grant. A negative signed value in the CSV means that the model grant exceeds rent alone. A visitor can change the number of payments from one to twelve without extending the assumed study period.
- In the area counts, the denominator is the number of foreign search filters with private-room data. For each filter, compare its median to one monthly grant rate, then five times the median to the model grant. Equal amounts count as covered. No weighting or deduplication by geography is applied.
- Use exact amounts for comparisons. Round only the displayed euro figures to cents. The paid share of a positive rent total is capped at 100%. A zero total has no percentage.

The calculator runs in the page. Private amounts never enter the sharing link, network requests, analytics or web storage. A shared fragment contains only the public institution code, area ID, property type and number of payments. Clearing both private amounts re-enables sharing. The eight examples, group counts, academic sources and CSV links are in the original HTML.

## Reproduce

From the repository root with Python 3.9 or later, run the following. The PNGs are checked in. Rebuilding the graphics requires Swift, Core Graphics and the system fonts on macOS.

```sh
python3 -B render.py
python3 -B -m erasmus.chart_data | swift erasmus/chart.swift docs/erasmus-rent
python3 -B -m erasmus.verify
```

The static checks replay the full matrix with decimal arithmetic independently of the generator, check the public sample hash and match every introduction to its main result. Run `node erasmus/verify-ui.cjs` with jsdom 26 available to check all 14,840 localised combinations, submitted and invalid figures, links, reset and privacy behaviour. This test runs on a simulated DOM.

When citing an estimate, include the sending university, destination filter, room type, funding assumption, rent count, sample size and snapshot date. Link to the relevant university and the CatCasa calculation so readers can distinguish the published rate from the example.
