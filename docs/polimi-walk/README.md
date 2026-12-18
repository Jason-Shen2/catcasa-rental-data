# Milan station entrances and walks to Politecnico di Milano

**CatCasa · 18 December 2026 · One fixed snapshot · Milan, Italy**

[Map of Piola and Lambrate](https://umap.openstreetmap.fr/it/map/milano-dalla-m2-a-piedi-al-politecnico-piola-o-lam_1499550) · [Change the address and direction](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/#gate=leonardo&station=piola&point=14344776328&way=go&cap=all&min=15) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/it.html#station-thresholds) · [中文](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/zh.html#station-thresholds)

## Is Piola a five-minute walk from Piazza Leonardo da Vinci 32?

Each of the four Piola M2 points lies within 400 m of the civic address. The shortest pedestrian route in this sample is 409 m. The model estimates 313 seconds, or 5 minutes and 13 seconds. The longest of the four takes 381 seconds. At Lambrate M2 the seven walks range from 828 to 1,027 seconds. Just one of the seven fits a 15-minute limit in both directions.

A radius can also hide a substantial detour. For the Villapizzone entrance point with [node 1806319762](https://www.openstreetmap.org/node/1806319762), the Via Giuseppe La Masa 34 address is 466 m away in a straight line. The [modelled trip](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/#gate=lamasa&station=villapizzone&point=1806319762&way=go&cap=all&min=10) takes 851 m and 640 seconds. The 800 m circle would include the point. The ten-minute walk would exclude it.

## What the rows represent

CatCasa combined four street addresses with 26 mapped railway or metro entrance points. Fifteen points around Milano Bovisa Politecnico, Villapizzone and Dergano each pair with three addresses at Bovisa. Eleven points around Piola and Lambrate pair with one Leonardo address. This produces 15 × 3 + 11 = **56 pairs**, grouped into 11 station and address combinations. Each pair was routed in both directions.

These files describe public locations. The separate study of room ads happens to have 56 ads as well. The two sets have no common row identifier. No residential itineraries, apartment locations, occupants or advertiser identifiers appear in the four files below.

| File | Rows | Keys and measurements |
|---|---:|---|
| [Street points](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/addresses.csv) | 4 | `gate` joins to a civic address. `polimi_offices` records building references, `municipal_idmaster` identifies the municipal source row. Latitude and longitude are decimal degrees rounded to six places. |
| [Station metrics](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/station-metrics.csv) | 56 | One row per `gate` and `osm_node`. `station` groups entrance points, `mode` identifies rail or metro. Coordinates locate the mapped station point. `straight_metres` is the great-circle distance between the two input points. The `to_gate` and `return` columns hold path length and estimated time by direction. `max_snap_metres` reports the largest displacement when matching an endpoint to the walk network. |
| [Route lines](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/station-walks.geojson) | 112 | GeoJSON LineStrings in longitude, latitude order. Join on `gate` and `osm_node`. Direction `to_gate` starts at the station. Direction `to_station` starts at the campus street address. Properties include metres and seconds. Keep node identifiers as text. |
| [Radius and time limits](https://jason-shen2.github.io/catcasa-rental-data/polimi-walk/station-thresholds.csv) | 312 | For each of 26 integer limits from 5 to 30 minutes, one total row with both keys equal to `all` and 11 station and address rows. Read the totals or add the detail rows for one limit. Summing both would double the counts. |

## Comparing radius and walk time

At a nominal 4.8 km/h, one minute corresponds to 80 metres. For a limit of *t* minutes, compare the published integer distance with 80 × *t* and each directional time with 60 × *t*. The upper limit is inclusive.

- `pairs` is the group size. `in_radius` uses straight-line distance. `to_gate_within_metres` applies the same distance limit along the inbound street route.
- `to_gate_within_time` and `return_within_time` count the directions separately. `both_within_time` requires each direction to fit on its own. At eight minutes the counts are 21, 20 and 20 respectively.
- `radius_only` counts pairs inside the circle that fail the two-direction test. `time_only` counts the converse. Subtract the first and add the second to `in_radius` to obtain `both_within_time`.

The routing engine was Valhalla 3.9.3, using its pedestrian profile and a 4.8 km/h walking speed on a December 2026 OpenStreetMap network. The largest endpoint displacement per pair ranges from 2.5 to 7.3 m across the published pairs. The extra digits help explain borderline results. Actual travel times will vary. The estimates omit station corridors, platform access, waiting for a train and walking from the address to the classroom. CatCasa did not time these routes in person. Two points close together can refer to different parts of the same access. Check closures, opening hours and accessibility before using a route.

## Reproduction and sources

From the root of [the repository](https://github.com/Jason-Shen2/catcasa-rental-data), run `python3 -B verify_walk.py` for an endpoint, distance and geometry check and `python3 -B station_thresholds.py` to recalculate every threshold from the published rows. The two checks use only the Python standard library. Add `--write` to the second command to regenerate the threshold CSV. They check the saved route outputs without reconstructing a historical routing graph.

- [Polimi reception points and opening hours](https://www.polimi.it/campus-e-servizi/spazi-e-aule-studio/spazi/portinerie) · [Directions to Leonardo](https://www.fisi.polimi.it/it/contatti) · [Design department directions](https://www.dipartimentodesign.polimi.it/it/contatti).
- The civic coordinates come from the [Comune di Milano DS634 register](https://dati.comune.milano.it/dataset/ds634-numeri-civici-coordinate) of 1 December 2026. Four records were selected and coordinates rounded under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Station points and pedestrian routing use © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Station metrics, walking routes and their threshold counts are derived station data under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). These notices concern the named geographic files. The separate rental tables are outside this comparison.

When citing the figures, give CatCasa as the publisher, the observation date, the station and campus address or full sample size, the time limit and the directions tested.
