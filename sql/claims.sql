-- Every number on the site and in the README is one query in this file.
-- `python -m week check` runs them all and compares the answers with what is published. In the browser you can run them too.

-- == the data ==
-- name: rows_property | int | Rows in the property register
SELECT COUNT(*) FROM CLEAN.DEALS;
-- name: rows_orders | int | Order lines of the wholesaler
SELECT SUM(LINES) FROM CLEAN.ROW_LEDGER WHERE SOURCE = 'orders';
-- name: rows_email | int | Shoppers in the email test
SELECT SUM(CUSTOMERS) FROM CLEAN.EMAIL_CELLS;
-- name: licences | int | First driving licences since 2005
SELECT SUM(LICENCES) FROM CLEAN.LICENCE_DAYS;
-- name: last_property_day | date | Last day with a property sale in the file
SELECT MAX(REGISTERED_ON) FROM CLEAN.DEALS;

-- == Sunday ==
-- name: sundays | int | Sundays on which the call list was tried
SELECT COUNT(DISTINCT SUNDAY) FROM MART.SUNDAY_BACKTEST;
-- name: list_called | int | Customers on the call lists of all these Sundays
SELECT SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: list_stopped | int | Customers on these lists who ordered nothing in the next 90 days
SELECT SUM(STOPPED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: list_hit | per100 | On the call list, how many in 100 ordered nothing in the next 90 days
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: biggest_hit | per100 | Of the 50 biggest customers, how many in 100 ordered nothing in the next 90 days
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'the 50 biggest';
-- name: random_hit | per100 | Of 50 customers drawn by chance, how many in 100 ordered nothing in the next 90 days
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = '50 at random';
-- name: list_per_call | gbp | Sales at stake per call, call list
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: biggest_per_call | gbp | Sales at stake per call, the 50 biggest customers
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'the 50 biggest';
-- name: rfm_per_call | gbp | Sales at stake per call, textbook RFM table
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'textbook RFM';
-- name: random_per_call | gbp | Sales at stake per call, customers drawn by chance
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = '50 at random';
-- name: trees_per_call | gbp | Sales at stake per call, boosted trees
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'boosted trees';
-- name: list_share | pct | Share of all sales about to stop that fifty calls from the list reach
SELECT SUM(LOST_REACHED) / SUM(LOST_TOTAL) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: perfect_share | pct | The largest share that any fifty calls could reach
SELECT SUM(LOST_REACHED) / SUM(LOST_TOTAL) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'perfect foresight';
-- name: customers_per_sunday | int | Customers with a rhythm on an average Sunday
SELECT ROUND(AVG(CUSTOMERS)) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: list_customer_share | pct | Share of the customers that fifty calls are
SELECT SUM(CALLED) / SUM(CUSTOMERS) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: weeks_won | int | Sundays on which the list beat the biggest customers
SELECT COUNT(*)
FROM MART.SUNDAY_BACKTEST AS A
INNER JOIN MART.SUNDAY_BACKTEST AS B ON B.SUNDAY = A.SUNDAY AND B.METHOD = 'the 50 biggest'
WHERE A.METHOD = 'this list' AND A.LOST_REACHED > B.LOST_REACHED;
-- name: double_lines | int | Order lines that the workbook contains twice
SELECT LINES FROM CLEAN.ROW_LEDGER WHERE REASON = 'second copy of 1 to 9 December 2010';
-- name: order_lines_used | int | Order lines that are used
SELECT LINES FROM CLEAN.ROW_LEDGER WHERE SOURCE = 'orders' AND REASON = 'used';

-- == Monday ==
-- name: men_effect | usd2 | Extra sales per customer from the men's email
SELECT VALUE FROM MART.EMAIL_EFFECTS WHERE WHO = 'everyone' AND EMAIL = 'Men''s email' AND MEASURE = 'spend';
-- name: men_effect_low | usd2 | Extra sales per customer from the men's email, lower end of the 95% range
SELECT LOW FROM MART.EMAIL_EFFECTS WHERE WHO = 'everyone' AND EMAIL = 'Men''s email' AND MEASURE = 'spend';
-- name: men_effect_high | usd2 | Extra sales per customer from the men's email, upper end of the 95% range
SELECT HIGH FROM MART.EMAIL_EFFECTS WHERE WHO = 'everyone' AND EMAIL = 'Men''s email' AND MEASURE = 'spend';
-- name: men_per_1000 | usd0 | Extra sales from 1,000 men's emails
SELECT
    1000 * (
        SUM(IFF(EMAIL = 'Men''s email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'Men''s email', CUSTOMERS, 0))
        - SUM(IFF(EMAIL = 'No email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'No email', CUSTOMERS, 0))
    )
FROM CLEAN.EMAIL_CELLS;
-- name: women_per_1000 | usd0 | Extra sales from 1,000 women's emails
SELECT
    1000 * (
        SUM(IFF(EMAIL = 'Women''s email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'Women''s email', CUSTOMERS, 0))
        - SUM(IFF(EMAIL = 'No email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'No email', CUSTOMERS, 0))
    )
FROM CLEAN.EMAIL_CELLS;
-- name: men_visits | pct1 | Visited the shop, with the men's email
SELECT VISIT_RATE FROM MART.EMAIL_GROUPS WHERE EMAIL = 'Men''s email';
-- name: women_visits | pct1 | Visited the shop, with the women's email
SELECT VISIT_RATE FROM MART.EMAIL_GROUPS WHERE EMAIL = 'Women''s email';
-- name: none_visits | pct1 | Visited the shop, without an email
SELECT VISIT_RATE FROM MART.EMAIL_GROUPS WHERE EMAIL = 'No email';
-- name: plan_men | usd2 | Sales per customer if everybody gets the men's email
SELECT SPEND_PER_CUSTOMER FROM MART.EMAIL_PLANS WHERE PLAN = 'Men''s email to everyone';
-- name: plan_match | usd2 | Sales per customer if the email fits past purchases
SELECT SPEND_PER_CUSTOMER FROM MART.EMAIL_PLANS WHERE PLAN = 'Match the email to past purchases';
-- name: peeking | pct | False winners when somebody looks every day for two weeks
SELECT PEEKING FROM MART.FALSE_ALARMS;
-- name: waiting | pct | False winners with one look at the end
SELECT WAITING FROM MART.FALSE_ALARMS;
-- name: call_test_size | int | Customers in each half of the test for the calls
SELECT CEIL(POWER(1.959964 + 0.841621, 2) * (P * (1 - P) + (P - 0.1) * (1 - (P - 0.1))) / POWER(0.1, 2)) -- 5% level, 80% power, ten points fewer
FROM (SELECT SUM(STOPPED) / SUM(CALLED) AS P FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list') AS LIST;
-- name: call_test_sundays | int | Sundays that the test for the calls takes
SELECT CEIL(POWER(1.959964 + 0.841621, 2) * (P * (1 - P) + (P - 0.1) * (1 - (P - 0.1))) / POWER(0.1, 2) / 25) -- 25 called and 25 not called a week
FROM (SELECT SUM(STOPPED) / SUM(CALLED) AS P FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list') AS LIST;

-- == Tuesday ==
-- name: prices_used | int | Property sales with a usable price
SELECT COUNT(*) FROM CLEAN.PRICES;
-- name: price_tests | int | Sales of land and houses in the test year
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND <> 'Building';
-- name: range_kept | per100 | Of 100 sales of land and houses in the test year, how many fell inside the range
SELECT AVG(IFF(INSIDE, 1, 0)) FROM MART.PRICE_TEST WHERE KIND <> 'Building';
-- name: outside_range | int | Sales outside the range, for a valuer to see first
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND <> 'Building' AND NOT INSIDE;
-- name: land_miss | pct | Typical distance between estimate and price, land
SELECT MEDIAN(MISS) FROM MART.PRICE_TEST WHERE KIND = 'Land';
-- name: house_miss | pct | Typical distance between estimate and price, houses
SELECT MEDIAN(MISS) FROM MART.PRICE_TEST WHERE KIND = 'House';
-- name: land_tests | int | Sales of land in the test year
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND = 'Land';
-- name: house_tests | int | Sales of houses in the test year
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND = 'House';

-- == Wednesday ==
-- name: ramadans | int | Ramadans in the average
SELECT COUNT(DISTINCT YEAR) FROM MART.RAMADAN_DAYS;
-- name: ramadan_start_load | pct | Visitors in the first two weeks of Ramadan, against a normal day
SELECT AVG(LOAD) FROM MART.RAMADAN_WEEKS WHERE WEEK IN ('Ramadan week 1', 'Ramadan week 2');
-- name: busier_per_hour | pct | Extra visitors per open hour in the first two weeks of Ramadan
SELECT AVG(LOAD) / (5.0 / 7.0) - 1 -- offices open 5 hours a day in Ramadan and 7 otherwise
FROM MART.RAMADAN_WEEKS
WHERE WEEK IN ('Ramadan week 1', 'Ramadan week 2');
-- name: ramadan_peak_load | pct | Visitors in the busiest week, against a normal day
SELECT MAX(LOAD) FROM MART.RAMADAN_WEEKS;
-- name: ramadan_average | pct | Visitors over all of Ramadan, against a normal day
SELECT AVG(LOAD) FROM (SELECT YEAR, AVG(LOAD) AS LOAD FROM MART.RAMADAN_DAYS WHERE WEEK LIKE 'Ramadan%' GROUP BY YEAR) AS PER_YEAR;
-- name: dips | int | Ramadans with fewer visitors than normal
SELECT COUNT(*) FROM (SELECT YEAR, AVG(LOAD) AS LOAD FROM MART.RAMADAN_DAYS WHERE WEEK LIKE 'Ramadan%' GROUP BY YEAR) AS PER_YEAR WHERE LOAD < 1;
-- name: roster_miss | pct | Visitors planned for the wrong day with last year's roster
SELECT AVG(MISS) FROM MART.RAMADAN_CONTEST WHERE PLAN = 'last year''s roster';
-- name: moon_miss | pct | Visitors planned for the wrong day when weeks are counted from Ramadan
SELECT AVG(MISS) FROM MART.RAMADAN_CONTEST WHERE PLAN = 'counted from Ramadan';
-- name: flat_miss | pct | Visitors planned for the wrong day with one number for every week
SELECT AVG(MISS) FROM MART.RAMADAN_CONTEST WHERE PLAN = 'the same every week';
-- name: moon_won | int | Ramadans in which counting from Ramadan beat last year's roster
SELECT COUNT(*)
FROM MART.RAMADAN_CONTEST AS A
INNER JOIN MART.RAMADAN_CONTEST AS B ON B.RAMADAN = A.RAMADAN AND B.PLAN = 'last year''s roster'
WHERE A.PLAN = 'counted from Ramadan' AND A.MISS < B.MISS;
-- name: moon_beat_flat | int | Ramadans in which counting from Ramadan beat one number for every week
SELECT COUNT(*)
FROM MART.RAMADAN_CONTEST AS A
INNER JOIN MART.RAMADAN_CONTEST AS B ON B.RAMADAN = A.RAMADAN AND B.PLAN = 'the same every week'
WHERE A.PLAN = 'counted from Ramadan' AND A.MISS < B.MISS;
-- name: moon_tests | int | Past Ramadans that were planned again
SELECT COUNT(DISTINCT RAMADAN) FROM MART.RAMADAN_CONTEST;

-- == Thursday ==
-- name: whole_value | qar_bn | Whole value of all properties in the register
SELECT SUM(WHOLE_QAR) FROM CLEAN.DEALS;
-- name: paid_value | qar_bn | What buyers paid
SELECT SUM(PAID_QAR) FROM CLEAN.DEALS;
-- name: never_paid | qar_bn | Counted in the whole value of the register but never paid
SELECT SUM(WHOLE_QAR) - SUM(PAID_QAR) FROM CLEAN.DEALS;
-- name: part_sales | int | Sales of a share only
SELECT COUNT(*) FROM CLEAN.DEALS WHERE IS_PART_SALE;
-- name: small_share_paid | qar_m | Paid for 12 of the 2,400 shares of one plot
SELECT PAID_QAR FROM CLEAN.DEALS WHERE SHARES = 12 ORDER BY WHOLE_QAR DESC LIMIT 1;
-- name: small_share_whole | qar_m | Whole value of the plot of which 12 shares were sold
SELECT MAX(WHOLE_QAR) FROM CLEAN.DEALS WHERE SHARES = 12;
-- name: silent_weeks | int | Weeks without a single sale
SELECT COUNT(*) FROM CLEAN.REGISTER_WEEKS WHERE PROPERTIES = 0;
-- name: eid_weeks | int | Weeks without a sale because of Eid
SELECT COUNT(*) FROM CLEAN.REGISTER_WEEKS WHERE STATUS = 'closed for Eid';
-- name: missing_weeks | int | Weeks that are missing from the file
SELECT COUNT(*) FROM CLEAN.REGISTER_WEEKS WHERE STATUS = 'missing from the file';
-- name: october_file | int | Sales in October 2025, in the open file
SELECT FILE_DEALS FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2025-10-01'::DATE;
-- name: october_official | int | Sales in October 2025, in the official bulletin
SELECT OFFICIAL_DEALS FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2025-10-01'::DATE;
-- name: false_crash | pct_change | Fall of the plain average price of land at the end of 2023
SELECT
    AVG(IFF(REGISTERED_ON BETWEEN '2023-10-01'::DATE AND '2023-12-31'::DATE, QAR_PER_M2, NULL))
    / AVG(IFF(REGISTERED_ON BETWEEN '2023-07-01'::DATE AND '2023-09-30'::DATE, QAR_PER_M2, NULL)) - 1
FROM CLEAN.DEALS
WHERE LABEL = 'Empty Land';
-- name: true_crash | pct_change | Fall of land prices at the end of 2023, like for like
SELECT
    MAX(IFF(QUARTER = '2023-10-01'::DATE, LIKE_FOR_LIKE, NULL)) / MAX(IFF(QUARTER = '2023-07-01'::DATE, LIKE_FOR_LIKE, NULL)) - 1
FROM MART.LAND_QUARTERS;
-- name: label_house_before | int | Sales labelled House, spring 2025
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LABEL = 'House' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE;
-- name: label_house_after | int | Sales labelled House, spring 2026
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LABEL = 'House' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE;
-- name: villas_before | int | Sales labelled villa, spring 2025
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LOWER(LABEL) LIKE '%villa%' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE;
-- name: villas_after | int | Sales labelled villa, spring 2026
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LOWER(LABEL) LIKE '%villa%' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE;
-- name: houses_change | pct_change | Growth of houses and villas together
SELECT
    COUNT_IF(REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE) / COUNT_IF(REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE) - 1
FROM CLEAN.DEALS
WHERE KIND = 'House';
-- name: july_ours | qar | Paid in July 2026, from the open file
SELECT PAID_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-07-01'::DATE;
-- name: july_official | qar | Paid in July 2026, as published by the ministry
SELECT OFFICIAL_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-07-01'::DATE;
-- name: august_ours | qar | Paid in August 2026, from the open file
SELECT PAID_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-08-01'::DATE;
-- name: august_official | qar | Paid in August 2026, as published by the ministry
SELECT OFFICIAL_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-08-01'::DATE;
-- name: weekly_checked | int | Weekly releases that were checked
SELECT COUNT(*) FROM MART.RECONCILIATION WHERE KIND = 'week';
-- name: weekly_equal | int | Weekly releases that agree to the riyal
SELECT COUNT(*) FROM MART.RECONCILIATION WHERE KIND = 'week' AND ABS(OFFICIAL_QAR - WHOLE_QAR) < 1;
-- name: weekly_gap | qar_m | Difference in the one weekly release that does not agree
SELECT MAX(ABS(OFFICIAL_QAR - WHOLE_QAR)) FROM MART.RECONCILIATION WHERE KIND = 'week';
-- name: swapped_sales | int | Sales in which two columns of the register had changed places
SELECT COUNT_IF(WAS_SWAPPED) FROM CLEAN.DEALS;
-- name: fortnight_whole | qar_m | Whole value of the properties sold from 12 to 23 July 2026
SELECT WHOLE_QAR FROM MART.RECONCILIATION WHERE KIND = 'week' AND FIRST_DAY = '2026-07-12'::DATE;
-- name: fortnight_paid | qar_m | Paid for the properties sold from 12 to 23 July 2026
SELECT PAID_QAR FROM MART.RECONCILIATION WHERE KIND = 'week' AND FIRST_DAY = '2026-07-12'::DATE;
-- name: land_2026_on_2024 | pct_change1 | Rise of land prices since 2024, like for like
SELECT EXP(MEDIAN(IFF(YEAR(REGISTERED_ON) = 2026, ABOVE_USUAL, NULL)) - MEDIAN(IFF(YEAR(REGISTERED_ON) = 2024, ABOVE_USUAL, NULL))) - 1 FROM MART.LAND_COMPARED;
-- name: land_2026_on_2025 | pct_change1 | Rise of land prices since 2025, like for like
SELECT EXP(MEDIAN(IFF(YEAR(REGISTERED_ON) = 2026, ABOVE_USUAL, NULL)) - MEDIAN(IFF(YEAR(REGISTERED_ON) = 2025, ABOVE_USUAL, NULL))) - 1 FROM MART.LAND_COMPARED;
-- name: land_2024_on_2021 | pct_change1 | Fall of land prices from 2021 to 2024, like for like
SELECT EXP(MEDIAN(IFF(YEAR(REGISTERED_ON) = 2024, ABOVE_USUAL, NULL)) - MEDIAN(IFF(YEAR(REGISTERED_ON) = 2021, ABOVE_USUAL, NULL))) - 1 FROM MART.LAND_COMPARED;
-- name: districts_watched | int | Districts with enough sales to compare two years
SELECT COUNT(*) FROM MART.WATCH_LIST;
-- name: wukair_change | pct_change1 | Fall of land prices in Al Wukair in twelve months
SELECT CHANGE / 100 FROM MART.WATCH_LIST WHERE DISTRICT = 'Al Wukair';
-- name: wukair_plots | int | Plots sold in Al Wukair in these twelve months
SELECT AFTER FROM MART.WATCH_LIST WHERE DISTRICT = 'Al Wukair';
-- name: izghawa_change | pct_change1 | Rise of land prices in Izghawa 51 in twelve months
SELECT CHANGE / 100 FROM MART.WATCH_LIST WHERE DISTRICT = 'Izghawa 51';
