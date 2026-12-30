# Student housing through the end of exams

[Compare dates and prices](https://jason-shen2.github.io/catcasa-rental-data/exam-rent/) · [All 16 calendars](https://jason-shen2.github.io/catcasa-rental-data/exam-rent/#calendars) · [CSV](../docs/exam-rent/calendar.csv)

## What the example measures

Consider a Verona languages student who agreed to return the keys on 21 May 2027. If their last in-person exam is on 18 June, a next-morning departure means returning the keys on 19 June, 29 nights later. The published summer session runs until 24 July. Using its final date instead would give 65 nights. Ask which exam sitting applies before agreeing to either term.

The CSV contains 16 examples across eight countries. Each row identifies a programme or calendar, the local teaching end date, the main assessment window, two hypothetical checkout dates and the university source. CatCasa transcribed the dates and checked them on 29 December 2026. Read the supplied caveats beside the rows. Check the latest timetable and housing contract for an individual stay.

- The calendar example takes the morning after the last scheduled teaching day as the first checkout date and the morning after the main assessment window as the second. One extra night is counted per intervening local calendar day. The visual division is the day the exam window opens. It counts the nights of exam dates even when no exams are held that weekend.
- The personal calculator accepts the actual agreed checkout date and the last in-person exam. Extra nights equal `max(0, exam date + 1 day − agreed checkout date)`. Dates are treated as calendar days. Daylight saving does not change the count.
- The alternative costs `extra nights × nightly price + one-off costs`. Compare this with an all-in extension quote in the same currency. For example, nine nights at €45 with €30 of moving costs come to €435. With a €400 extension, staying saves €35. These prices are illustrative. Refundable deposits are separate. A monthly lease is never assumed to allow daily proration.
- Each cover graph is a calendar example. It gives no estimate of local rents or availability. Course timetables, later exams, resits, clinical rotations and key-return rules can change the answer.

## Cases worth checking closely

The Porto FPCEUP PDF has a malformed year on the semester-end line. We use the separate explicit end of teaching and normal assessments. The Vienna guide is used only for summer 2027, with a separate reminder about the written exam. The Barcelona row uses the Translation undergraduate calendar for the third term. In Lyon and Bologna the regular teaching dates have additional intensive or catch-up weeks. The first Hohenheim window has an earlier, decentralised alternative for Faculty W. At Fukuoka certain medical students are excluded and reserve days are included. The calendar in Tokyo concerns regular Temple undergraduate classes. Select the right campus for the final schedule.

## Save the two dates

Use **Save checkout dates (.ics)** after setting the day you plan to return the keys and the day of your last in-person exam. The download always includes the current plan. If that plan leaves a gap, it adds the morning after the exam as a second option. For a lease ending on 25 June and a final exam on 27 June, the dates to check are 25 and 28 June. If the lease already covers 27 June overnight, there is only one entry.

The browser creates the file when you press the button. The city and dates can appear in your calendar after import. There are no prices, contact details, alarms or invitations in the file. The link in each entry opens the public university example. Personal date changes stay out of that link. Check your calendar sharing settings and look for existing entries before importing a revision. Importing the file cannot change a booking or confirm a key handover.

The file uses [iCalendar](https://www.rfc-editor.org/rfc/rfc5545) with date-only entries so that travelling across time zones won't shift the day. Each entry is marked tentative and leaves the time free. No calendar connection or account is required to create the file.

## Source files

- [Calendars](calendars.json) and [local requests](messages.json) are shared among the twelve translations in [locales](locales/). The CSV is generated from the same source. The university links identify the original publishers. These calendars are a purposive sample selected for clear dates and a matching city search.
- [build.py](build.py) writes the full comparison, citations and downloadable data before JavaScript runs. [exam.js](exam.js) changes a local quote, the two dates, a message and a calendar link. Only the public school key goes in a link. Messages require manual copying. There is no form submission, storage API or external script. The host may record ordinary page requests.
- [attach.py](attach.py) adds the home section, language-specific Atom items and the twelve canonical pages to the native sitemap. Library pages link back in the matching language. City links use an available search language.
- [cards.py](cards.py) and [chart.swift](chart.swift) use the shared chart primitives in [term_budget](../term_budget/chart.swift). One bar segment represents one night.

## Offline reproduction

From the repository root, run these commands with Python 3. On macOS, the first command can regenerate the checked-in plots with Swift and CoreText. It is not necessary for an ordinary HTML build.

```sh
python3 -B -m exam_dates.cards
python3 -B -c 'from exam_dates.build import publish; from exam_dates.attach import attach; from library.build import publish as build_library; publish(); build_library(); attach()'
python3 -B -m exam_dates.verify
python3 -B -m library.verify
```

For an external citation, use the official university link in each row for its dates. Cite CatCasa, *Exam rent dates, 2026/27*, checked 29 December 2026, for the count, including the assumed dates and the relevant programme.
