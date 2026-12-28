# How many places to stay are holiday rentals?

[Compare Italian municipalities in nine languages](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/en/) · [Dati in italiano](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/) · [CSV with 7,896 municipality codes](../docs/italy-stays/istat-2025.csv) · [Query, units and checksums](../docs/italy-stays/source.json)

In 2025 Italy had **625,369 holiday dwellings among 738,751 accommodation establishments** in Istat’s capacity survey. That is 84.7%. The category had **3,275,706 out of 7,687,036 bed places**, or 42.6%. The national shares use national counts. Averaging the local percentages would give small and large municipalities equal weight.

These figures describe annual gross accommodation capacity. An establishment that opened during just one season can count. Beds can be spread over several units, so ask which ones are inside the same apartment. A national count cannot tell you which home is free on a particular night or who manages a specific listing.

## Three places that illustrate the difference

| Municipality, 2025 | Holiday establishments / all | Share | Holiday bed places / all | Share |
| --- | ---: | ---: | ---: | ---: |
| Ostuni, Brindisi | 2,372 / 2,473 | 95.9% | 12,600 / 20,613 | 61.1% |
| Gaeta, Latina | 801 / 1,007 | 79.5% | 3,700 / 7,725 | 47.9% |
| Minturno, Latina | 360 / 435 | 82.8% | 1,829 / 4,472 | 40.9% |

Minturno has a larger share of holiday establishments than Gaeta and a smaller share of bed places in that category. The two rankings answer different questions. Search for Scauri under Minturno. Villanova di Ostuni refers to the municipality of Ostuni. Neither result is a count for an individual beach or district.

## Provenance and limits

[Istat, Capacità degli esercizi ricettivi per tipo di esercizio](https://esploradati.istat.it/RefMeta/template/GenericMetadataTemplate.html?BaseUrlMDA=https%3A%2F%2Fesploradati.istat.it%2FMETADATA_API&lang=it&metadataSetId=MS_ISTAT_TOPMETA2&nodeId=DW&reportId=DCSC_TUR_C1), 2025 municipal figures, retrieved on 28 December 2026 through [Istat’s SDMX service](https://esploradati.istat.it/SDMXWS), flow `122_54_DF_DCSC_TUR_1`, version 1.0. [Istat source terms](https://www.istat.it/note-legali/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) apply to the Istat observations. CatCasa selected two published categories, pivoted the counts, attached the 2025 area names, translated the explanations and calculated the percentages. Istat has no role in CatCasa’s accommodation search.

- `DWELLINGS` is Istat’s *alloggi in affitto*. In 2025 it includes operations run on both a business and a non-business basis. Earlier releases had a narrower category. Do not use the change to infer market growth over 2024.
- `ALL` is the corresponding total for all accommodation types. `NUM_EST` counts establishments and `BEDS` counts bed places. Istat may use the last available year when source data are missing or unusable.
- The dash in the Istat status field means the phenomenon did not exist or did not occur. We leave both associated numeric cells empty in that case. Of the 7,896 municipalities, 6,973 have four numeric values, 473 have numerical totals only, and 450 have dashes for both groups. The interface leaves percentages blank where either number is missing. It flags small groups below ten establishments.
- Open the first column as six-character text to keep leading zeros. Both location labels come from the 2025 file. For each of the 107 three-digit prefixes, the four municipal sums match exactly one published five-character area code. All 107 area codes are used exactly once. The 20 regional totals reconcile after accounting for the four separate area codes and the two autonomous provinces. Municipality, area and region sums each reconcile to all four published Italy totals.
- Figures on current CatCasa landing pages cover the platform’s own listings. The Istat counts have different coverage. They cannot establish a particular home’s price, vacancy, bed arrangement or suitability. The draft inquiry is produced locally and sent nowhere. Shared URLs use only two municipal codes.

## Reproduce the extract

The repository includes the derived data and code. To request the original national CSV, copy `source_query` and the `accept` header from [source.json](../docs/italy-stays/source.json). Run these commands from the repository root with Python 3.11 or later.

```sh
curl --fail --location --compressed --header 'Accept: application/vnd.sdmx.data+csv;version=1.0.0;labels=both' \
  'https://esploradati.istat.it/SDMXWS/rest/data/IT1,122_54_DF_DCSC_TUR_1,1.0/A..NUM_EST+BEDS.N.ALL+DWELLINGS......?startPeriod=2025&endPeriod=2025' -o national.csv
python3 -B italy_stays/extract.py national.csv
python3 -B render.py
python3 -B -m italy_stays.verify
```

The extract command compares both files byte for byte. It stops if the original response digest changes. For a different vintage, review the source categories and units before rebuilding. To regenerate the charts on macOS, run `python3 -B -m italy_stays.share_data | swift italy_stays/chart.swift docs/italy-stays`. An offline DOM check is available with `node italy_stays/verify-ui.cjs` and jsdom 26 on the module path.

Suggested citation — CatCasa (28 December 2026), [Holiday rentals in Italy by town](https://jason-shen2.github.io/catcasa-rental-data/italy-stays/en/), selection and calculations from Istat, 2025 municipal accommodation capacity data, CC BY 4.0.
