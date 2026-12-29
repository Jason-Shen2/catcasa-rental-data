# Campus search overlap in Milan and Paris

[Try the comparison](https://jason-shen2.github.io/catcasa-rental-data/campus-lines/) · [Two-line data](pairs.csv) · [Dates and column definitions](../docs/campus-lines/metadata.json)

## How to use a row

For a private room near Università Bocconi with a monthly limit of €850, 226 ads met the campus, rent and home filters. M2 returned 158 of them and M4 returned 140. The two searches had 90 ads in common. Someone who starts with M2 has 50 additional ads to check if they include M4. Starting with M4 instead gives 68 additional ads. Either route through the search leaves 208 distinct ad IDs.

Try another example around École Duperré in Paris. Set the home type to studio and the limit to €1,750. With M2 selected, adding M14 takes the count from 39 to 51, even though M14 matches 37 ads. There are 25 in both lists.

## Snapshot and limits

CatCasa checked its public long-term catalogue on 29 December 2026 UTC. The first pass measured the public maps at 08:37–08:39. A separate pass used the public list pages in reverse filter order from 08:38 to 08:45. Each pass independently reconstructed the intersections. Only summary data are published.

The 13 Milan searches contained 3,492 distinct long-term ad IDs across the campus areas. The six Paris searches contained 654. The source numbers are CatCasa asking rents on that date. There is no adjustment for supplier coverage or differing rent terms. Check the advertiser’s dates, deposit, service charges and fees separately. The live search can change. An ad ID is a listing record. Two ads could describe the same property.

1. For each campus search, start at its reference point and include ads in the CatCasa 2 km straight-line search. Use the addresses in [campuses.json](campuses.json) to check your actual building against the school website. Marangoni Design uses Via Pietro Verri 4. The older [17 December map](https://jason-shen2.github.io/catcasa-rental-data/milan-campus-map.html) used the former site at Via Cerva 24 and a different sample.
2. Keep long-term ads with an advertised monthly price in euros. Exclude starting prices. Keep private rooms, studios and flats with one or more separate bedrooms in distinct groups. The rent ceiling is inclusive. A blank ceiling in the CSV means no maximum.
3. Match each ad to the filters for the lines associated with its stations. These include Paris RER services. A match says nothing about the number of changes, service interruptions, accessibility or walking time. Check the actual route with [ATM Milano](https://www.atm.it/it/AltriServizi/Trasporto/Pagine/Mappe.aspx) or [Île-de-France Mobilités](https://www.iledefrance-mobilites.fr/le-reseau/plans).
4. Count a given ad ID once within each search. For line A and line B, the combined search accepts either line. Calculate `either = a_ads + b_ads − both`. The incremental count when adding B to A is `b_only = b_ads − both`. The residual group `neither` still matches the campus, rent and home conditions.
5. Keep campus groups from ten observations. Single lines have at least ten ads, and the rest of the campus group is empty or has at least ten ads. For a pair, each disjoint part must be zero or at least ten. A missing setting may have some matches. Try a live search if the tool omits your combination.

The three CSV files are linked by the first five fields, including date and city. [samples.csv](samples.csv) has 281 home and budget groups. [routes.csv](routes.csv) has 1,237 single-line counts. [pairs.csv](pairs.csv) reports 2,332 unordered comparisons across 241 groups, 804 in Milan and 1,528 in Paris. The other 40 groups can be read in the underlying tables but have no qualifying pair. Filters, campuses and budget levels overlap. Do not add their counts together as if they described separate ads.

## Check the data

From the project root, run `python3 -B render.py` and `python3 -B -m campus_lines.check`. The checker uses the Python standard library. It verifies aggregate hashes, sample sizes, all four parts of each comparison, monotonicity between limits, the nine language versions, static map links, website metadata and the research index. The snapshot cannot establish current availability.

The nine preview charts are committed as static assets. To verify the PNG renderer on a Mac with Swift and the same fonts, use a temporary binary and compare the result with the files in this folder.

```sh
dir=$(mktemp -d)
swiftc campus_lines/charts.swift -o "$dir/draw"
python3 -B -m campus_lines.charts | "$dir/draw" campus_lines/charts --check
```

The calculator keeps its state in the URL fragment. It uses no user account and sends no form values to an analytics service. The comparison, examples, downloadable tables and first search links work with JavaScript disabled. Interactive changes need JavaScript.

For citation, give CatCasa as publisher, include the observation date and the exact city, campus, home type, rent ceiling and line selection. Cite the original English research page or the version used. The educational institutions and transport services are sources for planning a journey. They did not produce the rental estimates.
