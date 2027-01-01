# Find rental research for a city

[Browse the collection](https://jason-shen2.github.io/catcasa-rental-data/#studies) · [Milan in Chinese](https://jason-shen2.github.io/catcasa-rental-data/#studies/milan/zh) · [Madrid in Spanish](https://jason-shen2.github.io/catcasa-rental-data/#studies/madrid/es) · [Tokyo in Japanese](https://jason-shen2.github.io/catcasa-rental-data/#studies/tokyo/ja) · [Brussels in French](https://jason-shen2.github.io/catcasa-rental-data/#studies/bruxelles/fr)

Select a place and open an example. For instance, choose Madrid, then open the deposit tool to see the initial payment in a sample of matching ads. Switch the type of home in the tool if you are comparing a different offer. The date, unit, sample, limits and source accompany each study. Check the lease and ask the provider for current prices and availability.

The collection spans 208 search areas in eight countries. The rent table has 194 areas, the deposit study has 78, and the exam tool has 24 academic calendars. Some locations have only a few resources. Each home type and area keeps its own sample key.

* [Spring move-in dates](../calendar_dates/README.md) opens a five-month stay beginning on 1 March 2027 for the chosen area. There are 70 area filters and 12 languages. Some areas have different search keys for local spellings.
* The [room access planner](../semester_gaps/README.md) opens a case for Leuven, Dresden, Brussels, Munich, Lille, Vienna, Lisbon, Madrid or Padua. A missed key appointment can leave you paying for both your room and another bed.
* The [student worksheet](../semester_lab/README.md) opens a specific exercise in nine search areas. Madrid and Barcelona share a comparison. The Brussels entry uses the local directory key `bruxelles`.
* [Rooms near campus](../campus_rooms/README.md) opens at one of 19 reference points for 23 named search areas. Choose a different campus or cap in the tool. The two distance bands can cross city boundaries.
* [Monthly rent in Japan](../japan_rent/README.md) opens with the selected area. The amounts are examples for you to edit. The directory has 12 interface languages and the Japan card links directly to its 18 translations.
* [Writing to a landlord](../room_message/README.md) carries the chosen search area into the message template. It selects a suggested language and links to the relevant guide. You can change the language. Examples are fixed, fictional conversations, independent of the selected area.
* [Cash before the first paycheck](../first_pay/README.md) has 12 localized examples and no preset tied to the area selector. Use all areas and search for “payroll” to find it.
* A [minimum stay comparison](../minimum_stay/README.md) covers 90 European search areas. A city link opens with five months and no rent ceiling. It compares the same housing category in another area. A shared calculator link retains both areas and your selected limits.
* A semester comparison opens with five rent payments per side, 18 weeks and a reference currency for that edition. The second example is Milan or Madrid. Edit either side to match your plans.
* Grant examples use one published sending institution. If its destination is domestic, a Utrecht example is used instead. Always check your own institution, grant, paid days and eligibility.
* The 2025 accommodation comparison matches an Italian municipality by its official code. Three non-municipal search areas have no automatic match.
* The video links point to CatCasa. Each guide names the destination language. A country, city or article has only the translations listed for that resource.
* Only the selected area and language appear in the share link. The free-text search runs on this page. No search text is sent to a server. All resource links remain available with scripting off.

Run `python3 -B render.py` at the repository root. The final build steps regenerate language feeds before the directory joins their localized summaries with the research tables and saved video descriptions. No network requests are needed for this directory step. With Node and jsdom available, run `node research_index/test.cjs` to check filters, previous language links and destination scripts. The test loads local documents and uses no website session.
