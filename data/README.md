# Data

| Source | Publisher | Licence | In this repository |
| --- | --- | --- | --- |
| [Weekly Real Estate Sales Bulletin](https://www.data.gov.qa/explore/dataset/weekly-real-estates-sales-bulletin/) | Ministry of Justice, Qatar | CC BY 4.0 | `snapshot/property_deals.csv.gz`, as published on 24 December 2026 |
| [Weekly Residential Units Sales Bulletin](https://www.data.gov.qa/explore/dataset/weekly-residential-units-sales-bulletin/) | Ministry of Justice, Qatar | CC BY 4.0 | `snapshot/apartment_deals.csv.gz`, loaded but not analysed |
| [First driving licences](https://www.data.gov.qa/explore/dataset/license0/) | Ministry of Interior, Qatar | CC BY 4.0 | `snapshot/licences.csv.gz`, added up per day by the portal |
| [Municipal boundaries](https://www.geoboundaries.org) | geoBoundaries | CC BY 4.0 | `snapshot/municipalities.geojson.gz` |
| [Online Retail II](https://doi.org/10.24432/C5CG6D) | Daqing Chen, UCI Machine Learning Repository | CC BY 4.0 | Downloaded to `raw/` on the first run |
| [E-mail challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) | Kevin Hillstrom, MineThatData | None stated | Downloaded to `raw/` on the first run. Only totals are published here |
| [`official_totals.csv`](official_totals.csv) | Copied from news releases, each with its link | Facts | 25 official totals, to check the register against |

`snapshot/manifest.json` holds the day each file was read and its fingerprint. `python -m week fetch --refresh` replaces the snapshots with what the portal holds today.

The columns of the finished tables are described in the [data dictionary](../docs/data-dictionary.md).
