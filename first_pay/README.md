# What will the move cost before payday?

[Open the calendar](https://jason-shen2.github.io/catcasa-rental-data/first-pay/) · [Compare two rental offers](https://catcasa.io/en/guides/rent-comparison)

A £400 reimbursement can bring the highest cash requirement down by only £250. In the English example, a £950 deposit, £850 rent, £320 of temporary accommodation and £160 of moving expenses come to £2,280 by 3 March. Another £850 is due on 1 April. With £600 set aside from the first paycheck and £400 from the employer, the April requirement is £2,130. The March peak still determines how much to have on hand. Defer the £400 until after April rent and the peak moves to April at £2,530.

The 16 editions use different illustrative schedules. Each links to one institution for a practical question. Dates and amounts are illustrative. The Arabic worked example uses the €70 booking advance specified in a 2026 Crous circular, applied to a fictional €410 first bill. The examples do not quote current room prices or a payroll schedule. Confirm the recipient, dates, costs, eligibility and any deductions before paying or relying on a refund. The tool does no currency conversion or payroll calculations.

## Questions for a host

Each edition below also has a short message for the host in the local language. You can copy it without including any entries from your plan.

- [فارسی](https://jason-shen2.github.io/catcasa-rental-data/first-pay/fa/) · The [University of Bonn guesthouse](https://www.uni-bonn.de/en/research-and-teaching/support-for-researchers-and-teachers/welcome-center-for-international-researchers/international-guesthouse) charges the deposit and cleaning fee before arrival. Change the payday from 1 April to 31 March. Having money available one day earlier reduces the starting balance by €380.
- [العربية](https://jason-shen2.github.io/catcasa-rental-data/first-pay/ar/) · Check the [2026 circular hosted by Crous Lyon](https://www.crous-lyon.fr/wp-content/uploads/sites/16/2026/03/0.-Circulaire-gestion-locative-2026-VD2-1.pdf#page=13). An advance of €70 credited towards €410 leaves €340 due. Recording the full rent again would put the peak at €995 instead of €925.
- [Türkçe](https://jason-shen2.github.io/catcasa-rental-data/first-pay/tr/) · The [OeAD student housing FAQ](https://www.oeadstudenthousing.at/en/faq/191/when-and-where-do-i-have-to-pay-the-booking-fee/) gives the same deadline for two fees. If a €250 employer payment comes later in this example, the peak rises by €200.
- [Tiếng Việt](https://jason-shen2.github.io/catcasa-rental-data/first-pay/vi/) · [Saitama University’s private apartment guide](https://en.saitama-u.ac.jp/studentlife/accommodation-for-international-students/) describes prepayment of the following month. The worked example shows why both rent entries can have the same payment date.

## Enter a plan

1. Open your language and start blank. Choose one currency and enter what you have set aside for the move. Changing the currency clears amounts.
2. Enter when payments leave your own account. For a booking fee credited against rent, enter the advance once and only the unpaid balance later. Omit items paid directly by an employer.
3. Add receipts when you can use them. For the first payroll transfer, enter only the part available for housing. If it includes a relocation benefit, split the two figures without overlap. Enter any expected deposit return separately.
4. Compare the schedule with the late case. To check a delay of a specific number of days, change that receipt date. To check an uncertain refund, clear the amount. The plan covers only the entered events.

The calculator uses no account, cookies, storage, analytics, URL entries or network calls. The site serves normal static resources. Printing uses the device’s print dialog. Copying transfers only the published questions to the clipboard. Switching language reloads a fresh example.

## Method

For every entered day, sum debits through that day and subtract credits strictly before that day. Take the greater of this difference and zero. Any surplus is carried forward. The highest result is the amount to have at the outset. On a tie the earliest day is shown. The shortfall is the positive part of that maximum minus available savings. The payday result takes the maximum through the morning of the first pay receipt. The delayed case omits the employer receipt throughout the window. The total net cost of renting is a separate question.

The plan uses up to ten cash flows in one of 25 units. Use whole JPY, KRW or IDR, or up to two decimal places for the other units. Amounts are stored in memory as integer units. You can use ASCII digits, Arabic-Indic digits or Persian digits. The decimal point, ASCII comma and Arabic decimal separator are accepted. Negative amounts, invalid dates, grouping separators and overlong numbers are rejected. All dates in the results are Gregorian and use year-month-day order. The comparison assumes bills must clear before credits on the same day. There is no assumed deposit return, interest or reimbursement.

## Build and verify

From the repository root, use Python 3.10 or newer. The social charts are already included. Regenerating the charts uses the shared Swift drawing helpers on macOS. The interaction tests use Node.js and jsdom available from the test environment.

```sh
python3 -B -m first_pay.cards --check
python3 -B render.py
python3 -B -m first_pay.verify
node first_pay/test.cjs
node first_pay/relocation.cjs
python3 -B -m subscriptions.verify
node research_index/test.cjs
python3 -B -m unittest revisions.test_sitemap
```

The JavaScript test generates 50,000 deterministic payment sets. It recomputes each date directly from the original inputs, checks the first HTML against the interactive results, and exercises all 16 editions with all 25 units. No personal budget data is used in the tests. The additional relocation test needs axe-core. It checks each new example before interaction, after one change, and with an invalid amount. Color contrast and browser layout need a separate visual check.
