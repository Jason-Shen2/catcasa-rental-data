# Montesilvano · Rent savings and the last V1 from Pescara

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html) · [English](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html#zh)

An evening comparison by CatCasa, checked 18 December 2026. The homes, rent difference, walking times and extra costs are hypothetical. No accommodation calendars enter this analysis. It is a planning example, separate from the rent census.

## Which service applies?

The [regular V1 notice](https://www.tuabruzzo.it/filovia-la-verde/orari-dal-1-dicembre-2025/126-8.html) lists departures from Pescara, Piazza della Repubblica, towards Montesilvano. The [24 and 31 December notice](https://www.tuabruzzo.it/comunicazioni/bus-urbani-di-pescara-e-pescara-penne-orari-del-24-e-31-dicembre/25-1921.html) includes V1 among services that retain their full timetable. The [25 and 26 December notice](https://www.tuabruzzo.it/comunicazioni/orari-di-natale-dei-bus-urbani-di-pescara-e-della-linea-pescara-penne/25-1914.html) gives a special V1 timetable for Christmas Day and holiday service on 26 December. Its headings refer to Terminal Bus and Grandi Alberghi. Confirm the actual stop, direction and any changes for your specific date.

The [five service rows](v1.csv) store only the last departure per operating evening. January and summer service are outside the scope of the dated example. A post-midnight departure stays with the previous evening and has next_day set to 1. A late departure on an ordinary Friday cannot be used on 25 December 2026.

## Calculation

[3,640 scenarios](dec24-26.csv) cover 91 departure times at five-minute intervals from 18:00 through 01:30, eight walking and boarding allowances and five assumed extra amounts per trip. Each row assumes a single return on each of 24, 25 and 26 December, a total rent saving of €42 and the same hourly plan on all three nights. The web calculator accepts other times, costs and counts.

- Add the access and boarding allowance to the time you set off. Translate post-midnight times to minutes after the start of the service day.
- Subtract this sum from the last departure time on each date. A negative result counts as a late trip. Exactly zero has no margin. It does not guarantee that you can board.
- Multiply the late count by the extra expense for the whole party compared with the other home. Enter the additional expense after allowing for any normal fare savings. Subtract this amount from the rent saving. A negative balance means the lower-rent home costs more overall.

[Leaving at 20:40 with ten minutes for access](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html#en/1240-10-4200-2400-1-0-0-1-1) gives margins of −5, −80 and +70 minutes. The two late trips add €48 at €24 each. The lower rent saves €42, so total expenditure is €6 higher. At €21 each the two homes cost the same.

Run `python3 -B verify_v1.py` and `node verify_v1.cjs` from the repository root for the offline checks. Links encode the language, minutes since the service day began, access time, both euro inputs in cents and counts in the order of the five service rows. No dates, personal identifiers or geolocation are collected by the tool.
