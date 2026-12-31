# Which rents fit a monthly budget in Japan?

[Try the worksheet](https://jason-shen2.github.io/catcasa-rental-data/japan-rent/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/japan-rent/ja/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/japan-rent/zh/) · [CSV](https://jason-shen2.github.io/catcasa-rental-data/japan-rent/starting-rents.csv) · [JSON](sample.json)

Suppose an Osaka apartment has a starting rent of ¥67,000 and your monthly budget is ¥70,000. That leaves ¥3,000 for everything outside the rent. Ask which bills you pay directly before comparing it to a room with some bills included. In the Osaka sample, 124 of 148 furnished apartment ads started at ¥70,000 or less. Reserving ¥10,000 for other expenses would leave ¥60,000 for rent and 58 matching ads. The allowance and apartment are examples. A particular home's costs can differ.

## What counts as a listing?

On 31 December 2026, CatCasa grouped 1,642 long-term rental ads in 32 Japanese search areas from one operator, XROSS HOUSE. We used the public catalogue between 18:37:34 and 18:37:45 in Japan. In the collection files, the same interval is recorded in UTC. All rents are positive monthly starting prices in yen, before additional charges. No filter for move-in date or vacancy was applied. An ad can represent multiple rooms or refer to a building with other ads. Each listing ID contributes once.

The supplier category must agree across its Japanese, English and Chinese labels. The bedroom categories also require the corresponding room type. A furnished apartment label alone can't tell us whether a home has a 1R or 1K layout. Ask for a floor plan. See [the operator's room categories](https://x-house.co.jp/faq/service/44/) and [the difference between a furnished apartment and a shared house](https://x-house.co.jp/faq/service/45/). The [Study in Japan housing guide](https://www.studyinjapan.go.jp/en/life/accomodation/) covers other housing options.

Each published group has at least 20 ads for one category and city filter.

| Category | Catalogue | In this table | City filters in the table |
| --- | ---: | ---: | ---: |
| Furnished apartment | 1,529 | 1,437 | 7 |
| Private bedroom in a shared house | 92 | 73 | 1 |
| Shared bedroom | 21 | 21 | 1 |
| Total | 1,642 | 1,531 | |

Both bedroom groups shown here are in Tokyo. The 111 ads in smaller groups remain outside the table. A missing group says nothing about availability. Filter names refer to CatCasa search areas. These figures describe this operator's listings on the date above. They cannot establish current inventory, market-wide prices or an applicant's likelihood of finding a home.

## Reading the table

The median is the middle starting rent in a sorted group, with the two central prices averaged for an even number of observations. Each threshold column counts ads with a starting rent **at or below** its ceiling, so columns overlap. To count furnished apartments in Fukuoka above ¥70,000 and up to ¥80,000, subtract 34 from 81 to get 47 ads. At a ceiling of ¥75,321, the six published columns support only a range of 34–81. The tool never interpolates between columns. It uses zero as the bottom bound below ¥50,000 and the group size as the top bound above ¥100,000.

The calculator accepts whole yen up to one million and subtracts the chosen monthly allowance. A link to today's results includes the search area, the accommodation category, a long-term filter, a rent ceiling and the interface language. The city guide is also available when there is no qualifying price in the sample. An address ending in `#area=tokyo-private` or `#area=osaka` reopens that group, with the current edition's default example amounts. Your entries stay in the page until you follow a link. The worksheet sends no form and saves no entries.

## Reproducing the publication

From the repository root, run `python3 -B render.py` and `python3 -B -m japan_rent.verify`. The 18 translations share one aggregate dataset and have reciprocal language links. The combined Atom feed includes every version. The 12 existing language feeds also include their versions, and the other six have direct links on the same directory card. The two files for download contain aggregate numbers only.

With Node.js and jsdom available, run `node japan_rent/test.cjs`. With axe-core installed, `node japan_rent/accessibility.cjs` checks the static, active, language menu and invalid input states. These tests use a simulated document and cannot assess a physical display or assistive technology. On macOS, `python3 -B -m japan_rent.cards --check` redraws each chart from its edition's example to compare it with the published PNG.

## 日本語での読み方

表の各列は、その金額以下で募集を始めている掲載件数です。列ごとに同じ物件が含まれるため、合計しないでください。2026年12月31日のクロスハウス掲載分を対象とし、空室や入居時の総額は別途確認が必要です。たとえば福岡の家具家電付きアパート105件のうち、募集家賃8万円以下は81件です。毎月の予算8万円から家賃以外に1万円を確保すると、家賃7万円以下は34件になります。1万円は試算用の仮定です。
