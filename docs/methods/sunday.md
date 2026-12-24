# Method card: the call list

| | |
| --- | --- |
| **Answers** | Which customers are most likely to stop, weighted by what they usually spend |
| **Code** | [`sql/20_sunday.sql`](../../sql/20_sunday.sql), [`week/sunday.py`](../../week/sunday.py), [`snowflake/3_score.sql`](../../snowflake/3_score.sql) |
| **Data** | Online Retail II (UCI, CC BY 4.0): 1,067,371 order lines of a British wholesaler, December 2009 to December 2011 |

## Steps

1. Clean the order lines. Every line that is left out carries its reason. The nine days that stand on two sheets of the workbook count once.
2. For each Sunday, use the past 365 days to work out each customer's usual gap, its spread, the silence, and the usual 90-day sales.
3. Turn these into seven inputs: lateness, number of orders, gap, silence, pace, unevenness and the season.
4. Fit a logistic regression on the Sundays whose 90 days were already over.
5. Keep the late customers and rank them by chance to stop times usual sales. The first fifty are the list.

## How it was tested

Forty Sundays, one after another, each with a model that had seen only earlier Sundays. Seven ways to choose fifty customers compete, among them a textbook RFM table, boosted trees and pure chance. The range of the lead comes from drawing blocks of thirteen weeks, because neighbouring Sundays share most of their 90 days.

## What it assumes

* The past year tells what is usual. A customer who changes the rhythm for good will look late for a while.
* The season of the coming 90 days resembles last year's.
* Net sales measure what a customer is worth. Margin per product is not in the file.

## Where it is weak

* Below a chance of about 40% it is too calm. The ranking is not affected, but do not read the small chances as exact.
* It says who is about to stop, not whom a call will keep.
* It learned from one British company. On another company's orders the weights have to be fitted again.

## When I would fit it again

Every quarter, or when fewer than 35 of the first 100 customers on the list stop, four Sundays in a row.
