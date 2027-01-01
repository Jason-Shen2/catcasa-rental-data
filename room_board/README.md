# Room and board or a private lease

[English](https://jason-shen2.github.io/catcasa-rental-data/room-board/) · [中文](https://jason-shen2.github.io/catcasa-rental-data/room-board/zh/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/room-board/it/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/room-board/es/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/room-board/pt/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/room-board/fr/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/room-board/de/) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/room-board/nl/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/room-board/ja/)

[Four examples in CSV](../docs/room-board/examples.csv) · [Equations and checks](verify.py)

CatCasa made this tool for a student comparing the same study dates under two housing arrangements. Start with the bill and the dates. Ask what you can decline. A smaller room bill may come with an extra payment or with food you have to buy during a break.

## What the numbers represent

Count whole payments due under the lease, including those outside class weeks. Enter any odd days or variations in the other costs for the relevant option. Use one currency. The calculator never converts amounts. Put each cost on one line only. Food is the extra amount the student must buy per week outside whatever is already covered. Use an average over the same weeks for both options. Only include a confirmed allowance once, against the cost it actually offsets. If aid exceeds a line, varies by arrangement or arrives late, compare the award letters and cash dates separately.

* Residence total A = package + weeks × extra food + other residence costs.
* Private subtotal B before rent = package charge still payable + weeks × private food + private extras.
* Private total = B + number of payments × rent. Positive private saving means A exceeds that total.
* Maximum rent = (A − B) divided by the number of payments, rounded down to the smallest supported unit. When B exceeds A, the CSV leaves the limit blank. A zero limit means both options tie at zero rent.

Amounts are nonnegative, at most 9,999,999 per field. The 1–104 week and 1–24 payment limits apply to this calculator only. Monetary arithmetic uses integer yen or hundredths of EUR, USD, GBP, CHF and CAD. Input in the calculator accepts a decimal comma or a decimal point for those five currencies. Do not use thousands separators. Exports use a decimal point.

## Reproduce the worked examples

School pages were read on 1 January 2027. Example rent, length, extra food and other costs are assumptions. Rates, eligibility, deposits and allowances can change. The calculator estimates gross costs over the stay. It leaves refundable deposits out of that total. Check cash requirements independently.

* [Five payments](https://jason-shen2.github.io/catcasa-rental-data/room-board/#generic) uses a fictional package and private lease. From €4,580 subtract €1,170 for food and €100 for other costs. Five equal payments can each be at most €662, or €592 if €350 of the residence bill still applies. [Pomona College](https://www.pomona.edu/administration/international-domestic-programs/finances/fees-and-expenses) illustrates why a student should check the fee and any allowance with the program. The euro example is fictional and unrelated to Pomona’s rates.
* [Valencia](https://jason-shen2.github.io/catcasa-rental-data/room-board/es/#valencia) uses [Rector Peset’s 2026/27 UV student rates](https://www.uv.es/uvweb/colegio-mayor-rector-peset/es/estudiants/admision/precios-1285913462746.html). Eight months at €847.43 and ten September days at €28.61 for a double room with an external bathroom cost €7,065.54, before extra food. The €850 deposit is subject to final settlement.
* [Oviedo](https://jason-shen2.github.io/catcasa-rental-data/room-board/es/#oviedo) uses [San Gregorio’s 2026/27 single room semester rate and full board](https://sangregorio.uniovi.es/solicitud-de-plaza). The example assumes four billed months at €500 plus €427.20 per month, for €3,708.80. Confirm the actual number of months and meal dates.
* [Tokyo](https://jason-shen2.github.io/catcasa-rental-data/room-board/ja/#tokyo) uses fictional yen figures. [Temple University](https://studyabroad.temple.edu/programs/temple-university-japan-campus/semester-academic-year-summer-tokyo) explains the conditions for arranging independent accommodation on the Tokyo program, including the home institution’s approval for visiting students and the address requirement.

CatCasa is an independent rental search platform. The institutions cited supply policy or price references. There is no implied sponsorship. The browser calculates locally, with no submission, stored profile or sharing of personal amounts in the URL. A link to a named case reloads the published figures. The saved CSV and printed comparison can include figures the user entered.

## Build and check

From the repository root, run `python3 -B render.py` and `python3 -B -m room_board.verify` with Beautiful Soup installed. Run `node room_board/test.cjs` with jsdom 26 and axe-core 4 on NODE_PATH. The directory has its own `node research_index/test.cjs` test. Existing 1200 × 630 charts are included. Optional regeneration with `python3 -B -m room_board.cards` uses Swift and macOS system fonts. The `--check` option compares the charts byte for byte on the original toolchain.
