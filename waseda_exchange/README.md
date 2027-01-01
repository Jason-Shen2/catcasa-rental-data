# Waseda exchange accommodation, spring 2027

[Try the English edition](https://jason-shen2.github.io/catcasa-rental-data/waseda-exchange/) or use the language menu to read the Japanese, simplified Chinese, traditional Chinese, Korean, French or Italian edition.

CatCasa compared six room groups in three dormitories using Waseda University’s [exchange comparison](https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/) and the linked fee tables as checked on 1 January 2027. The university controls prices, dates, eligibility and room allocation. No affiliation or endorsement is implied. The spring [application page](https://www.waseda.jp/inst/rlc/en/undergraduate/application/exchange/) and [PDF](https://www.waseda.jp/inst/rlc/assets/uploads/2026/12/2027_Spring_Guideline.pdf) describe pending admission differently. Check with Waseda if your decision has yet to arrive.

## Reading the results

For each published rate, add utilities and any facility charge. The [Hoshien fee table](https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/waseda-houshien/) lists the facility charge separately. We model it as monthly because Waseda includes it in the monthly comparison column. Confirm the schedule. Only Building 3 adds the adjustable electricity input. The maximum shown for each dorm is conditional on that input. Room allocations may be restricted. The range endpoints are prices, so the results make no assumptions about vacancy, how likely an assignment is or whether every price in a range exists.

For a like-for-like scenario, add four complete months of recurring charges to one set of the named extras. Bedding, semester fire insurance, any annual registration and applicable cleaning are counted once. The [Nishi-Waseda rates](https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/nishi-waseda-international-students-house/) distinguish one semester from longer stays. Other living expenses and partial months are excluded. The separate August example uses rent alone for five days, including the departure date, as described in the [FAQ](https://www.waseda.jp/inst/rlc/en/faq/exchange/).

The chart and CSV use whole yen, a monthly cap of 80,000 and an electricity input of 3,000. CSV rows are in pairs for Sodai-ryo North and South, Hoshien 3 and 5, and Nishi-Waseda regular and large. The recurrent_fit field is under when the upper endpoint is at or below the limit, partial when only the lower endpoint meets it and over when neither does. A zero electricity input for a group without a separate bill adds no charge.

## Reproduce

From the repository root, run the following commands. Python uses the standard library and an installed time zone database. DOM tests need jsdom and axe-core. The optional chart check uses macOS CoreText and Swift.

```sh
python3 -B render.py
python3 -B -m waseda_exchange.verify
node waseda_exchange/test.cjs
python3 -B -m waseda_exchange.cards --check
```

The static pages and CSV contain the default comparison. Editing the inputs recalculates the page locally without changing the downloads or sending data. Each language has one downloadable calendar file with two UTC instants and the same two event identifiers. The files have no invitation, subscription or alarm. Check for schedule changes on the university website before relying on saved dates.
