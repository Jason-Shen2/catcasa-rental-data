# Does an exchange room cover the whole stay?

[Check your dates](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/fr/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/de/) · [中文](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/zh/) · [Worked examples](../docs/semester-gaps/semester-dates.csv)

The published spring exchange room at [UCLouvain Saint-Louis Bruxelles](https://uclouvain.be/en/sites/st-louis-bruxelles/le-logement-sur-le-campus) ends at 16:00 on Friday 25 June 2027. The campus [exam period](https://uclouvain.be/fr/system/files/uclouvain_assetmanager/groups/cms-editors-st-louis/slb-/-sitecampus/srib/Factsheet%2026-27%20AN.pdf#page=2) lasts through Saturday 26 June. A student who takes an exam that Saturday and leaves the same day needs a plan for Friday night. A student who leaves on Friday may still need a place to store luggage.

## Which dates are fixed?

CatCasa compared publicly available university material on 27 December 2026. The [references](references.json) link to the underlying pages and PDFs. Check the signed agreement, key appointments, travel arrangements and your own exam timetable. The examples assume a room was offered. Neither the tool nor the calendar confirms your place or the right to extend it.

| 2026–27 example | Hypothetical stay, check-out excluded | Access used in the example | Nights outside this room |
|---|---|---|---|
| [Saint-Louis, spring](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/#brussels-june) | 24 Jan to 26 Jun | 22 Jan to 25 Jun | 25 Jun |
| [Saint-Louis, autumn](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/#brussels-january) | 6 Sep to 23 Jan | 31 Aug to 22 Jan | 22 Jan |
| [LMU, summer](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/#munich-lmu) | 29 Mar to 3 Aug | **Assumed** 1 Mar to 1 Aug | 1–2 Aug |
| [TUM Service Package, summer](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/#munich-tum) | 29 Mar to 3 Aug | 1 Apr to 30 Sep | 29–31 Mar |

LMU publishes months for the exchange offer. Changing the assumed handover from 1 August to 31 July adds one night. TUM has separate eligibility and key collection rules. Neither travel window in Munich is an official exam schedule. The dates in the last two rows illustrate the effect of different contracts for the same trip.

## Recompute the estimate

Each arrival through the night before departure counts once. A room covers dates from the first usable night through the night before check-out. Subtract the covered nights from the stay. Count each separate run of extra nights as one booking. For example, one night before and two nights after the contract mean three nights and two bookings. At the sample rate of €60 per night and €10 per booking the extra cost is €200. Change these prices to actual quotes, including any taxes you intend to count. The estimate excludes rent under the original contract, deposits, unused prepaid days, transport and daytime arrangements.

All examples and source links are in the initial HTML. The planner uses calendar days and integer cents. Edited dates and costs stay in the document. Links to examples reproduce the published values only. The CSV records explicit assumptions in `room_dates_basis`. Its prices are illustrative inputs.

## Reproduce locally

From the repository root, using Python 3 and a checkout that includes the card images, run the following commands.

```sh
python3 -B render.py
python3 -B semester_gaps/verify.py
```

The check enumerates individual nights across 36,300 date and price combinations, then verifies the CSV, localised pages, structured data, citations, cards, feed and sitemap. To regenerate the cards on macOS, run `swift semester_gaps/chart.swift docs/semester-gaps`. For the optional DOM test, install jsdom 26.1.0 locally and run `node semester_gaps/verify-ui.cjs`. It runs against local files and requires no account.
