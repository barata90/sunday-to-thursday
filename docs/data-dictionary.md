# Data dictionary

The 25 tables that the pipeline publishes. They are on the site as compressed Arrow files (`site/public/data`), so every number can be worked out again in the browser. `clean` holds typed and labelled rows, `mart` holds one set of tables for each day of the week.

The models are in [`sql/`](../sql), the Python that writes the rest is in [`week/`](../week). `tests/test_docs.py` fails when a table or a column is missing here.

## clean.customer_days

What each customer of the wholesaler ordered and returned per day. 37,991 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `customer_id` | whole number | Customer number in the source |
| `day` | date | Day |
| `country` | text | Country of the customer |
| `net_sales` | number | Orders minus returns, in pounds |
| `is_order` | yes or no | At least one order. Otherwise there were only returns |

## clean.deals

One row for every property in the register of the Ministry of Justice. 30,564 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `contract_id` | text | Transaction number, encrypted by the ministry |
| `plot_id` | text | Parcel number, encrypted by the ministry |
| `registered_on` | date | Day of registration. Empty in 1,043 rows |
| `municipality` | text | One of eight municipalities |
| `district` | text | District in English |
| `district_ar` | text | District in Arabic |
| `label` | text | Type of property as the register writes it |
| `kind` | text | Land, House or Building. Labels that mean the same are one kind |
| `area_m2` | whole number | Size of the plot |
| `shares` | number | Shares sold, out of 2,400 |
| `whole_qar` | whole number | Value of the whole property |
| `paid_qar` | whole number | Value of the shares that were sold, as the register gives it. One empty row with all shares counts as the whole value |
| `qar_per_m2` | number | Whole value divided by size |
| `is_part_sale` | yes or no | Only a share was sold |
| `listing_no` | whole number | 1 for the first time the same plot appears at the same value, 2 and more when it is listed again |

## clean.email_cells

The email test, counted in groups of shoppers who are alike. 464 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `email` | text | Email received, or No email |
| `bought_before` | text | What the shopper had bought in the past year |
| `visited` | whole number | 1 if the shopper visited within two weeks |
| `bought` | whole number | 1 if the shopper bought within two weeks |
| `spend` | number | Dollars spent within two weeks |
| `customers` | whole number | Shoppers in this group |

## clean.licence_days

First driving licences per day, Ministry of Interior. 5,260 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `day` | date | Day |
| `hijri_year` | whole number | Year in the Islamic calendar (Umm al-Qura) |
| `hijri_month` | whole number | Month in the Islamic calendar |
| `hijri_day` | whole number | Day in the Islamic calendar |
| `is_ramadan` | yes or no | The day is in Ramadan |
| `is_eid` | yes or no | The day is in Eid al-Fitr or Eid al-Adha |
| `licences` | whole number | Licences issued |
| `is_closed` | yes or no | Fewer than an eighth of the usual licences of that quarter: a holiday or a closure |

## clean.prices

The sales that can be compared: one row per contract and price level, so 49 plots sold together at one price are one price. 26,088 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `price_id` | whole number | Row number |
| `contract_id` | text | See clean.deals |
| `registered_on` | date | Day of registration |
| `municipality` | text | Municipality |
| `district` | text | District of the largest plot |
| `kind` | text | Land, House or Building |
| `label` | text | Label in the register |
| `plots` | whole number | Plots in the contract at this price |
| `area_m2` | number | Average size of these plots |
| `qar_per_m2` | number | Price per square metre |
| `size_band` | text | Size group used by the land index |

## clean.register_weeks

One row per working week, with or without sales. 334 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `week_start` | date | The Sunday |
| `work_days` | whole number | Working days |
| `eid_days` | whole number | Days of Eid |
| `ramadan_days` | whole number | Days of Ramadan |
| `properties` | whole number | Properties registered |
| `paid_qar` | whole number | Money paid |
| `status` | text | published, closed for Eid, or missing from the file |

## clean.row_ledger

Where every row of the two large sources went. 11 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `source` | text | orders or property |
| `reason` | text | used, or why it was left out |
| `lines` | whole number | Number of rows |

## mart.email_effects

Difference between each email and no email. 24 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `who` | text | everyone, or a group of past purchases |
| `email` | text | Email |
| `measure` | text | visited, bought or spend |
| `with` | number | Average with the email |
| `without` | number | Average without |
| `value` | number | Difference |
| `low` | number | Lower end of the 95% range |
| `high` | number | Upper end of the 95% range |
| `p` | number | p-value of the Welch test |

## mart.email_groups

Totals of the three groups in the test. 3 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `email` | text | Group |
| `customers` | whole number | Shoppers |
| `visitors` | whole number | Shoppers who visited |
| `buyers` | whole number | Shoppers who bought |
| `spend` | number | Dollars spent |
| `visit_rate` | number | Visitors per shopper |
| `buy_rate` | number | Buyers per shopper |
| `spend_per_customer` | number | Dollars per shopper |

## mart.email_plans

What each plan would earn. 4 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `plan` | text | Rule that says who gets which email |
| `spend_per_customer` | number | Dollars per shopper under this plan |

## mart.false_alarms

The simulation of looking every day. 1 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `tests` | whole number | Simulated tests |
| `looks` | whole number | Looks per test |
| `peeking` | number | Share with a false winner when somebody looks every day |
| `waiting` | number | The same with one look at the end |

## mart.land_compared

Every sale of land next to the usual price of its district. 11,191 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `price_id` | whole number | See clean.prices |
| `registered_on` | date | Day of registration |
| `quarter` | date | First day of the quarter |
| `municipality` | text | Municipality |
| `district` | text | District |
| `size_band` | text | Size group |
| `area_m2` | number | Size |
| `qar_per_m2` | number | Price per square metre |
| `above_usual` | number | Log distance from the median price of the same district and size group over all years |

## mart.land_index

The land index with its range. 26 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `quarter` | date | First day of the quarter |
| `plots` | whole number | Plots sold |
| `index` | number | Like for like, 2024 is 100 |
| `low` | number | Lower end of the 95% range |
| `high` | number | Upper end of the 95% range |
| `average_price` | number | Average price per square metre |
| `middle_price` | number | Median price per square metre |

## mart.land_quarters

Land by quarter, worked out in SQL alone. 26 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `quarter` | date | First day of the quarter |
| `plots` | whole number | Plots sold |
| `like_for_like` | number | Index, 2024 is 100 |
| `average_price` | number | Average price per square metre |
| `middle_price` | number | Median price per square metre |

## mart.market_months

The market by month. 77 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `month` | date | First day of the month |
| `properties` | whole number | Properties registered |
| `contracts` | whole number | Contracts |
| `paid_qar` | whole number | Money paid |
| `whole_qar` | whole number | Whole value |
| `label_house` | whole number | Rows with the label House |
| `houses_and_villas` | whole number | Houses and villas together |
| `plots` | whole number | Empty plots |
| `work_days` | whole number | Working days |
| `missing_days` | whole number | Working days in weeks that are missing from the file |

## mart.municipalities

The last twelve months by municipality. 8 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `municipality` | text | Municipality |
| `properties_12m` | whole number | Properties |
| `paid_12m` | whole number | Money paid |
| `land_qar_per_m2` | number | Median price of land per square metre |

## mart.price_test

Every sale of the test year with the range it was given. 3,827 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `price_id` | whole number | See clean.prices |
| `registered_on` | date | Day of registration |
| `municipality` | text | Municipality |
| `district` | text | District |
| `kind` | text | Kind |
| `area_m2` | number | Size |
| `qar_per_m2` | number | Real price per square metre |
| `estimate` | number | Fair price before the sale was known |
| `low` | number | Lower end of the range |
| `high` | number | Upper end of the range |
| `miss` | number | Distance between estimate and price, as a share of the price |
| `inside` | yes or no | The price was inside the range |

## mart.ramadan_contest

Three plans for 12 past Ramadans. 36 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `ramadan` | whole number | Year |
| `plan` | text | Way of planning |
| `miss` | number | Visitors planned for the wrong day, as a share of all |

## mart.ramadan_days

Every open day around 18 Ramadans. 1,262 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `day` | date | Day |
| `year` | whole number | Year in the Islamic calendar |
| `week` | text | Week counted from Ramadan |
| `load` | number | Licences against a normal day |
| `licences` | whole number | Licences |
| `start_year` | whole number | Calendar year of the day |

## mart.ramadan_weeks

The shape of the season, on the dates of 2027. 15 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `week` | text | Week counted from Ramadan |
| `load` | number | Visitors per open day against a normal day |
| `error` | number | Standard error over the years |
| `lowest` | number | Lowest year |
| `highest` | number | Highest year |
| `years` | whole number | Years with open days in this week |
| `first_day` | date | First day in 2027 |
| `last_day` | date | Last day in 2027 |

## mart.reconciliation

Official totals next to the same days in the open file. 25 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `kind` | text | month or week |
| `first_day` | date | First day |
| `last_day` | date | Last day |
| `official_deals` | number | Sales as published |
| `official_qar` | whole number | Total as published |
| `is_exact` | yes or no | Published to the riyal |
| `file_deals` | whole number | Sales in the file |
| `paid_qar` | whole number | Paid, from the file |
| `whole_qar` | whole number | Whole value, from the file |
| `source` | text | Link to the publication |

## mart.sunday_backtest

Seven ways to choose 50 customers, on 40 Sundays. 280 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `sunday` | date | Sunday of the list |
| `method` | text | Way of choosing |
| `called` | whole number | Customers chosen |
| `stopped` | whole number | Of these, ordered nothing in the next 90 days |
| `lost_reached` | number | Usual 90-day sales of those who stopped |
| `lost_total` | number | The same for all customers of that Sunday |
| `customers` | whole number | Customers with a rhythm on that Sunday |

## mart.sunday_calls

The call list of each Sunday, and what happened afterwards. 2,000 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `sunday` | date | Sunday of the list |
| `rank` | whole number | Order of the calls |
| `customer_id` | whole number | Customer number |
| `country` | text | Country |
| `orders` | whole number | Days with an order in the past year |
| `last_order` | date | Day of the last order |
| `usual_gap` | number | Average days between two orders |
| `silence` | whole number | Days since the last order |
| `usual_90` | number | Usual sales in 90 days |
| `chance` | number | Chance to order nothing in the next 90 days |
| `at_risk` | number | Chance times usual sales |
| `favourite` | text | Product ordered most often |
| `best_hour` | whole number | Hour at which the customer usually orders |
| `stopped` | whole number | 1 if nothing was ordered in the next 90 days |
| `sales_next_90` | number | Sales in the next 90 days |

## mart.sunday_segments

Four groups of customers on an average Sunday. 4 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `segment` | text | Name of the group |
| `customers` | number | Customers |
| `usual_90` | number | Usual 90-day sales of the group |
| `stopped` | number | Share that stopped |
| `lost` | number | Usual sales of those who stopped |

## mart.watch_list

Districts with enough plots to compare two years. 19 rows.

| Column | Type | Meaning |
| --- | --- | --- |
| `municipality` | text | Municipality |
| `district` | text | District |
| `before` | whole number | Plots in the twelve months before |
| `after` | whole number | Plots in the last twelve months |
| `change` | number | Change of the median price in percent, like for like |
| `spread` | number | Standard deviation of the change in the bootstrap |
| `p` | number | p-value against the change of the country |
| `stands_out` | yes or no | Passes the test and differs by five points or more |
