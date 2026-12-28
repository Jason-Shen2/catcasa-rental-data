# Semester rent in 30 currencies

Five monthly payments in Milan at €735 each total €3,675. Six in Madrid at €695 total €4,170. The difference is €495, or about $529.40 at the reference rate below. The number of rent payments is a scenario, independent of the number of weeks a student has to fund. No school or property owner is claiming those terms.

[Use the calculator](https://jason-shen2.github.io/catcasa-rental-data/term-budget/) · [12 examples as CSV](../docs/term-budget/comparisons.csv) · [Exchange dates](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/) · [Compare written quotes](https://catcasa.io/en/guides/rent-comparison)

## Inputs

- CatCasa collected the [Rent Atlas summary](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv) on 26 December 2026 at 14:03 UTC. See its [field definitions and method](https://catcasa.io/rent-atlas-data/2026-12-26/all.meta.json). The original file has SHA-256 `c6eeba3648f7e14bf1c89e1ad39d9ae8084751e6fe8313a50ad97470062ba5b4`. The [local euro table](../rent_fit/eur.csv) has identical field values for the 265 euro groups. The builder adds Tokyo's one qualifying private-bedroom group. Its 73 ads have monthly quartiles of JPY 41,000, 47,000 and 50,000. The 21 ads for shared bedrooms stay outside the comparison.
- The 266 retained groups cover 32,506 long-term ads. Private rooms account for 21,312 ads in 155 groups. Studios account for 2,270 in 34. Apartments with one or more bedrooms account for 8,924 in 77. Each group contains at least 10 ads. This sample cannot establish local availability, signed rents, dormitory prices or a typical price for a whole country.
- The 194 search areas are catalogue filters in Austria, Belgium, France, Germany, Italy, Japan, Portugal and Spain. Some filters have similar names or overlap. Areas such as `barcelona` and `barcellona` keep separate IDs. One home can have several ads. The whole-home price is per unit, before any split between occupants. The Tokyo link opens the full long-term search. A student must check the actual room arrangement.
- The [European Central Bank](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261224.pdf) published the exchange reference rates on 24 December 2026. [The quoted numbers](eur-reference.json) preserve the 29 published observations in units per euro. EUR has the identity factor 1. The source PDF has SHA-256 `1c60294a5033b3b320ee0e4c71ef40525a84fc3348ca3f5e3f26a965f68d10ae`. See the [ECB reference rate notes](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) and [reuse policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html). CatCasa calculated all converted totals, differences, charts and examples. Historical reference rates exclude transaction fees and margins. Check any actual quote separately.

## Calculation

Multiply the local monthly median by the full rent payments due. Multiply this local total by the display currency's units per euro and divide by the rent currency's units per euro. Divide that result by the common number of study weeks to set aside rent over a funding period. A landlord may collect on a different schedule. A partial final month, utilities, deposits and one-off charges need separate line items.

Exact fractions in Python and integer ratios in JavaScript keep the original precision. Round independently at the final step, with midpoint ties up. Display whole units for JPY, KRW, ISK and IDR and two decimals for other currencies. The sum or difference of two already rounded figures can differ from the reported result by a display unit.

Each page has its own fixed example and citation. The calculator accepts 1–24 payments for each side and 1–104 common study weeks. Only the housing type, two area IDs, payment counts, weeks and selected currency enter the shared fragment. The [pound example](https://jason-shen2.github.io/catcasa-rental-data/term-budget/#unit=room&a=milan&ma=5&b=madrid&mb=6&w=18&fx=GBP) illustrates an 18-week allowance. Without JavaScript the initial published example and the static CSV remain available. The calculator sends no requests when you change a value.

## Reproduce

Run in the repository root with Python 3.9 or later. The chart assets are checked in. Regenerate them on macOS with Swift and Core Graphics when an example changes.

```sh
python3 -B render.py
python3 -B -m term_budget.chart_data | swift term_budget/chart.swift docs/term-budget
python3 -B -m term_budget.verify
```

For DOM checks, make jsdom 26 available to Node 22 through your local module path and run `node term_budget/verify-ui.cjs`. The tests load the checked-in HTML, run the calculator locally, verify the full group set, check the supported currency conversions, test invalid input and exercise sharing, export and print controls. They do not perform real browser layout or send a submission.
