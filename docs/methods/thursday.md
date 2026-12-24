# Method card: the state of the market

| | |
| --- | --- |
| **Answers** | Whether land prices rose or fell, and what can be said about totals |
| **Code** | [`sql/24_thursday.sql`](../../sql/24_thursday.sql), [`week/thursday.py`](../../week/thursday.py), [`week/quality.py`](../../week/quality.py) |
| **Data** | Property register of the Ministry of Justice of Qatar (data.gov.qa, CC BY 4.0), and 25 official totals copied from the ministry's releases with their links ([`data/official_totals.csv`](../../data/official_totals.csv)) |

## Steps

1. Tell what was paid from the value of the whole property. The register gives both, in two columns that are easy to confuse. In 53 sales of 2026 the columns have changed places, and the load puts them back.
2. Mark every week without a sale as closed for Eid or as missing from the file.
3. Compare each plot with the usual price of its own district and size band, in logs.
4. The index is the median of these distances per quarter, with 2024 as 100. One thousand bootstrap draws give the band.
5. Compare the last twelve months with the twelve before in each district with at least 15 plots in both. Hold the false discovery rate at 5% and ask for a gap of five points from the country.
6. Add up the same days as each official release and compare.

## How it was tested

Two monthly totals and ten of eleven weekly totals match the ministry's to the riyal. The eleventh differs by QAR 4.2 million, which is the value of one sale with swapped columns. The central bank's own property price index points the same way.

## What it assumes

* Within a district and a size band, the plots sold in one quarter are like those sold in another.
* The weeks that are missing are missing for technical reasons, not because of prices. A median hardly notices a missing week. A total does, so no total is reported across one.

## Where it is weak

* The last quarter has fewer plots and a wide band.
* The size of a plot is known, but not whether it lies at a main road.
* "Stands out" means that something happened in a district, not why.
