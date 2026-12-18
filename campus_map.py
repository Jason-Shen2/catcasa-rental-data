"""Draw a static, local campus diagram and a progressively enhanced comparison table."""
from html import escape as esc
from json import loads
from pathlib import Path
import math

DATA = Path(__file__).parent / "docs" / "data"
# Positions for label leaders on the projected map, in viewBox units.
LABELS = {
    "brera-academy": ("Brera", 266, 360, "end"),
    "bocconi": ("Bocconi", 337, 559, "start"),
    "cattolica": ("Cattolica", 216, 452, "end"),
    "civica-jazz": ("Civica Jazz", 567, 499, "middle"),
    "civica-simonetta": ("Villa Simonetta", 177, 268, "end"),
    "conservatorio-verdi": ("Conservatorio", 432, 410, "start"),
    "ied-sciesa": ("IED Sciesa", 429, 462, "start"),
    "marangoni-design": ("Marangoni", 342, 376, "middle"),
    "bicocca": ("Bicocca", 449, 85, "start"),
    "naba": ("NABA", 203, 585, "end"),
    "polimi-bovisa": ("Bovisa", 215, 173, "start"),
    "polimi-leonardo": ("Leonardo", 509, 344, "start"),
    "statale": ("Statale", 313, 502, "middle"),
}
COLOURS = {"M1": "#bd3835", "M2": "#317b55", "M3": "#af7803", "M4": "#2866ab", "M5": "#8863a1"}


def xy(coord):
    # Local equirectangular projection centred on Milan. Coordinates are longitude, latitude.
    return round((coord[0]-9.125)*6700*math.cos(math.radians(45.48)), 2), round((45.53-coord[1])*6700, 2)


def diagram(rows):
    transit = loads((DATA / "milan-transit.json").read_text(encoding="utf-8"))
    paths = []
    for line, pieces in transit["lines"].items():
        coordinates = " ".join("M" + "L".join("%g %g" % xy(p) for p in part) for part in pieces)
        paths.append(f'<path d="{coordinates}" stroke="{COLOURS[line]}"/>')
    circles = []
    pins = []
    for row in rows:
        key = row["id"]
        name, lx, ly, anchor = LABELS[key]
        x, y = xy(row["position"])
        state = " primary-pin" if key == "bocconi" else " second-pin" if key == "naba" else ""
        side = 1 if anchor == "start" else -1 if anchor == "end" else 0
        circles.append(f'<circle data-ring="{key}" class="ring{state}" cx="{x}" cy="{y}" r="120.5"/>')
        pins.append(f"""<a data-pin="{key}" href="#campus-{key}" class="place{state}" aria-label="Select {esc(row['name'])}">
<path d="M{x} {y}L{lx-side*6} {ly-5}"/><circle cx="{x}" cy="{y}" r="6.2"/>
<text x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(name)}</text></a>""")
    legend = "".join(f'<span style="--line:{c}">{m}</span>' for m, c in COLOURS.items())
    return f"""<figure class="atlas"><svg viewBox="0 -54 675 751" role="group" aria-label="Milan campuses and metro lines. Select a campus by name.">
<defs><pattern id="grid" patternUnits="userSpaceOnUse" width="60.25" height="60.25">
<path d="M60.25 0H0V60.25" stroke="#d8e2db" stroke-width="1.1" fill="none"/></pattern></defs>
<rect x="0" y="-54" width="675" height="751" fill="url(#grid)"/>
<g aria-hidden="true" fill="none" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" opacity=".74">{''.join(paths)}</g>
<g aria-hidden="true">{''.join(circles)}</g>
<g>{''.join(pins)}</g>
<g fill="#243932" font-family="system-ui,sans-serif" font-weight="650" font-size="16" aria-hidden="true">
<text x="623" y="-12">N</text><path d="M629 -5l-8 20 8-4 8 4Z"/>
<path d="M30 670v6h60.25v-6" fill="none" stroke="#263e39" stroke-width="2"/>
<text x="34" y="661">1 km</text></g></svg>
<figcaption><div class="metro-key" aria-label="Metro line colours">{legend}</div>
<p>Circles show a 2 km search radius around campus reference points. No homes are plotted.</p>
<p>Points © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> · Lines © <a href="{transit['url']}">Comune di Milano / AMAT</a></p>
</figcaption></figure>"""


def eur(value):
    return f"€{int(value):,}" if value is not None else "—"


def publish(page, read, caps, as_json, base, org):
    points = loads((DATA / "milan-campus-rooms.geojson").read_text(encoding="utf-8"))["features"]
    circles = read("campus-pairs")
    ordered = sorted(caps["city", "Milan", "room"])
    assert len(ordered) == 10 and len(circles) == 528
    rows, options, cells = [], [], []
    for f in points:
        p = f["properties"]
        k, name, n = p["campus"], p["name"], p["room_ads"]
        limits = caps.get(("campus", p["area"], "room"), {})
        row = {"id": k, "name": name, "position": f["geometry"]["coordinates"], "size": n, "caps": limits,
               "median": eur(p["median_eur"]), "range": " to ".join(eur(p[c]) for c in ("minimum_eur", "maximum_eur")) if n >= 3 else "—",
               "url": "https://catcasa.io/en/milan/near-" + k, "lines": [p[line+"_shared_ads"] for line in COLOURS]}
        rows.append(row)
        options.append(f'<option value="{k}">{esc(name)}</option>')
        cells.append(f"""<tr id="campus-{k}" data-place="{k}">
<th scope="row"><a href="{esc(row['url'])}">{esc(name)}</a><span class="compact-range">{row['range']}</span></th><td>{n}</td>
<td>{row['range']}</td><td>{row['median']}</td><td data-count>{limits.get(750, "—")}</td></tr>""")
    both = {}
    for pair in circles:
        key = pair["campus_a"] + "|" + pair["campus_b"]
        both.setdefault(key, {})[pair["ceiling_eur"]] = int(pair["both"])
    selectors = "".join(options)
    cap_options = "".join(f'<option value="{v}"' + (' selected' if v == 750 else '') + f'>{eur(v)}</option>' for v in ordered)
    title = "Milan student rooms by campus"
    description = ("Compare advertised monthly rents within 2 km of 13 Milan campuses. "
                   "See how many room ads are in both searches at each budget, or how many a second area adds.")
    body = f"""<section class="campus"><header>
<p class="kicker"><strong>Milan, Italy</strong><span>CatCasa</span><time datetime="2026-12-17">17 Dec 2026 · UTC</time></p>
<h1>{title}</h1>
<p class="lede">At €750 a month, four room ads matched Bocconi and three matched NABA. All three were already in the Bocconi results. Try a different campus pair or budget below.</p>
</header>
<div class="atlas-pickers" hidden id="controls">
<label>First campus<select id="first">{selectors.replace('value="bocconi"', 'value="bocconi" selected')}</select></label>
<label>Second campus<select id="second">{selectors.replace('value="naba"', 'value="naba" selected')}</select></label>
<label>Monthly rent cap<select id="monthly">{cap_options}<option value="all">All rents</option></select></label>
</div>
<noscript><p>Scroll to the complete €750 table or download the CSVs to check another budget.</p></noscript>
<div class="campus-board">
{diagram(rows)}
<div class="results-card">
<p class="label">Distinct room ads</p>
<div id="pair-summary" role="status" aria-live="polite" aria-atomic="true">
<h2 id="pair-title">Bocconi and NABA Milano</h2>
<p class="atlas-metric"><strong id="union">4</strong> <span id="cap-text">at €750 or less</span></p>
<div class="segments" aria-hidden="true"><i></i><i></i><i></i></div>
<dl id="pair-values">
<div><dt id="only-a">Bocconi only</dt><dd id="left">1</dd></div>
<div><dt>Both searches</dt><dd id="shared">3</dd></div>
<div><dt id="only-b">NABA Milano only</dt><dd id="right">0</dd></div>
</dl>
<p id="reading">Bocconi has 4 matching ads. NABA Milano adds 0 more. Of the 4 distinct IDs, 3 appear in both searches.</p>
</div>
<p class="minor" id="reason">Every ad counts once in the combined result. Two IDs may describe one home.</p>
<div class="pick-switch" hidden id="switches"><button type="button" id="swap">Swap campuses</button><a href="#comparison" id="share-view">Link to this view</a></div>
</div></div>
<p class="howto">Choose a name on the diagram to change the first campus. For the second campus, use the menu. The circles measure straight-line distance. Allow for station entrances, crossings and the actual classroom.</p>
<section class="data" id="comparison"><h2>Room ads within 2 km of each campus</h2>
<p class="howto">Select a school in the table to open its current search. The prices below come from the dated sample.<span class="compact-range">The rent range appears under each name.</span></p>
<div class="scroll" role="region" aria-label="Monthly asking rents and sample sizes" tabindex="0"><table>
<caption id="campus-title">13 campus searches · advertised monthly room rents · 17 Dec 2026 UTC</caption>
<thead><tr><th scope="col">Campus</th><th scope="col">Ads</th><th scope="col">Range</th><th scope="col">Median</th><th id="cap-head" scope="col">Up to €750</th></tr></thead>
<tbody>{''.join(cells)}</tbody></table></div>
<p class="minor">A dash means the sample is too small. Ranges start at three ads. Medians and budget counts start at five. Select “All rents” for any pair with fewer than five ads in either search.</p>
</section>
<section class="copy">
<h2>What is missing from a campus search?</h2>
<p>The 13 areas returned 82 matches for 40 different ad IDs. Another 16 of the 56 room ads in the Milan sample were outside all 13 searches. With a €650 cap, 14 of 27 ads fell outside them. If the campus search is short, try a <a href="milan-metro-overlap.html">rail connection</a> and check the journey to the right building.</p>
<h2>How to read two searches</h2>
<p>A student with classes at two sites might start with the <strong>intersection</strong>, the ads returned by both searches. Someone willing to live near either site can use the <strong>union</strong>. Add the two counts and subtract the intersection once. The part exclusive to the second campus is what you gain by adding that search.</p>
<p>CatCasa counted long-stay Spacest ads with a Milan city match, a public listing ID and an explicit room type on 17 December 2026 UTC. A listing can appear in several circles. These results cannot establish vacancies, signed prices, total expenses or permission to share a room. <a href="methods.html#sample-versions">See the sample rules</a>.</p>
<h2 id="circles">Can one room be near both campuses?</h2>
<p>The Bocconi and IED Sciesa reference points are 2,097 metres apart. Their circles overlap. In this sample, however, none of their 17 room ads matched both searches. Compare <a href="milan-campus-map.html#first=bocconi&amp;second=ied-sciesa&amp;cap=all">Bocconi and IED Sciesa</a> with <a href="milan-campus-map.html#first=bocconi&amp;second=naba&amp;cap=all">Bocconi and NABA</a>, which had seven IDs in common.</p>
<p>Across all 78 pairs, the circles met in 44 cases. Of those, 25 pairs had at least one ad in common, leaving 19 with no shared ad. If the two reference points are more than 4 km apart, the 2 km circles cannot meet even if you remove the price limit.</p>
<p><a href="https://umap.openstreetmap.fr/it/map/milano-cercare-una-stanza-tra-13-sedi-universitari_1499218">Toggle circles on the Milan street map (Italian)</a> · <a href="https://github.com/Jason-Shen2/catcasa-rental-data/blob/main/milan-campus-overlap.ipynb">Read the calculations in a Python notebook</a></p>
<h2>Map and data downloads</h2>
<ul>
<li><a href="data/milan-campus-rooms.kml" download>Campus points and €750 examples for a map app · KML</a></li>
<li><a href="data/milan-campus-rooms.geojson" download>Campus reference points and counts · GeoJSON</a></li>
<li><a href="data/campus-pairs.csv" download>78 campus pairs and 450 budget comparisons · CSV</a></li>
<li><a href="data/campus-distances.csv" download>Centre distances and geographic overlap · CSV</a></li>
<li><a href="data/campus-coverage.csv" download>All 13 searches against the city sample · CSV</a></li>
<li><a href="data/budget-counts.csv" download>Advertised rents at each ceiling · CSV</a></li></ul>
<p class="minor">Campus points © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Metro paths adapted from the <a href="https://gisportal.comune.milano.it/server/rest/services/D_Mobilita/ATM_Metro/MapServer">Comune di Milano / AMAT network</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Paths regrouped by line, rounded and cropped. The diagram is for orientation. Use the <a href="https://www.atm.it/en/">operator</a> for travel information.</p></section>
<script type="application/json" id="campus-data">{as_json({"rows": rows, "both": both})}</script>
<script defer src="campus.js"></script></section>"""
    page("milan-campus-map.html", title, description, body, schema={
        "@type": "WebPage", "name": title,
        "mainEntity": {"@type": "Map", "name": title, "creator": org, "inLanguage": "en",
                       "isBasedOn": [base + "data/" + f for f in ["campus-pairs.csv", "campus-coverage.csv", "budget-counts.csv"]],
                       "spatialCoverage": {"@type": "City", "name": "Milan", "address": "Milan, Italy"}}
    })
