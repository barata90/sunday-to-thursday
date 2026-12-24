# Method card: the fair price

| | |
| --- | --- |
| **Answers** | What land or a house of this size usually costs in this district, and how far off that can be |
| **Code** | [`sql/10_property.sql`](../../sql/10_property.sql), [`week/tuesday.py`](../../week/tuesday.py), [`site/src/lib/price.ts`](../../site/src/lib/price.ts) |
| **Data** | Property register of the Ministry of Justice of Qatar (data.gov.qa, CC BY 4.0): 30,564 rows since July 2020, 26,088 usable prices |

## Steps

1. Put labels that mean the same into one kind. "House" and "Villa" become House, because the ministry moved villas from one label to the other.
2. Take the price of the whole property, also when only a share was sold, and divide it by the size of the plot.
3. Count plots that were sold together at one price as one price. Leave out rows without a date or a district, plots below 80 or above 20,000 square metres, prices under a quarter or over four times the usual price of the district, and plots that were listed before at the same price.
4. For a question, find the latest sales of the same kind in the same district: 40 for land, 80 for houses. If there are fewer than five, use the municipality.
5. Move each price to the size in question. Weigh recent sales and sales of a similar size more. The weighted median is the fair price.
6. The range is the middle 80% of the method's own errors in the year before.

## How it was tested

Settings and ranges come from December 2024 to November 2025. The test is the year after, 3,546 sales of land and houses that the method had never seen. For each sale only earlier sales were used. Boosted trees with the same information were trained again every month and did not do better.

## What it assumes

* The contract states the real price.
* The neighbours of the past months are a fair guide to today.
* The errors of next year look like those of last year. The monthly chart checks exactly this.

## Where it is weak

* Houses. The register knows neither age nor state nor the number of rooms.
* Districts with few sales. Al Shahniya had 14 in the test year and a typical miss of 31%.
* Whole buildings, whose price follows the rent.

## When I would set it again

When the share inside the range leaves the grey band of the monthly chart, or once a year in December.
