# Can a lower rent cover the whole semester?

[Open the comparison](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/) · [Bologna in Italian](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/it/#bologna/3/5) · [Munich in English](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/#munich/3/5) · [Lisbon in Portuguese](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/pt/#lisbon/3/5)

If you start on 1 March 2027 and leave on 1 August, which listings could you ask about first? We checked 35,077 euro-denominated Spacest listings on CatCasa in Austria, Belgium, France, Germany, Italy, Portugal and Spain. For that five-month stay, 4,433 fell short of the minimum term. Another 11,349 had a later starting date and 3,743 had a blocked interval during the stay. That leaves 15,552 without a visible date conflict.

The snapshot closed at 05:48:50 UTC on 1 January 2027. **The most recent complete import was on 26 December 2026. Subsequent imports were partial.** A calendar could already have been stale at the time of observation. Confirm the exact dates, price, handover, availability and fees with the provider. The figures cannot establish vacancy rates, unique homes, savings made, clicks, tenants or signed contracts.

## Is a second look worthwhile?

Of the 15,552 starting listings that passed, 13,783 linked to one or more alternatives with a lower monthly rent. Each of these starting listings contributes exactly one observation to this table.

| Result for the same dates | Starting listings |
|---|---:|
| First alternative had no visible conflict | 8,058 |
| First alternative conflicted but a later one passed | 3,508 |
| Every linked alternative conflicted | 2,217 |

A listing in this sample can be an alternative for several other listings. The 37,635 directed links are counted separately. No individual calendars, links to particular homes, contacts or personal information are included here.

## Why an extra month can make a difference in both directions

We held the starting listing and arrival date fixed. In the same March example, 15,477 passed both durations. Another 902 passed only at six months because they needed a longer minimum. A further 75 passed only at five months. The longer stay ran into a blocked date. The remaining 18,623 failed both tests. Subtracting the two totals would hide the 75 listings that stopped matching.

| Example from 1 March | Both periods | Five months only | Six months only | Neither |
|---|---:|---:|---:|---:|
| [Bologna](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/it/#bologna/3/5) | 227 | 1 | 71 | 475 |
| [Munich](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/de/#munich/3/5) | 40 | 0 | 61 | 96 |
| [Milan](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/zh/#milan/3/5) | 1,982 | 36 | 80 | 2,388 |

## Count definitions

* The euro long-term directory contained 35,097 rows, including 35,078 from Spacest. We excluded one Spacest row that failed the fixed-rent, housing-category and minimum-stay eligibility checks. The remaining 35,077 form the same base across scenarios. The underlying catalogue is a selected provider sample.
* Use arrival on 1 February, 1 March or 1 April 2027. Add three, five or six calendar months. Count arrival but exclude departure. Check the minimum term first, then earliest start, then overlap with a blocked interval. Count the first blocker only. Each tested interval was within the recorded calendar. A block can have several causes.
* A cheaper alternative must use the same area filter and rental type, have a fixed monthly asking rent at least 80% of but below the starting rent, and have a known minimum term no longer than the original. The page showed at most three ordinary alternatives from nearby lower price levels, in descending rent order. A separate suggestion could also show a lower sum of one month's rent and the deposit. It was included last if present. The screen uses the existing order, with no re-ranking by date, and does not exhaust the local market.
* A filter needs at least 50 long-term directory entries for a separate area row. The seven country totals also cover smaller filters. Keep the 70 filter keys distinct, including `barcellona` and `barcelona` as well as `alacant` and `alicante-alacant`. A change in spelling can lead to a different group. These filters cannot be interpreted as mutually distinct municipalities.
* The entire study covers 78 scopes including the seven countries and one combined group. Each row belongs to a specific scope, date and term. Summing the seven countries is valid at a fixed arrival and duration. Do not sum different dates, different durations, or areas with country totals. Some subgroups have very few examples. A zero denominator has no percentage.

## Downloads and reproducibility

[Date and link counts](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/calendar-links.csv) has 702 rows. [Five versus six months](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/five-or-six.csv) has 234. The tables aggregate a dated observation. Re-running the code checks the arithmetic from the two tables. It cannot reconstruct individual properties from the aggregates.

* `screened_in` plus the three initial blockers equals `listings`. It splits into `with_cheaper_link` and `no_cheaper_link`.
* `first_pass`, `only_later_pass` and `none_pass` partition the linked group. An alternative partition is `all_pass`, `mixed` and `none_pass`. Never combine the partitions.
* `lower_links` counts each directed link from an eligible starting listing. Its components are `link_pass`, `link_too_late` and `link_other_block`. The minimum-duration rule makes a new minimum failure impossible at this stage.
* `both` plus `only_five` equals the five-month `screened_in` count. `both` plus `only_six` gives the six-month count. The same comparisons hold for every country and every published area.
* The [reader](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/) switches between 12 languages. A fragment such as `#milan/3/5` sets the area, month and duration. It stays on the device until you share the link. Default tables also work without scripts.

Run from the repository root with Python 3 and assertions enabled. The optional interaction test needs jsdom and the optional chart regeneration check needs Swift on macOS.

```sh
python3 -B calendar_dates/audit.py
python3 -B -m calendar_dates.verify
node calendar_dates/test.cjs
python3 -B -m calendar_dates.cards --check
```

To regenerate the full collection, run `python3 -B render.py`. For a citation, give CatCasa Research, *Can a lower rent cover the whole semester?*, 1 January 2027, the exact scope, check-in day, duration and [dated data source](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/#data). Include the partial-update limitation.
