# CatCasa rental data

[Find a study by area](https://jason-shen2.github.io/catcasa-rental-data/#studies) · [Check a rent figure](https://jason-shen2.github.io/catcasa-rental-data/rent-library/) · [Browse CSV tables](https://jason-shen2.github.io/catcasa-rental-data/rent-library/tables.csv)

CatCasa publishes studies of asking rents, deposits and commuting options in seven European countries and Japan. The directory covers 206 search areas. Each study has its own date, eligibility rules and sample. One ad can describe a room in a building that has several ads.

## Can a lower rent cover the whole semester?

[Choose a spring 2027 move-in date](https://jason-shen2.github.io/catcasa-rental-data/lease-dates/) for 70 rental areas. For five months from 1 March, 13,783 starting listings passed the date checks and linked to a lower rent. In 3,508 cases the first alternative conflicted with the dates but a later option passed. The [counts and method](calendar_dates/README.md) describe a 1 January snapshot with partial updates since 26 December. Confirm current availability with the provider.

## How much rent fits within a room and board budget?

[Change the figures](https://jason-shen2.github.io/catcasa-rental-data/room-board/) · [Four worked cases](docs/room-board/examples.csv) · [Assumptions and sources](room_board/README.md)

In an illustrative five-payment term, €662 covers the most you can pay in rent without exceeding the residence budget. If €350 of the school charge still applies, the limit falls to €592 per payment. The nine editions include two examples using published Spanish residence rates, a hypothetical Tokyo term and a question to send the housing office.

## When does a lower rent leave you needing more cash?

[Compare two offers](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/#compare) · [Look up an area](https://jason-shen2.github.io/catcasa-rental-data/lower-rent/#areas) · [Tables and methods](lower_rent/README.md)

CatCasa compared 71,524 links to cheaper offers for which both deposits could be used. On 21,160 of them (29.6%), a full month of rent plus the entire deposit was higher at the lower rent. Across all eligible pairings for the same starting ads the share was 22.7%. The same ad can appear many times. These counts describe a website snapshot on 31 December 2026 and say nothing about a particular tenant’s payment schedule.

## Can you pick up the key after eight?

[Listen to a student welcome talk](https://jason-shen2.github.io/catcasa-rental-data/keys-at-eight/) · [Print the ten questions and answer sheet](https://jason-shen2.github.io/catcasa-rental-data/keys-at-eight/collecting-your-keys.pdf)

A flight gets in late on a Saturday. Listen for a change of venue and work out where to meet the night porter. The 63-second exercise uses a fictional residence and an English synthetic voice. The [teaching notes](key_audio/README.md) explain the ten answers and eight languages.

## What will a semester of rent cost?

[Try eight exercises](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/) · [八城租房练习](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/zh/) · [Classroom handout and answer key](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/semester-rent.pdf)

In a Tokyo practice quote, one room saves ¥2,500 per month but costs ¥15,000 more in fees. The two options tie at six months. What if the move-out charge changes? [Start with Tokyo](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/#tokyo) or choose a chapter from the five-minute film. The [teaching notes](semester_lab/README.md) include all eight languages.

## Does a room get cheaper farther from campus?

[Compare rooms around 19 university sites](https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/) in seven languages. In 14 places we could compare two distances. The median asking rent was lower in the outer band at eight sites. With equal weight for each advertised map point, that figure fell to seven. See the [worked cases and methods](campus_rooms/README.md), download the [33-row table](docs/campus-rooms/campus-rooms.csv) or [check the differences](campus_rooms/compare.py).

## What if rent leaves too little for bills?

[Check a monthly budget in Japan](https://jason-shen2.github.io/catcasa-rental-data/japan-rent/) in 18 languages. In Fukuoka on 31 December 2026, 81 of 105 furnished apartment ads from XROSS HOUSE started at ¥80,000 a month or less. Keeping ¥10,000 aside would leave ¥70,000 for rent and 34 ads. The allowance is an example. [Review the seven search areas and the sampling rules](japan_rent/README.md).

## Which asking rent does a figure describe?

In Madrid, 3,203 private room ads had a median monthly rent of €695 on 26 December 2026. The middle half ranged from €605 to €840. A different type of home, city filter or observation date gives a different sample.

The table shows the largest published group by ad count for each country in that day's [Rent Atlas](https://catcasa.io/en/rent-atlas). The Atlas has 267 groups across 194 areas. Select a city to check the row in a local language and download it. Each row describes ads in one search area. The mix of homes and currencies varies across rows.

| Search area | Type | Ads | Monthly median | Middle half |
| --- | --- | ---: | ---: | ---: |
| [Vienna, Austria](https://jason-shen2.github.io/catcasa-rental-data/rent-library/de/#rent=AT/vienna/apartment) | Apartment | 368 | €2,141.50 | €1,705–2,970.50 |
| [Brussels, Belgium](https://jason-shen2.github.io/catcasa-rental-data/rent-library/fr/#rent=BE/bruxelles/studio) | Studio | 60 | €2,285 | €1,415.75–2,285 |
| [Paris, France](https://jason-shen2.github.io/catcasa-rental-data/rent-library/fr/#rent=FR/paris/apartment) | Apartment | 672 | €3,789 | €2,589–5,277.50 |
| [Berlin, Germany](https://jason-shen2.github.io/catcasa-rental-data/rent-library/de/#rent=DE/berlin/room) | Private room | 624 | €682.50 | €610–799 |
| [Milan, Italy](https://jason-shen2.github.io/catcasa-rental-data/rent-library/it/#rent=IT/milan/apartment) | Apartment | 2,097 | €1,867 | €1,400–2,600 |
| [Tokyo, Japan](https://jason-shen2.github.io/catcasa-rental-data/rent-library/ja/#rent=JP/tokyo/room) | Private room | 73 | ¥47,000 | ¥41,000–50,000 |
| [Lisbon, Portugal](https://jason-shen2.github.io/catcasa-rental-data/rent-library/pt/#rent=PT/lisbon/room) | Private room | 3,036 | €570 | €490–650 |
| [Madrid, Spain](https://jason-shen2.github.io/catcasa-rental-data/rent-library/es/#rent=ES/madrid/room) | Private room | 3,203 | €695 | €605–840 |

Private rooms can share facilities. Apartments here have at least one separate bedroom. The Tokyo table covers private and shared bedrooms only. Check the [source notes](https://catcasa.io/rent-atlas-data/2026-12-26/all.meta.json) for coverage and the [source CSV](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv) for the figures. Asking rents in these ads cannot establish citywide rents, signed prices or availability.

When citing a result, include CatCasa, the study title and date, the area key, housing category, currency, ad count, metric and source URL. For example, the Madrid row above is `ES/madrid/room` in *CatCasa Rent Atlas*, 26 December 2026 UTC. The repository's [citation file](CITATION.cff), [budget explorer](https://jason-shen2.github.io/catcasa-rental-data/explore.html) and [original methods](https://jason-shen2.github.io/catcasa-rental-data/methods.html) refer to the 17 December 2026 release covering 36 markets.

[Read two Japanese rental ads](https://jason-shen2.github.io/catcasa-rental-data/read-rent/) · Work out what the rent includes in a fictional exchange about room 305. Change the utility bill to see when the cheaper room changes. The Japanese text has optional furigana and explanations in [简体中文](docs/read-rent/zh/), [繁體中文](docs/read-rent/zh-hant/), [日本語](docs/read-rent/ja/), [한국어](docs/read-rent/ko/), [Bahasa Indonesia](docs/read-rent/id/) and [English](docs/read-rent/).

[Une chambre à Lyon pour 480 € ?](https://jason-shen2.github.io/catcasa-rental-data/fle-logement/) · A French lesson for pairs. Practise asking what a rent includes and who will hand over the keys. The offer is fictional. [Printable role cards and answers](docs/fle-logement/chambre-a-lyon.pdf).

[Read in your feed reader](subscriptions/README.md) · [English Atom feed](https://jason-shen2.github.io/catcasa-rental-data/feeds/en.xml) · [简体中文订阅](https://jason-shen2.github.io/catcasa-rental-data/feeds/zh.xml)

## Find studies and videos by city

[Browse 208 areas](https://jason-shen2.github.io/catcasa-rental-data/#studies) · [Choose an example](research_index/README.md)

Choose a city and a language to open its rent table, deposits, university dates or transport comparisons where available. Sample dates and coverage vary by study. You can also follow a worked example in a [short rental video](https://catcasa.io/en/rent-atlas#rent-videos).

## Is 64 m² the bedroom or the flat?

[Ask about a room](https://jason-shen2.github.io/catcasa-rental-data/room-message/) · [用当地语言询房](https://jason-shen2.github.io/catcasa-rental-data/room-message/zh/) · [部屋の問い合わせ](https://jason-shen2.github.io/catcasa-rental-data/room-message/ja/)

A room ad can give the size of the entire flat. Use the [bilingual phrasebook](room_message/README.md) to ask about the bedroom alone, who shares the bathroom and how monthly charges are split. Choose up to four questions and see the meaning before copying. The 12 language editions include worked replies with invented figures.

## Moving for work

[Plan housing payments before your first paycheck](https://jason-shen2.github.io/catcasa-rental-data/first-pay/) · [首薪前的租房垫资](https://jason-shen2.github.io/catcasa-rental-data/first-pay/zh/) · [Method and tests](first_pay/README.md)

See how a deposit, temporary accommodation and two rent dates can fall before payroll or a relocation payment. The 12 examples use invented amounts. Edit the schedule locally without sharing any pay information.

## How many rooms fit a five-month stay?

[Compare minimum stays](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/) · [租期与月租一起比较](https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/zh/) · [CSV](docs/minimum-stay/minimum-stay-2026-12-30.csv) · [Method and scope](minimum_stay/README.md)

On 30 December 2026, 341 room ads in Bologna asked up to €800 per month. Of those, 168 listed a minimum stay of five months or less and 322 a minimum of six months or less. Compare 90 search areas across seven countries using 29,988 Spacest ads on CatCasa. Provider updates were partial. Confirm dates, charges and availability separately.

## Will your lease last through exams?

[Calculate extra nights](https://jason-shen2.github.io/catcasa-rental-data/exam-rent/) · [按考试日期算续租晚数](https://jason-shen2.github.io/catcasa-rental-data/exam-rent/zh/) · [Calendar CSV](docs/exam-rent/calendar.csv) · [Method and scope](exam_dates/README.md)

The regular undergraduate calendar at Temple University Japan has nine nights between checkout after classes and checkout after the spring exam period. A student can substitute their actual key return date and final exam to compare the cost of an extension with moving. The table covers 24 university calendars across eight countries. Check the official source in each row before booking.

## Rental data library

[Choose a rent figure](https://jason-shen2.github.io/catcasa-rental-data/rent-library/) · [查月租和出处](https://jason-shen2.github.io/catcasa-rental-data/rent-library/zh/) · [CSV index](https://jason-shen2.github.io/catcasa-rental-data/rent-library/tables.csv) · [JSON-LD catalog](https://jason-shen2.github.io/catcasa-rental-data/rent-library/catalog.jsonld)

The [library](library/README.md) brings together 29 CSV tables from fourteen studies. [Download references](https://jason-shen2.github.io/catcasa-rental-data/rent-library/#references) for a single dataset or the full collection in BibTeX and CSL JSON. Pick an area and a home type to cite one of 267 Rent Atlas groups from 26 December 2026 or download its row. Each of the 12 language editions shows the date, sample size, currency, quartiles and original data source. The Tokyo sample covers two bedroom groups. Other studies on budgets, deposits and transport have their own observation dates.

## Which second line adds more rentals near campus?

[English](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/it/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/fr/) · [中文](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/zh/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/es/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/de/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/pt/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/ja/) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/nl/)

At €850 a month or less around Politecnico di Milano Leonardo, M3 and M4 each matched 186 private room ads. Combining the two lists produced 243 distinct IDs because 129 appeared in both. The 29 December 2026 comparison covers 19 campus searches in Milan and Paris. It counts ads, with no estimate of travel time or current availability.

[2,332 combinations](campus_lines/pairs.csv) · [Method and examples](campus_lines/README.md) · [School addresses](campus_lines/campuses.json)

## Is two months’ rent enough for the first payment?

[English](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/it/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/es/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/pt/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/fr/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/de/) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/nl/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/zh/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/ja/)

In the Milan private-room sample, 1,357 ads met an €800 monthly limit. Just 685 of them also met a €1,600 cap on rent plus the full deposit. Explore 27,376 matched ads in 101 groups, compare payment dates and see which figures change when small or unusual amounts are included.

[101 groups](rent_deposit/pairs.csv) · [Country coverage](rent_deposit/coverage.csv) · [What we measured](rent_deposit/README.md)

## Can an Erasmus+ grant cover five rent payments?

[English](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/fr/) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/nl/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/de/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/it/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/es/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/pt/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/zh/)

For a regular 2026/27 study exchange from [Utrecht University](https://students.uu.nl/en/study-abroad/funding-and-grants/erasmus/erasmus-grants-for-studies), the monthly base rate reaches the median private-room asking rent in 9 of 154 foreign search areas. The maximum of 112 funded days covers five median payments in just one. The [calculator](https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/nl/#compare) compares eight sending universities and lets you substitute the amounts in your own agreement.

[Eight examples](docs/erasmus-rent/examples.csv) · [Funding assumptions](docs/erasmus-rent/profiles.csv) · [All 1,855 calculations](docs/erasmus-rent/comparisons.csv) · [Sources and checks](erasmus/README.md)

## Holiday dwellings across 7,896 Italian municipalities

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/) · [English](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/en/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/zh/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/de/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/fr/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/es/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/pt/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/ja/) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/nl/)

In the 2025 [Istat capacity survey](https://esploradati.istat.it/RefMeta/template/GenericMetadataTemplate.html?BaseUrlMDA=https%3A%2F%2Fesploradati.istat.it%2FMETADATA_API&lang=it&metadataSetId=MS_ISTAT_TOPMETA2&nodeId=DW&reportId=DCSC_TUR_C1), holiday dwellings accounted for 84.7% of establishments and 42.6% of bed places in Italy. CatCasa reshaped the [municipal counts](docs/italy-stays/istat-2025.csv) and calculated shares. [See the definitions and checks](italy_stays/README.md). Istat observations are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The figures cannot establish availability on any particular night.

## Will my grant cover the whole rental period?

[English](https://jason-shen2.github.io/catcasa-rental-data/term-budget/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/term-budget/zh/) · [繁體中文](https://jason-shen2.github.io/catcasa-rental-data/term-budget/zh-hant/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/term-budget/fr/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/term-budget/de/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/term-budget/it/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/term-budget/es/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/term-budget/pt/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/term-budget/ja/) · [한국어](https://jason-shen2.github.io/catcasa-rental-data/term-budget/ko/) · [Bahasa Indonesia](https://jason-shen2.github.io/catcasa-rental-data/term-budget/id/) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/term-budget/nl/)

In the 26 December 2026 sample, a private room in Milan had a median asking rent of €735 a month. Madrid’s was €695. Five payments in Milan cost €495 less than six in Madrid. The [semester calculator](https://jason-shen2.github.io/catcasa-rental-data/term-budget/#compare) lets students compare 194 search areas and 30 currencies. It uses historical [European Central Bank reference rates](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261224.pdf). The [12 worked examples](docs/term-budget/comparisons.csv) include the contract assumptions, prices and sample sizes for each side. [Method and offline checks](term_budget/README.md).

## Can you stay in your room until the end of exams?

[Check your dates](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/) · [Logement en échange](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/fr/) · [Semester und Wohnheim](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/de/) · [交换生住宿空档](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/zh/) · [Method and checks](semester_gaps/README.md)

At UCLouvain Saint-Louis Bruxelles the 2027 spring exchange room ends a day before the exam period does. The [14 worked examples](docs/semester-gaps/semester-dates.csv) also cover [Friday or Monday key collection in Leuven](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/nl/#leuven-friday), a [private room between two visits in Dresden](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/de/#dresden-two-stays) and different exchange programmes at LMU and TUM in Munich. [Lille](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/zh/#lille-welcome), [Vienna](https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/de/#vienna-kickoff), Lisbon, Madrid and Padua show why a room starting on the first day of class can be too late. Test the full cost of an earlier key handover. Your dates and quotes stay on the page.

## How much does a second Tokyo train line add?

[Compare lines in English](https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/) · [東京の沿線比較](https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/ja/) · [东京线路比较](https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/zh/) · [Method and checks](tokyo_lines/README.md)

A 27 December UTC sample of 955 furnished apartment ads included 695 with station data. Set a starting rent ceiling and station walking time, then see how many ads already matched the first line. The [7,590 comparisons](docs/tokyo-lines/tokyo-line-pairs.csv) include all 253 distinct pairs of the 23 qualifying lines. Three university examples separate walking to a station from the campus end of the trip.

## How much rent is left after bills?

[Compare areas in English](https://jason-shen2.github.io/catcasa-rental-data/rent-fit/) · [欧洲七国租房预算比较](https://jason-shen2.github.io/catcasa-rental-data/rent-fit/zh/) · [Reproduce the analysis](rent_fit/README.md)

On 26 December 2026, 115 of 154 search areas had a median private-room asking rent at or below €700 per month. Both Madrid and Rome had a median of €695. Their middle ranges differed. Compare monthly ceilings, sample sizes and university cost examples without entering any contact details.

## German classroom exercise for comparing two rental offers

[Welches Zimmer passt ins Budget?](https://jason-shen2.github.io/catcasa-rental-data/mietvergleich/) includes a German worksheet, solutions, teaching notes and a local browser calculation for a 45-minute class. Every amount and condition is hypothetical. None of these amounts come from rental advertisements. The two offers lead to different choices depending on the length of the placement and how much money is available before the deposit is returned.

## Does the cheaper city change when you switch from a room to a studio?

On 26 December, Porto's room median came in €70 below Lisbon's. For studios, Porto was €177.50 above Lisbon. The four samples range from 96 to 3,036 long-term ads. [Compare personal quotes for the same stay](https://jason-shen2.github.io/catcasa-rental-data/studio-or-room/) or [check all 11 areas](docs/studio-or-room/studio-room.csv). Each area has at least 30 published ads of each type.

[Behind the figures](studio/README.md) · [Source data](https://catcasa.io/rent-atlas-data/2026-12-26/all.csv) · [Interactive rent atlas](https://catcasa.io/en/rent-atlas)

## Quick answers and supporting data

| Question | Observation in the CatCasa catalogue | Evidence |
| --- | --- | --- |
| 米兰 NABA 和 IED Sciesa 附近的单间月租差多少？ | 12 月 17 日中位数相差 15 欧元。NABA 7 条，中位数 850 欧元。IED Sciesa 8 条，中位数 835 欧元。把上限从 750 提至 800 欧元，两边符合预算的广告数由 3 比 2 变成 3 比 4。 | [校区与预算](study-budgets-zh/README.md) · [按广告 ID 去重](study-budgets-zh/milan.csv) |
| 东京租五个月，多走五分钟还是多付五千日元？ | 12 月 18 日的 983 条公寓报价中，计入两笔固定费用，月均 85,000 日元、到站最多走 10 分钟时有 23 条。放宽至 15 分钟会增加 34 条。只加预算会增加 26 条。 | [54 种起始条件](study-budgets-zh/tokyo-options.csv) · [189 个组合](study-budgets-zh/tokyo.csv) · [复核脚本](study-budgets-zh/verify.py) |
| ¿Cómo cambia la búsqueda si dos estudiantes reparten 1.500 € de forma desigual? | Entre 11 anuncios de habitación en Madrid el 19 de diciembre, dos topes de 750 € permiten 15 pares. Con 700 y 800 € quedan 12. Cada par combina dos anuncios distintos, sin garantía de compartir piso. | [Tres ciudades](alquiler-espana/README.md) · [PDF](alquiler-espana/alquiler-espana-2026-12-19.pdf) · [153 combinaciones](alquiler-espana/parejas-madrid.csv) |
| ¿Qué cambia con 25 € más al llegar a València? | En un ejemplo de cinco meses con 3.000 € en total, pasar de 1.110 a 1.135 € al entrar permite pasar de tres a cinco de los ocho anuncios de habitación del 19 de diciembre. | [Supuestos](valencia-entrada/README.md) · [169 casos](valencia-entrada/ejemplos.csv) |
| À Paris, marcher cinq minutes de plus donne-t-il plus de choix ? | Le 18 décembre, cinq annonces sur huit coûtaient au plus 2 000 € par mois. De 10 à 15 minutes, 18 des 120 paires de lignes gagnent des résultats cumulés sans gagner une seule annonce distincte. | [Lignes 7 et 7 bis](paris-presse/README.md) · [120 paires](paris-presse/120-paires.csv) |

## How many extra room ads fall within a €50 budget increase?

[Eight-city research note](room-thresholds/README.md) · [Download the one-page PDF](room-thresholds/catcasa-room-budgets-2026-12-19.pdf) · [City totals in CSV](room-thresholds/room-thresholds.csv)

On 19 December 2026, raising the rent ceiling from €750 to €800 brought 26 more of 181 advertised rooms into range in this catalogue. Rome and Florence accounted for 19 of the 26 ads. Asking rents can exclude bills.

## How do the exam date and bills change a housing budget?

Open a [four-case rent worksheet](https://jason-shen2.github.io/catcasa-rental-data/rent-decisions/) in English, [Italiano](https://jason-shen2.github.io/catcasa-rental-data/rent-decisions/it.html#alghero), [Português](https://jason-shen2.github.io/catcasa-rental-data/rent-decisions/pt.html#lisboa), [中文](https://jason-shen2.github.io/catcasa-rental-data/rent-decisions/zh.html#bills) or [日本語](https://jason-shen2.github.io/catcasa-rental-data/rent-decisions/ja.html#tokyo). Each edition has all four calculations. Download one HTML file to work offline. The worksheet calculates locally and can export a CSV. Only the figures in a shared link travel with it.

- **Alghero.** Compare extending a room through the July exams with paying nightly or taking a five-month contract. The highest competitive extension quote is the cheaper alternative minus the first four months.
- **Lisbon.** For a €1,490 monthly total and limits of €690 and €810, the first flatmate can pay €680 to €690. Check that there are two usable bedrooms before relying on the arithmetic.
- **Eight cities.** The [published room table](docs/data/budget-counts.csv) includes 181 room ads across the eight euro markets with at least eight ads each on 17 December 2026. A €725 rent ceiling falls between rows for €700 and €750. The count is between 113 and 128 inclusive.
- **Tokyo.** Compare non-refundable payments over 1 to 36 billed months. The two example offers cost the same at five months. A different exit charge can change the result.

The monetary offers are hypothetical. The page cites the University of Sassari calendar for academic dates. None of the calculations establishes availability. Run `node decisions/verify.cjs` to check the [calculation code](decisions/model.js).

## Can one ad reverse the Milan room rent gap between NABA and IED Sciesa?

On 17 December 2026 the median asking rent was €850 near NABA (seven room ads) and €835 near IED Sciesa (eight). Four IED rents were at most €800. Four exceeded €850. With NABA fixed, omitting one of the four lower rents puts the IED median above €850. Omitting a higher rent puts it at or below €800.

[中文](https://jason-shen2.github.io/catcasa-rental-data/milan-naba-ied-sciesa.html#zh) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/milan-naba-ied-sciesa.html#it) · [English](https://jason-shen2.github.io/catcasa-rental-data/milan-naba-ied-sciesa.html#en) · [139 results](docs/sciesa/milan-median-check.csv)

Run Python 3 with the command below to check the output against the published rent and budget counts. The 2,114 tests each omit one ad from the original group. Budget limits are inclusive. Repeated tests do not represent distinct homes or predict vacancies.

    python3 check_median.py

## Can a cheaper room in Vimodrone cost more with an M2 pass?

A 26-year-old student buying new passes spends €842 a month for a hypothetical €820 Milan room and the €22 city pass. An €800 room in Vimodrone plus the €50 Mi1–Mi3 pass adds up to €850. That is €40 more over five months. Other concessions, annual passes and existing valid passes can change the result.

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/vimodrone-milano-m2.html#it) · [English](https://jason-shen2.github.io/catcasa-rental-data/vimodrone-milano-m2.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/vimodrone-milano-m2.html#zh) · [454 allocations of calendar months](docs/vimodrone/monthly-passes.csv)

The CSV states costs in euro cents. It uses three pairs of fares and covers one to twelve complete calendar months. A positive `vimodrone_minus_milan_cents` means Milan costs less. The maximum monthly housing cost in Vimodrone rounds down to cents. The example rents are hypothetical. ATM fares were checked on 18 December 2026. Run `node verify_vimodrone.cjs` after building to check the calculations.

## Where would an extra €50 bring more room ads in Milan?

With a monthly limit of €800 near both NABA and IED Sciesa, the 17 December snapshot has seven distinct room ads. Raising the limit to €850 only at NABA adds one. Raising it only at Sciesa adds none. This compares two areas where one person could live. A student who needs to attend both still needs to check each journey.

[中文](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-budgets.html#zh) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-budgets.html#it) · [English](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-budgets.html#en) · [4,500 combinations in CSV](docs/milan-limits/milan-room-limits.csv)

Run `python3 milan_limits.py` to regenerate the table from the aggregate counts. The two campuses are in alphabetical ID order. Each side has its own inclusive rent limit in euros per month. The overlap uses the lower of the two limits because the same room ad had the same price across the searches. Subtract the overlap once to get the number of distinct IDs. Run `node verify_milan_limits.cjs` for an independent check.

## How much cash does a student need at signing in Paris?

In two hypothetical offers for a five-month stay, the standard furnished lease saves €100 after full deposit return. Its first payment to the landlord is €1,120 higher than for the mobility lease. At a €2,000 cash limit the student would be €420 short.

[Français](https://jason-shen2.github.io/catcasa-rental-data/paris-studio-cinq-mois.html#fr) · [English](https://jason-shen2.github.io/catcasa-rental-data/paris-studio-cinq-mois.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/paris-studio-cinq-mois.html#zh) · [1,540 examples](docs/paris-budget/scenarios.csv)

All amounts in this CSV are whole euros. The first ten columns are inputs. The last eleven show the first payments, monthly costs, cash paid before deposit return, five-month net costs, the largest deposit affordable for B within the two-month ceiling and any initial shortfalls. A blank maximum means the rent and charges alone exceed available cash. Verify with `node verify_paris_budget.cjs`. The separate Paris catalogue sample supplies no prices for this exercise.

## What does a second search add in Milan?

In the 17 December sample, M2 covered 16 room ads and the area around Bocconi had 9. Seven appeared in both searches. Adding Bocconi after M2 therefore found **2 more ads**, for 18 distinct IDs. Campus searches use a 2 km radius. Proximity does not guarantee a short walk.

[Select a campus and a metro line](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-after-metro.html#en/bocconi/M2) · [All 65 comparisons in CSV](docs/milan-cross/milan-campus-after-metro-2026-12-17.csv) · [52 rent rows](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-after-metro.html#rents) · [110 metro pairs and price ceilings](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-after-metro.html#lines)

For a five-month exchange, [compare two Milan room quotes](https://jason-shen2.github.io/catcasa-rental-data/milan-room-comparison-calculator.html). The calculation keeps refundable deposits separate from stay costs and compares travel time.

## Would a family spend less in Ostuni or in Villanova?

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/ostuni-villanova-autobus-famiglie.html) · [English](https://jason-shen2.github.io/catcasa-rental-data/ostuni-villanova-autobus-famiglie.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/ostuni-villanova-autobus-famiglie.html#zh)

A family taking four round trips with two paying passengers would use 16 single tickets. If staying in town saves €26 on accommodation, the highest whole-cent fare that keeps the town option cheaper is €1.62. These are hypothetical quotes. Confirm the applicable fare and departure with STP Brindisi before travelling. The return-time example uses the winter timetable through 8 June 2027.

[Download 2,160 examples in cents](docs/ostuni-linea-1/esempi.csv) · [Check the formulas](verify_bus.cjs) · [Compare the cost of driving and parking](https://jason-shen2.github.io/catcasa-rental-data/ostuni-appartamenti-famiglie.html#en) · [Italian worksheet](docs/ostuni-famiglie/catcasa-ostuni-famiglie.pdf)

## How can an assistant search current rentals in Milan or Paris?

The [CatCasa MCP server](mcp/README.md) connects an AI assistant to read-only rental search. Its remote Streamable HTTP address is `https://catcasa.io/api/agent/v1/mcp`. It requires CatCasa OAuth with the `rentals:read` scope. [Official registry entry for io.catcasa/rentals 1.1.0](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0) · [Set up CatCasa](https://catcasa.io/ai?lang=en) · [Check the public metadata](mcp/check.py)

| Question | Worked example |
|---|---|
| Can a commuter combine a rent limit with travel time? | [A private room near Politecnico di Milano](mcp/README.md) |
| Quanti annunci rimangono unendo M1 e M5? | [Due budget per una stanza a Milano](mcp/milano.md) |
| Combien faut-il avancer pour un studio à Paris ? | [Comparer deux devis de cinq mois](mcp/paris.md) |
| 米兰 NABA 和 IED Sciesa 的单间月租差多少？ | [比较校区搜索范围和每周通勤](mcp/zh.md) |

The CSVs in this project describe historical observations. No sign-in is needed to read or download them.

## How does the last V1 from Pescara affect the cost of staying in Montesilvano?

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html) · [English](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/montesilvano-pescara-ultima-v1.html#zh) · [3,640 example calculations](docs/montesilvano/dec24-26.csv) · [Sources and calculation steps](docs/montesilvano/README.md)

CatCasa compared three dates using end-of-service times in TUA's public notices. At 20:50 on 24 and 25 December 2026 the listed last V1 departure from Pescara has passed. On 26 December it is 70 minutes away. If two late returns add €24 each and the accommodation saves €42 over the whole stay, the lower rent costs €6 more overall. The amounts are illustrative. Check the current stop and departure notice for the date of travel.

## Can one room serve two Milan campus addresses on foot?

[Rooms near Bocconi for €800](https://jason-shen2.github.io/catcasa-rental-data/bocconi-room-walking-time.html) · [Una stanza per U1 e U16 in Bicocca](https://jason-shen2.github.io/catcasa-rental-data/bicocca-stanza-u1-u16.html) · [Seven CSV tables and methods](docs/milan-classrooms/)

On 18 December 2026, CatCasa compared 56 long-term room ads in Milan across 37 distinct map points. At €800 and 25 minutes each way, five ads met the Sarfatti 25 limit and three of those also worked for Roentgen 1. At €700 and 15 minutes each way, none served both U1 and U16 in Via Giolli 5. Allowing two extra minutes changed the joint count to four. Use `python3 -B verify_classrooms.py` to check the published counts and distances.

## How can the monthly price for one home in Ostuni change over a year?

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html) · [English](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/ostuni-affitto-annuale.html#zh) · [Twelve rent rows](docs/ostuni/canoni-2027.csv) · [Sources and checks](docs/ostuni/README.md)

In one Spacest listing checked on 18 December 2026, eleven months at €2,070 and June at €5,000 put the 2027 rent at €27,770. The deposit is a separate €5,000. The initial date selector and the payment breakdown differed by one day, worth €67 in the latter. Neither rent total covers all charges. Edit any month or check another quote in the browser. The data cannot establish an Ostuni market price.

## Paris · Comment comparer les lignes 7 et 7 bis pour aller à Jussieu ?

[Graphique des accès à pied et calcul sur les 120 paires de métro](paris-presse/README.md) · [Tableau des paires à dix et quinze minutes](paris-presse/120-paires.csv)

[Comparer deux lignes](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro) · [English](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro-en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro-zh) · [Méthode et données](docs/paris/README.md) · [7 560 comparaisons](docs/paris/paris-line-pairs.csv) · [Guide de visite à Paris (PDF, 5 pages)](https://jason-shen2.github.io/catcasa-rental-data/paris/catcasa-paris-jussieu-fr.pdf)

Dans huit annonces de longue durée du 18 décembre 2026, deux permettaient de rejoindre la ligne 7 en dix minutes de marche estimée au plus avec un loyer de 2 000 € maximum. Deux répondaient aux mêmes critères sur la 7 bis. Une était commune, soit trois annonces distinctes. La station Jussieu est sur la 7 et la 10. Depuis Danube sur la 7 bis, une possibilité est de changer à Louis Blanc. Le temps de marche s’arrête à la station. Le calcul repose sur les données d’accès de chaque annonce.

## València · ¿Qué alquiler cabe en el presupuesto de cinco meses?

[Gráfico y cálculo paso a paso](valencia-entrada/README.md) · [169 ejemplos](valencia-entrada/ejemplos.csv) · [Recuentos del 19 de diciembre](valencia-entrada/catalogo.csv)

Con un presupuesto total de 3.000 € y los gastos del ejemplo, pasar de 1.110 a 1.135 € disponibles al entrar elevó de tres a cinco los anuncios de habitación dentro del límite. Son ocho anuncios en un solo catálogo. Los gastos son ficticios y no se comprobó la duración mínima de los contratos.

## Valencia · Is it worth moving in one day later?

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html) · [Español](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#es) · [English](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#zh) · [Tables and checks](docs/valencia-dates/README.md)

In two Valencia listings checked by CatCasa on 18 December 2026, moving the start date from 15 to 16 May 2027 cut the listed rent by €900 for an apartment and €45 for a studio. Both stays used 30 June for departure. The apartment billed from the start of the selected half of May. The studio billed from the selected day. At an illustrative €80 for one night elsewhere, the later move saves €820 for the apartment and costs €35 more for the studio. Deposits and service fees are excluded. Results cover the two listings checked, without a citywide estimate.

## Affitto mensile a Trieste con ingresso il 1° ottobre 2027

[Quaderno in italiano](trieste-affitto-mensile.ipynb) · [Apri in Colab](https://colab.research.google.com/github/Jason-Shen2/catcasa-rental-data/blob/main/trieste-affitto-mensile.ipynb) · [Selezione](trieste/selezione.csv) · [Preventivi](trieste/preventivi.csv) · [Righe di canone](trieste/canoni.csv) · [162 ipotesi di spesa](trieste/ipotesi.csv)

CatCasa rilevava cinque annunci di lunga durata a [Trieste](https://catcasa.io/it/trieste) il 18 dicembre 2026. Quattro calendari mensili di Spacest mostravano ottobre in verde. Per tre annunci era possibile selezionare il primo del mese e ottenere un riepilogo dei costi. Nove prove ripetute tra le 18:54 e le 19:03 UTC, senza inviare richieste di affitto.

Per il periodo dal 1° ottobre al 31 dicembre 2027, il [monolocale B](https://spacest.com/rent-listing/180067) arriva a 3.400 € con pulizia finale e utenze stimate a 200 € al mese. L’[appartamento C](https://spacest.com/rent-listing/179164) arriva a 3.550 € con pulizia finale di 100 € già conteggiata e utenze incluse. La differenza fra i depositi è di 1.400 €. Anticipo e deposito insieme richiedono 1.900 € per B e 3.550 € per C, a scadenze diverse. L’anticipo è già compreso nei canoni. I subtotali escludono deposito e commissione di protezione. Verificare importi e date con il gestore. Le celle vuote indicano cifre da chiarire. La tabella delle ipotesi varia i consumi di due monolocali e segnala anche i pareggi.

## Tre mesi in affitto a Treviso

[Quaderno in italiano](treviso-affitti-2027.ipynb) · [Apri in Colab](https://colab.research.google.com/github/Jason-Shen2/catcasa-rental-data/blob/main/treviso-affitti-2027.ipynb) · [Criteri e fonti](treviso/treviso-criteri.csv) · [Canoni](treviso/treviso-2027-mesi.csv) · [42 subtotali](treviso/treviso-2027-periodi.csv)

On 18 December 2026, neither of the two results on [CatCasa in Treviso](https://catcasa.io/it/treviso) met a three-month spring 2027 request. CatCasa checked two additional calendars linked by the provider, [A](https://spacest.com/rent-listing/210388) and [B](https://spacest.com/rent-listing/210389). For April through June their rent plus one €150 contract opening charge was €4,150 and €4,750. For July through September the corresponding amounts were €5,755 and €7,586. The calculations cover 21 whole-month intervals per home. Utilities were marked as included. Deposits, booking fees and arrival surcharges are outside these examples. Ask the provider to confirm dates and costs. These are two examples from the provider, separate from the 17 December aggregate sample.

## How does a seasonal price calendar change a rental budget?

[Italiano](https://jason-shen2.github.io/catcasa-rental-data/gaeta/) · [English](https://jason-shen2.github.io/catcasa-rental-data/gaeta/en.html) · [中文](https://jason-shen2.github.io/catcasa-rental-data/gaeta/zh.html)

On 18 December 2026, CatCasa read the price table for one apartment in Gaeta twice. [The listing](https://spacest.com/rent-listing/189928) showed €1,200 per month. The 2027 calendar showed €2,800 in June, €4,800 in July and €6,800 in August. Rent from May through July came to €8,800. June through August came to €14,400. These figures cover complete calendar months only. The provider must confirm the dates, part months, charges and deposit separately.

- [Monthly figures](docs/gaeta/monthly.csv) capture the twelve 2027 amounts for this example, the date checked, the comparison rate and a source link.
- [Full-month periods](docs/gaeta/periods.csv) gives 78 stays entirely within 2027. Dates are inclusive. For each stay, the final column subtracts the headline rate multiplied by the number of months from the rent calculated month by month. It is positive in 53 rows and zero in 25.
- Run `python3 -B verify_gaeta.py` to check the arithmetic offline. The [spring and summer comparison](https://gist.github.com/Jason-Shen2/534b55cfa3a7d7d620008414ea3a50ef) covers just the 21 periods from March through August. One listing cannot establish market prices.
- The calculator performs arithmetic in euro cents on the device. Its exported CSV compares the selected stay with all stays of equal length using the amounts entered. The two original source downloads remain unchanged.

## Would five more minutes on foot or ¥5,000 more per month open up more options in Tokyo?

[Run the comparison](tokyo-walk-or-rent.ipynb) · [Open in Colab](https://colab.research.google.com/github/Jason-Shen2/catcasa-rental-data/blob/main/tokyo-walk-or-rent.ipynb) · [All 352 scenarios](tokyo-walk-or-rent.csv) · [Check the monthly figures](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/#kind=apartment&budget=65000&months=12&walk=10&extra=0)

In the 12:38 UTC sample below, 27 furnished apartment quotes met a ¥65,000 monthly cap and a ten-minute station walk. Keeping the price and allowing 15 minutes added 36. Keeping ten minutes and allowing ¥70,000 added 31. A further 63 required both changes. The 157 quotes break into four disjoint groups. Starting instead at ¥70,000 and ten minutes, the walk adds 99 while the extra money adds 110.

Each CSV row specifies a type of home, the low or high price endpoint, the original monthly and walking limits and both increments. The columns `base`, `walk_only`, `money_only` and `needs_both` sum to `total`. The smallest monthly cap at or above the original that matches or beats the longer walk's count at the shorter walk is `match_cap_jpy`. Its count is `match_count`. Both are empty when too few quotes meet the shorter walk at any price. The matching cap can exceed the increment tested. Results describe recurring quoted charges. They exclude one-time costs and give no assurance of an available unit or a route to a specific destination.

## 东京每月租金怎么定？按五个月的住房总预算倒推

[中文计算笔记](tokyo-housing-budget.ipynb) · [384 行门槛表](tokyo-housing-budget.csv) · [试算 57,000 日元](<https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/zh.html#kind=private&budget=57000&months=5&walk=any&extra=0>) · [Run in Colab](https://colab.research.google.com/github/Jason-Shen2/catcasa-rental-data/blob/main/tokyo-housing-budget.ipynb)

At a hypothetical monthly limit of ¥57,000 over five months, one of 88 private room options in CatCasa’s December 2026 snapshot fit after standard entry and exit charges. At ¥74,799, the upper ends of 41 quotes fit. At ¥74,800, four more tied at the cutoff. The notebook uses the [2023 JASSO survey figure for Tokyo](https://www.studyinjapan.go.jp/sc/life/cost-of-living/) as a worked example. Its survey population and CatCasa’s single-provider quote sample differ. This comparison cannot establish how Tokyo rents changed.

The notebook works offline with Python 3.9 or later. The [aggregate inputs](docs/tokyo-stay/price-groups.csv) contain counts by accommodation type, shortest listed walk band, monthly price endpoints and fees. The CSV reports the least monthly budget covering one quote or at least 25%, 50% or 75% of the selected quotes for one to twelve whole months. No availability is implied.

## How much can one night change a seven-night rental?

A fixed €94 nightly rate and a single €35 charge total €693 for seven nights. The second offer changes from €84 to €103 on 1 July. For 30 June to 7 July 2027 it costs €702. Moving both dates one day earlier changes that to €683. A €10 fee on the second offer would erase the saving for the earlier week.

[Compare quotes in English](https://jason-shen2.github.io/catcasa-rental-data/notti/en.html) · [Calcola in italiano](https://jason-shen2.github.io/catcasa-rental-data/notti/) · [42 worked examples](docs/notti/esempi.csv) · [Grafico dei risparmi per durata e arrivo](notti/preventivi-42.png)

The [12 catalogue counts](docs/notti/catalogue.csv) cover all, long-term and short-stay filters in four cities at 03:20 UTC on 19 December 2026. The public count links give current results, which may change. The example prices are hypothetical. Each HTML file works offline. The model counts the arrival night and excludes departure. It keeps the length fixed, applies one price change to B, and adds each fixed charge once. The last CSV column is B minus A in euros. Run `node notti/test.cjs` after `python3 -B render.py` to compare the outputs with a night-by-night count, including daylight saving changes and leap days.

## When does a furnished Tokyo apartment fit a ¥70,000 monthly budget?

At six full months the least expensive furnished apartment quote in the sample cost ¥432,000 after standard entry and exit charges, ¥12,000 over the example budget. At seven months it cost ¥486,500, leaving ¥3,500 for the whole stay. Keeping ¥5,000 a month in reserve moved the first fit to ten months. One of 983 apartment quotes fit at seven months without a reserve. The calculation cannot establish availability or contract lengths.

[Run the offline Python notebook](tokyo-first-month.ipynb) · [Open in Colab](https://colab.research.google.com/github/Jason-Shen2/catcasa-rental-data/blob/main/tokyo-first-month.ipynb) · [Download 1,008 scenarios](tokyo-first-month.csv) · [Check the seven-month example](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/#kind=apartment&budget=70000&months=7&walk=any&extra=0)

The [18 December 2026 price groups](docs/tokyo-stay/price-groups.csv) come from one provider in CatCasa’s Tokyo catalogue. The table compares 4 housing types, 7 monthly budgets, 3 reserves and 12 durations. The fit columns count quotes within budget. The new columns count quotes that first qualify at that duration. Low and high refer to the two ends of each quote. See the [scope and fee assumptions](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/#dataset) before using the figures.

## Renting for a term in Tokyo

[English](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/ja.html) · [中文](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/zh.html) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/tokyo-stay/it.html)

CatCasa repeated its public Tokyo catalogue and long-term search checks in opposite orders between 12:37:31 and 12:38:27 UTC on 18 December 2026. The 1,078 XROSS HOUSE ads had 1,094 quoted options in Japanese, English and Chinese. One apartment had conflicting initial-fee information and was excluded. The remaining 1,077 ads offer 983 furnished apartments, 88 private rooms, 15 dorm options and seven semi-private options. Sixteen ads quote two room types. Two apartments list no station walk. Station descriptions changed between this and the earlier 00:32 UTC check.

The model uses one [standard entry charge](https://x-house.co.jp/flow/) and one [tax-inclusive exit charge](https://x-house.co.jp/faq/cansellation/70/) for an ordinary stay. They total ¥105,000 for an apartment and ¥46,500 for a share house option. Take the monthly amount left after any reserve, multiply by the number of full months and subtract both charges. Divide by the months and round down to whole yen. For five months at ¥80,000 without a reserve this gives ¥59,000 or ¥70,700. Only six furnished apartments and 66 private rooms start within these limits. Six apartments and 61 private rooms fit at the upper end too.

- [Grouped prices](docs/tokyo-stay/price-groups.csv) has 238 rows. The weight `quotes` counts options with the same type, shortest stated walk band, monthly endpoints and fee schedule. Monthly endpoints include quoted common and support charges. Only the inclusive exit amount enters the calculation.
- [Budget tests](docs/tokyo-stay/term-budgets.csv) has 4,608 rows for four types, four walk limits, twelve durations and 24 monthly limits. `any` removes that filter. Each pair of counts tests the low and high endpoints separately at three stages, from recurring charges alone through both fees.
- [Stay medians](docs/tokyo-stay/term-medians.csv) has 192 rows. Each median is over all applicable options before applying a budget limit. The first two medians are monthly and the last two include both one-off charges.
- Run `python3 -B verify_stay.py` to reconstruct the tables from the grouped data offline. The local calculator also accepts a reserve for costs outside the quoted amounts. Its share link keeps the settings in a URL fragment.

The study excludes promotions, partial months, renewals, transfers, individually priced services, guarantor costs, transport and separately charged utilities or internet. Confirm the dates, payment schedule, notice, conditions, availability and exact fees with the operator. These are asking prices from a single provider.

## Which Lisbon room ads work for two study locations?

[Português](https://jason-shen2.github.io/catcasa-rental-data/lisboa/) · [English](https://jason-shen2.github.io/catcasa-rental-data/lisboa/en.html) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/lisboa/it.html) · [中文](https://jason-shen2.github.io/catcasa-rental-data/lisboa/zh.html) · [Interactive map](https://umap.openstreetmap.fr/pt/map/lisboa-de-metro-10-locais-de-estudo-e-50-estacoes-_1499248)

The 18 December 2026 snapshot at 02:39:23–02:39:36 UTC matched two passes over 49 public long-term Spacest ads in Lisbon. CatCasa used the 20 room ads and set aside 28 apartments and one studio. Fourteen asked €650 or less. A 650 m radius at each end and at most eight stops on one Metro line yielded ten ads for NOVA's Campolide rectorate and five for Católica's Palma de Cima site. The five shared ads used two map points. Several properties can share a point. Neither asking rent nor the description confirms a vacancy or inclusive bills.

- [Study sites](docs/lisboa/campus.csv) gives ten reference points, the city's actor identifier and an institutional link. [Stations](docs/lisboa/stations.csv) joins 74 platform records at 50 parent positions. The two or more lines serving any of the six interchanges share one point. [Sequences](docs/lisboa/sequences.csv) gives 56 line and station positions from 1,443 scheduled trips for the sample date, checked in both directions. Service can turn back early.
- [Distances](docs/lisboa/distances.csv) gives the 33 station and site combinations within 1,000 metres. Distance uses the great-circle formula with a 6,371 km radius. Comparisons precede rounding to 0.1 m. The four indicator columns use inclusive limits. A location can be a rectorate rather than a classroom. Check the actual entrance, street route and timetable before using a result.
- [Single locations](docs/lisboa/campus-counts.csv) has 800 rows. The rent test uses €550, €600, €650, €750 or `any`. The same straight-line radius of 500, 650, 800 or 1,000 metres applies at both ends. `direct` measures proximity to the site. `ride` requires two different stations on the same line, one near each end. Adjacent stations count as one stop. Zero disables rides, and 17 spans the longest line. The union `unique_ads` subtracts `both` once. Point counts group identical published positions. Three descriptions mentioned a year from 2020 to 2025. The `without_older` columns remove those ads as a sensitivity check.
- [Two locations](docs/lisboa/two-sites.csv) has 3,600 rows for all 45 unordered pairs and 80 filter settings. Each destination can be reached independently from the same advertised point. `shared` requires both destinations to pass. `either` counts the union. No residential points or individual ads are included.
- [Exit choices](docs/lisboa/station-choices.csv) has 1,904 rows. It varies home and campus radii separately for €600, €650, €750 or unrestricted rent, up to eight stops. `exit_station=any` takes the union over all eligible exits. For an individual exit, `only_here` counts the ads lost if that exit is removed. The direct test uses the smaller radius. `combined` counts the union of proximity and Metro matches. With the home radius fixed at 500 m and rent at €650, increasing only the NOVA radius from 500 to 650 m adds São Sebastião. The Metro count rises from four to ten, with all four original ads retained.

The [Lisbon municipal open data portal](https://dados.cm-lisboa.pt/dataset/ensino-superior) provides education points under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Station positions and service sequences use [Metropolitano de Lisboa, E.P.E. GTFS](https://dados.gov.pt/pt/datasets/gtfs-do-metropolitano-de-lisboa/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). CatCasa grouped platforms and drew straight segments between stations. The [uMap file](docs/lisboa/lisboa.umap) includes the two radius examples. Run `python3 -B verify_lisboa.py` to check the aggregates, public point distances, station order, unions and map. The aggregate files alone cannot reconstruct the original room positions. Run `python3 -B render_lisboa.py` to regenerate the four pages.

## Which Tokyo rooms fit ¥65,000 after listed fees?

[日本語](https://jason-shen2.github.io/catcasa-rental-data/tokyo/ja.html) · [English](https://jason-shen2.github.io/catcasa-rental-data/tokyo/) · [中文](https://jason-shen2.github.io/catcasa-rental-data/tokyo/zh.html)

CatCasa checked 1,078 XROSS HOUSE ads in Tokyo twice on 18 December 2026, 00:32 UTC. The public catalogue and 46 pages of long-term search results agreed on the IDs, base prices and search types. Three demo records were excluded. The ad descriptions in Japanese, English and Chinese agreed on all 1,094 monthly options. Each option is one ad and one room type. Sixteen ads quoted two types.

Among 88 private room options, 86 had starting rent at or below ¥65,000. Include the listed common and support charges and 48 passed on the lower end of the quote. Only 41 also passed on the upper end. A range can cover rooms with different prices. The subtotal excludes unlisted utilities, guarantee charges, discounts, transport and one-off expenses. This is a single provider's published sample. It cannot establish current vacancies or typical prices for the whole Tokyo market.

- [Monthly limits](docs/tokyo/monthly-budgets.csv) has 672 rows. There are 23 ceilings from ¥40,000 to ¥150,000 plus `all`. Station walks use 5, 10 or 15 minutes or `any`. The limit includes equality. `ads` counts distinct IDs meeting the type and walk condition before the price filter. `rent_from` and `rent_through` count qualifying lower and upper rent endpoints. `listed_from` and `listed_through` use the corresponding subtotals. If one price is shown, its endpoints are equal. The `all` type counts each ad once if any of its options qualifies at that step.
- [Medians](docs/tokyo/monthly-medians.csv) has 27 rows, including six Tokyo groups and 21 geographic groups. `private_primary` counts 73 ads filed under private rooms in search. `private_other` adds 15 filed under shared accommodation. Together they make up `private`. Of the 984 ads with no separate search type, every detailed price table listed a furnished apartment. These include no layout inference. The older 36-market study used only explicit search types. Its original files remain unchanged.
- [Area comparisons](docs/tokyo/area-budgets.csv) has 504 rows. Areas follow the provider's municipality categories. Only groups with ten or more apartment ads appear, covering 915 of 984. `listed_from_walk10` also requires a station walk of at most ten minutes. CatCasa took the shortest of up to three walking times in each description. One apartment had no time and enters only the unrestricted walking sample. Times are reported by the provider and exclude riding and walking at the destination.
- [Shared ads](docs/tokyo/option-overlap.csv) has 72 rows. Among the 16 ads quoting two options, nine paired a private room with a dorm bed, six paired it with a semi-private room, and one paired the two shared options. For each price ceiling both types must meet the starting subtotal test to enter `both`. Subtract the overlap once to obtain `either`.

For provider context, see [shared accommodation charges](https://x-house.co.jp/column/sharehouse/xross-1717/) and [apartment utility arrangements](https://lp.x-house.co.jp/furnished/). Download the four CSVs and run `python3 -B verify_tokyo.py` in the repository. The checks cover bounds, budget and walking thresholds, the two private room subsets, median brackets, area totals and duplicate counting. Run `python3 -B render_tokyo.py` to rebuild the three editions. No addresses, IDs, coordinates or individual ad records appear in these tables.

## Which rooms are within a 20-minute walk of Polimi?

[English](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/it.html) · [中文](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/zh.html)

At a €700 monthly ceiling, 38 Milan room ads qualified by price. One was within a modelled 20-minute walk each way of Via Durando 10. Four met that limit at Via La Masa 34. Only one met it at both. On a timetable split across Bovisa, the choice of building changes the shortlist.

CatCasa read its public Spacest catalogue in both orders on 17 December 2026 at 23:50 UTC. The two checks agreed on 56 long-term room ad IDs with Milan in the city field and a positive monthly rent in euros. Several ads may refer to one room. The calculation used advertised points, which can be approximate. No residential points, routes or IDs are included.

- [120 room comparisons](docs/polimi-walk/gate-counts.csv) cover four street addresses, five euro ceilings plus unrestricted rent, and five limits from 10 to 30 minutes per leg. The longer leg must fit before rounding. `city_near_limit` counts ads within two minutes on either side of that cutoff. The campus subset uses the original 2 km search radius about a single campus reference point. Blank cells suppress campus samples below five. Zero is an observed count.
- [90 pairs of addresses](docs/polimi-walk/gate-pairs.csv) count ads meeting the limit at both Bovisa addresses in a pair and at either address including both. The groups overlap.
- [Four street addresses](docs/polimi-walk/addresses.csv) match [Polimi's building and reception directory](https://www.polimi.it/campus-e-servizi/spazi-e-aule-studio/spazi/portinerie) and [Design directions](https://www.dipartimentodesign.polimi.it/it/contatti) to the [Comune di Milano DS634 address register](https://dati.comune.milano.it/dataset/ds634-numeri-civici-coordinate) of 1 December 2026. Coordinates are a four-row extract rounded to six decimals under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [Walking times versus straight-line distance](docs/polimi-walk/README.md) includes [312 comparisons](docs/polimi-walk/station-thresholds.csv) at 26 walking limits. The four Piola M2 access points lie within 400 m of Piazza Leonardo da Vinci 32. The shortest estimated walk takes 5 minutes and 13 seconds. [See both M2 stations on uMap](https://umap.openstreetmap.fr/it/map/milano-dalla-m2-a-piedi-al-politecnico-piola-o-lam_1499550). Run `python3 -B station_thresholds.py` to check the table.
- [56 station–address pairs](docs/polimi-walk/station-metrics.csv) and [112 routes](docs/polimi-walk/station-walks.geojson) cover the public walk between 26 mapped station entrances and the relevant addresses in both directions. These counts describe a separate journey from the room comparisons. Distances are in metres and times in seconds. They exclude station corridors, waiting, riding and the walk inside campus.

Valhalla 3.9.3 used a walking speed setting of 4.8 km/h. All rental points matched the routing network within 35 m. The background maps, station points and walking paths use © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The derived station and route data are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Check opening hours, current works and accessible routes before relying on any estimate. CatCasa has not timed the walks on site.

Run `python3 -B verify_walk.py` to check the route endpoints and lengths, totals, thresholds and pair intersections. The checker uses published files only. Run `python3 -B render_walk.py` to rebuild the three pages. This supplement was published on 18 December and sits outside the original nine tables.

## How many metro searches are enough?

[English](https://jason-shen2.github.io/catcasa-rental-data/metro/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/metro/it.html) · [中文](https://jason-shen2.github.io/catcasa-rental-data/metro/zh.html)

At €650 a month or less, M1 and M3 covered 22 of 27 room ad IDs. M5 added three IDs to that pair. At €600 or less, the same three lines covered all 19 qualifying IDs. An ad can match several lines. Being near a line says little about the walk to class or whether a room is still available.

Two supplementary tables extend the dated study. They are separate from the nine tables in the original release.

- [31 combinations at 11 rent settings](docs/metro/line-groups.csv). For each ceiling and group, `city_room_ads` is the Milan room pool, `matches` sums individual line counts and `distinct_ids` counts their union. The remaining columns count repeats beyond the first hit and the city ads outside the group. The ceiling includes equality and `all` removes the limit. The 341 rows overlap.
- [18 search filters](docs/metro/milan-filters.csv). The counts distinguish the search across all rental terms, long stays in euros, long stays missing an explicit city, and the research sample with Milan in the city field. `rooms_in_filter` includes all qualifying long-stay rooms. `rooms_explicit_milan` is the subset used for room prices. Ranges need three ads, medians five. Blank prices mean small samples.

On 17 December 2026 UTC, CatCasa checked the filter totals in both orders at 22:35–22:36 and the line combinations at 22:53–22:54. Each public catalogue ID set matched the earlier research. To validate the supplementary counts, run `python3 -B verify_metro.py`. The checker reconstructs exact line memberships from group totals, compares intersections with all 100 budget pairs and checks all 18 filters. It uses aggregates only. The four other CSVs in `docs/metro/` are copies of existing source tables so the interactive pages can also be read offline.

## Milan campus map

**Marangoni Design.** The 17 December 2026 sample used a 2 km circle around the former site at Via Cerva 24. This includes the historical map files and comparisons with other campuses and metro lines. On 29 December CatCasa moved the live search centre to [Via Pietro Verri 4](https://www.istitutomarangoni.com/en/milano-school-of-design-pre-arrival). Use the [current campus search](https://catcasa.io/en/milan/near-marangoni-design) to check new listings. The historical counts still refer to seven room ads. The downloadable files contain search centres only.

[Compare any two campuses](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-map.html). The map uses local SVG and requires no account, trackers, external tiles or API keys. All 13 campus areas together returned 82 matches for 40 distinct ad IDs. Another 16 room ads appeared outside all 13 areas. The tables distinguish hits, ads in either search and ads in both searches.

[Campus marker file](docs/data/milan-campus-rooms.geojson) · [Map app file](docs/data/milan-campus-rooms.kml). Search centres only. Coordinates © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Metro lines](docs/data/milan-transit.json) regrouped, rounded and cropped for the map, © [Comune di Milano / AMAT](https://dati.comune.milano.it/dataset/ds539_atm-percorsi-linee-metropolitane), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These licences apply to the specified geographic data.

## Could a room be close to both campuses?

[Read the notebook](milan-campus-overlap.ipynb) · [Run in Colab](https://colab.research.google.com/github/Jason-Shen2/catcasa-rental-data/blob/main/milan-campus-overlap.ipynb) · [Street map with 13 switchable circles in Italian](https://umap.openstreetmap.fr/it/map/milano-cercare-una-stanza-tra-13-sedi-universitari_1499218)

Of 78 pairs, 44 pairs of search circles intersected. In 19 of those cases no ad in the Milan sample matched both searches. Try the same exercise at €650 or €750. The notebook includes all inputs, the 528 published comparisons and precomputed output. It runs with standard Python and requires no data download. The geographic data and derived distances are under the OpenStreetMap terms above.

## Student worksheet

Use the [room budget calculator](https://jason-shen2.github.io/catcasa-rental-data/workbook.html#rent-limit) before a viewing. It checks the maximum monthly rent against a budget for the whole stay and the cash available on arrival. The example assumes a fully refundable deposit. Counts use 173 Spacest room ads in seven cities. For a price between published thresholds, the calculator gives bounds and does not assume even spacing. Inputs stay in the browser. [中文](https://jason-shen2.github.io/catcasa-rental-data/workbook.html#rent-limit-zh) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/workbook.html#rent-limit-it) · [Français](https://jason-shen2.github.io/catcasa-rental-data/workbook.html#rent-limit-fr) · [Português](https://jason-shen2.github.io/catcasa-rental-data/workbook.html#rent-limit-pt) · [Español](https://jason-shen2.github.io/catcasa-rental-data/workbook.html#rent-limit-es)

[Compare two offers over five months](https://jason-shen2.github.io/catcasa-rental-data/workbook.html) or [download the fillable PDF](https://jason-shen2.github.io/catcasa-rental-data/catcasa-student-rental-workbook.pdf). The six pages include a worked example, a blank worksheet, two data examples and a viewing checklist. The PDF is a separate publication. The renderer builds its web page.

## Example questions

- **What changes when a student in Tokyo raises the monthly ceiling from ¥45,000 to ¥50,000?** In the sample of 73 private room ads the count rises from 31 to 55. The [Tokyo study](https://jason-shen2.github.io/catcasa-rental-data/tokyo-room-budget.html) discusses missing room types.
- **What if the same room appears in two Milan metro searches?** Up to €650 per month, M1 and M5 returned 15 and 10 room ads respectively, with seven shared IDs. That makes 18 distinct ads. [Compare all five lines](https://jason-shen2.github.io/catcasa-rental-data/milan-metro-overlap.html#compare-lines).
- **Can a student rule out Porto studios at €900?** Five out of ten ads fit, even with a median of €910. [Read the calculation](https://jason-shen2.github.io/catcasa-rental-data/porto-studio.html).

## Data

| File | Unit of observation |
| --- | --- |
| [asking-rents.csv](docs/data/asking-rents.csv) | 57 city and type groups, plus 52 overlapping views of Milan |
| [budget-counts.csv](docs/data/budget-counts.csv) | One group and an inclusive monthly cap, 769 rows |
| [milan-line-pairs.csv](docs/data/milan-line-pairs.csv) | One pair of line filters at one of ten rent ceilings |
| [line-sets.csv](docs/data/line-sets.csv) | Exact set of Milan metro lines matched by a room ad |
| [common-ads.csv](docs/data/common-ads.csv) | Overlap of two lines regardless of price |
| [campus-and-line.csv](docs/data/campus-and-line.csv) | Room ads per campus and their intersection with each line |
| [campus-distances.csv](docs/data/campus-distances.csv) | Campus pairs, centre distances in metres, whether two 2 km circles meet, and shared ad counts. Blank cells are suppressed for small samples |
| [campus-pairs.csv](docs/data/campus-pairs.csv) | Each pair of campuses with no limit and eligible pairs at ten budget ceilings |
| [campus-coverage.csv](docs/data/campus-coverage.csv) | City room count, total matches, unique ads in the campus areas and outside |

The city table covers 870 ads across 36 markets. A range needs at least three ads. Medians and budget counts need five. The overlapping Milan views must never be added to the city totals. Prices in the Tokyo rows are in JPY, all others in EUR. The tables contain no individual listings.

## Data dictionary and citation

[Tabular Data Package](docs/datapackage.json) lists each column, primary key, missing-value marker, row count, byte size and SHA-256 hash. Paths are relative to this file. Use the UTF-8 CSVs and keep empty cells separate from zero counts. The nine tables contain 1,626 **rows**, including many overlapping views of the same sample.

[CITATION.cff](CITATION.cff) provides the dataset title, group author, publication date and version. Cite the area, room type, sample size and monthly ceiling as well as the date when reporting a subset.

## Reproduce a lookup and check the tables

Run from this directory with Python 3.9 or later. No package installation, credentials or network access are needed.

```sh
python3 -B verify.py
python3 -B verify.py city Milan room
python3 -B verify.py campus 'Polimi - Bovisa' room
python3 -B verify.py metro M5 room
python3 -B render.py
```

## Downloading a chart

The [chart folder](docs/charts) contains 58 PNG files in eight languages. The footer of each illustrated page links to its own chart. For example, the [Milan metro chart](docs/charts/metro-index.png) counts only the room IDs that a second line would add after M1 at €650 a month. Changing a filter on the page does not change the published chart.

Each chart uses a fixed example or a dated sample. For ratios, a full bar represents the denominator printed on that row. For percentages it represents 100%. Other bars start at zero and use the largest value in the chart as their common scale. Values on the charts do not establish availability, signed rent or typical market prices.

To check the numbers against the aggregate tables and the worked examples, run `python3 -B previews/verify_values.py`. For the chart renderer, serve just the source directory from the project root with `python3 -m http.server 8080 --bind 127.0.0.1 --directory previews`. Open the local page, select a chart and use **Save PNG**. The file name matches the chart in `docs/charts`. Keep the accompanying text and the saved PNG together when revising a graphic. The browser uses local fonts. A new rendering can differ in line breaks and pixels. The standard site build uses the checked PNGs and requires no rendering service.

## Workbook verification

To check the workbook after rendering, run `node verify_rent_limit.cjs` with Node.js 18 or later. It tests all 70 price observations, each price in cents through the maximum in each city, CSV rows and 50,000 budget examples. The working assumption is a fully refundable deposit with fractional cents rounded up. Whole rental months paid in advance count once in the full cost.

The checker tests sample thresholds, coverage, ranges, median bounds, monotonic budget counts and intersections. It recomputes the unfiltered line matrix from the exact line sets and checks both sides and unions of all 100 budgeted pairs. The checker confirms campus totals, minimum sample sizes, radii, 528 pair and budget rows, 11 city-wide counts and the two map formats. It checks bounds on the intersections. It cannot regenerate a historic listing feed. The renderer uses [notes.json](notes.json) and the CSV files to generate the static documentation in [docs](docs).

## Interpretation

This is a first-party CatCasa study. Spacest supplied the European listings and XROSS HOUSE the Tokyo listings. The sample cannot establish citywide rents, signed prices or current availability. Different IDs can refer to the same home. Bills, deposits, occupancy rules and minimum terms need separate verification.

For citations, credit CatCasa, *Monthly asking rents in 36 markets and Milan campus and metro searches*, 17 December 2026 UTC. State the sample size, city or filter, type, rent ceiling if applicable, and currency. External references are provided for context. Their inclusion implies no endorsement.
