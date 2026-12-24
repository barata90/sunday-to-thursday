-- Every number on the site and in the README is one query in this file.
-- `python -m week check` runs them all and compares the answers with what is published. In the browser you can run them too.

-- == the data ==
-- name: rows_property | int
SELECT COUNT(*) FROM CLEAN.DEALS;
-- name: rows_orders | int
SELECT SUM(LINES) FROM CLEAN.ROW_LEDGER WHERE SOURCE = 'orders';
-- name: rows_email | int
SELECT SUM(CUSTOMERS) FROM CLEAN.EMAIL_CELLS;
-- name: licences | int
SELECT SUM(LICENCES) FROM CLEAN.LICENCE_DAYS;
-- name: last_property_day | date
SELECT MAX(REGISTERED_ON) FROM CLEAN.DEALS;

-- == Sunday ==
-- name: sundays | int
SELECT COUNT(DISTINCT SUNDAY) FROM MART.SUNDAY_BACKTEST;
-- name: list_called | int
SELECT SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: list_stopped | int
SELECT SUM(STOPPED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: list_hit | per100
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: biggest_hit | per100
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'the 50 biggest';
-- name: random_hit | per100
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = '50 at random';
-- name: trees_hit | per100
SELECT SUM(STOPPED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'boosted trees';
-- name: list_per_call | gbp
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: biggest_per_call | gbp
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'the 50 biggest';
-- name: rfm_per_call | gbp
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'textbook RFM';
-- name: random_per_call | gbp
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = '50 at random';
-- name: trees_per_call | gbp
SELECT SUM(LOST_REACHED) / SUM(CALLED) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'boosted trees';
-- name: list_share | pct
SELECT SUM(LOST_REACHED) / SUM(LOST_TOTAL) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: perfect_share | pct
SELECT SUM(LOST_REACHED) / SUM(LOST_TOTAL) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'perfect foresight';
-- name: customers_per_sunday | int
SELECT ROUND(AVG(CUSTOMERS)) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: list_customer_share | pct
SELECT SUM(CALLED) / SUM(CUSTOMERS) FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list';
-- name: weeks_won | int
SELECT COUNT(*)
FROM MART.SUNDAY_BACKTEST AS A
INNER JOIN MART.SUNDAY_BACKTEST AS B ON B.SUNDAY = A.SUNDAY AND B.METHOD = 'the 50 biggest'
WHERE A.METHOD = 'this list' AND A.LOST_REACHED > B.LOST_REACHED;
-- name: call_first_customers | int
SELECT ROUND(CUSTOMERS) FROM MART.SUNDAY_SEGMENTS WHERE SEGMENT = 'Call first';
-- name: double_lines | int
SELECT LINES FROM CLEAN.ROW_LEDGER WHERE REASON = 'second copy of 1 to 9 December 2010';
-- name: order_lines_used | int
SELECT LINES FROM CLEAN.ROW_LEDGER WHERE SOURCE = 'orders' AND REASON = 'used';

-- == Monday ==
-- name: men_effect | usd2
SELECT VALUE FROM MART.EMAIL_EFFECTS WHERE WHO = 'everyone' AND EMAIL = 'Men''s email' AND MEASURE = 'spend';
-- name: men_effect_low | usd2
SELECT LOW FROM MART.EMAIL_EFFECTS WHERE WHO = 'everyone' AND EMAIL = 'Men''s email' AND MEASURE = 'spend';
-- name: men_effect_high | usd2
SELECT HIGH FROM MART.EMAIL_EFFECTS WHERE WHO = 'everyone' AND EMAIL = 'Men''s email' AND MEASURE = 'spend';
-- name: men_per_1000 | usd0
SELECT
    1000 * (
        SUM(IFF(EMAIL = 'Men''s email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'Men''s email', CUSTOMERS, 0))
        - SUM(IFF(EMAIL = 'No email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'No email', CUSTOMERS, 0))
    )
FROM CLEAN.EMAIL_CELLS;
-- name: women_per_1000 | usd0
SELECT
    1000 * (
        SUM(IFF(EMAIL = 'Women''s email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'Women''s email', CUSTOMERS, 0))
        - SUM(IFF(EMAIL = 'No email', SPEND * CUSTOMERS, 0)) / SUM(IFF(EMAIL = 'No email', CUSTOMERS, 0))
    )
FROM CLEAN.EMAIL_CELLS;
-- name: men_visits | pct1
SELECT VISIT_RATE FROM MART.EMAIL_GROUPS WHERE EMAIL = 'Men''s email';
-- name: women_visits | pct1
SELECT VISIT_RATE FROM MART.EMAIL_GROUPS WHERE EMAIL = 'Women''s email';
-- name: none_visits | pct1
SELECT VISIT_RATE FROM MART.EMAIL_GROUPS WHERE EMAIL = 'No email';
-- name: plan_men | usd2
SELECT SPEND_PER_CUSTOMER FROM MART.EMAIL_PLANS WHERE PLAN = 'Men''s email to everyone';
-- name: plan_match | usd2
SELECT SPEND_PER_CUSTOMER FROM MART.EMAIL_PLANS WHERE PLAN = 'Match the email to past purchases';
-- name: peeking | pct
SELECT PEEKING FROM MART.FALSE_ALARMS;
-- name: waiting | pct
SELECT WAITING FROM MART.FALSE_ALARMS;
-- name: call_test_size | int
SELECT CEIL(POWER(1.959964 + 0.841621, 2) * (P * (1 - P) + (P - 0.1) * (1 - (P - 0.1))) / POWER(0.1, 2)) -- 5% level, 80% power, ten points fewer
FROM (SELECT SUM(STOPPED) / SUM(CALLED) AS P FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list') AS LIST;
-- name: call_test_sundays | int
SELECT CEIL(POWER(1.959964 + 0.841621, 2) * (P * (1 - P) + (P - 0.1) * (1 - (P - 0.1))) / POWER(0.1, 2) / 25) -- 25 called and 25 not called a week
FROM (SELECT SUM(STOPPED) / SUM(CALLED) AS P FROM MART.SUNDAY_BACKTEST WHERE METHOD = 'this list') AS LIST;

-- == Tuesday ==
-- name: prices_used | int
SELECT COUNT(*) FROM CLEAN.PRICES;
-- name: price_tests | int
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND <> 'Building';
-- name: range_kept | per100
SELECT AVG(IFF(INSIDE, 1, 0)) FROM MART.PRICE_TEST WHERE KIND <> 'Building';
-- name: outside_range | int
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND <> 'Building' AND NOT INSIDE;
-- name: land_miss | pct
SELECT MEDIAN(MISS) FROM MART.PRICE_TEST WHERE KIND = 'Land';
-- name: house_miss | pct
SELECT MEDIAN(MISS) FROM MART.PRICE_TEST WHERE KIND = 'House';
-- name: land_tests | int
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND = 'Land';
-- name: house_tests | int
SELECT COUNT(*) FROM MART.PRICE_TEST WHERE KIND = 'House';

-- == Wednesday ==
-- name: ramadans | int
SELECT COUNT(DISTINCT YEAR) FROM MART.RAMADAN_DAYS;
-- name: ramadan_start_load | pct
SELECT AVG(LOAD) FROM MART.RAMADAN_WEEKS WHERE WEEK IN ('Ramadan week 1', 'Ramadan week 2');
-- name: busier_per_hour | pct
SELECT AVG(LOAD) / (5.0 / 7.0) - 1 -- offices open 5 hours a day in Ramadan and 7 otherwise
FROM MART.RAMADAN_WEEKS
WHERE WEEK IN ('Ramadan week 1', 'Ramadan week 2');
-- name: ramadan_peak_load | pct
SELECT MAX(LOAD) FROM MART.RAMADAN_WEEKS;
-- name: ramadan_average | pct
SELECT AVG(LOAD) FROM (SELECT YEAR, AVG(LOAD) AS LOAD FROM MART.RAMADAN_DAYS WHERE WEEK LIKE 'Ramadan%' GROUP BY YEAR) AS PER_YEAR;
-- name: dips | int
SELECT COUNT(*) FROM (SELECT YEAR, AVG(LOAD) AS LOAD FROM MART.RAMADAN_DAYS WHERE WEEK LIKE 'Ramadan%' GROUP BY YEAR) AS PER_YEAR WHERE LOAD < 1;
-- name: roster_miss | pct
SELECT AVG(MISS) FROM MART.RAMADAN_CONTEST WHERE PLAN = 'last year''s roster';
-- name: moon_miss | pct
SELECT AVG(MISS) FROM MART.RAMADAN_CONTEST WHERE PLAN = 'counted from Ramadan';
-- name: flat_miss | pct
SELECT AVG(MISS) FROM MART.RAMADAN_CONTEST WHERE PLAN = 'the same every week';
-- name: moon_won | int
SELECT COUNT(*)
FROM MART.RAMADAN_CONTEST AS A
INNER JOIN MART.RAMADAN_CONTEST AS B ON B.RAMADAN = A.RAMADAN AND B.PLAN = 'last year''s roster'
WHERE A.PLAN = 'counted from Ramadan' AND A.MISS < B.MISS;
-- name: moon_beat_flat | int
SELECT COUNT(*)
FROM MART.RAMADAN_CONTEST AS A
INNER JOIN MART.RAMADAN_CONTEST AS B ON B.RAMADAN = A.RAMADAN AND B.PLAN = 'the same every week'
WHERE A.PLAN = 'counted from Ramadan' AND A.MISS < B.MISS;
-- name: moon_tests | int
SELECT COUNT(DISTINCT RAMADAN) FROM MART.RAMADAN_CONTEST;

-- == Thursday ==
-- name: whole_value | qar_bn
SELECT SUM(WHOLE_QAR) FROM CLEAN.DEALS;
-- name: paid_value | qar_bn
SELECT SUM(PAID_QAR) FROM CLEAN.DEALS;
-- name: never_paid | qar_bn
SELECT SUM(WHOLE_QAR) - SUM(PAID_QAR) FROM CLEAN.DEALS;
-- name: part_sales | int
SELECT COUNT(*) FROM CLEAN.DEALS WHERE IS_PART_SALE;
-- name: small_share_paid | qar_m
SELECT PAID_QAR FROM CLEAN.DEALS WHERE SHARES = 12 ORDER BY WHOLE_QAR DESC LIMIT 1;
-- name: small_share_whole | qar_m
SELECT MAX(WHOLE_QAR) FROM CLEAN.DEALS WHERE SHARES = 12;
-- name: silent_weeks | int
SELECT COUNT(*) FROM CLEAN.REGISTER_WEEKS WHERE PROPERTIES = 0;
-- name: eid_weeks | int
SELECT COUNT(*) FROM CLEAN.REGISTER_WEEKS WHERE STATUS = 'closed for Eid';
-- name: missing_weeks | int
SELECT COUNT(*) FROM CLEAN.REGISTER_WEEKS WHERE STATUS = 'missing from the file';
-- name: october_file | int
SELECT FILE_DEALS FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2025-10-01'::DATE;
-- name: october_official | int
SELECT OFFICIAL_DEALS FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2025-10-01'::DATE;
-- name: false_crash | pct_change
SELECT
    AVG(IFF(REGISTERED_ON BETWEEN '2023-10-01'::DATE AND '2023-12-31'::DATE, QAR_PER_M2, NULL))
    / AVG(IFF(REGISTERED_ON BETWEEN '2023-07-01'::DATE AND '2023-09-30'::DATE, QAR_PER_M2, NULL)) - 1
FROM CLEAN.DEALS
WHERE LABEL = 'Empty Land';
-- name: true_crash | pct_change
SELECT
    MAX(IFF(QUARTER = '2023-10-01'::DATE, LIKE_FOR_LIKE, NULL)) / MAX(IFF(QUARTER = '2023-07-01'::DATE, LIKE_FOR_LIKE, NULL)) - 1
FROM MART.LAND_QUARTERS;
-- name: label_house_before | int
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LABEL = 'House' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE;
-- name: label_house_after | int
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LABEL = 'House' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE;
-- name: villas_before | int
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LOWER(LABEL) LIKE '%villa%' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE;
-- name: villas_after | int
SELECT COUNT(*) FROM CLEAN.DEALS WHERE LOWER(LABEL) LIKE '%villa%' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE;
-- name: houses_change | pct_change
SELECT
    COUNT_IF(REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE) / COUNT_IF(REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE) - 1
FROM CLEAN.DEALS
WHERE KIND = 'House';
-- name: july_ours | qar
SELECT PAID_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-07-01'::DATE;
-- name: july_official | qar
SELECT OFFICIAL_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-07-01'::DATE;
-- name: august_ours | qar
SELECT PAID_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-08-01'::DATE;
-- name: august_official | qar
SELECT OFFICIAL_QAR FROM MART.RECONCILIATION WHERE KIND = 'month' AND FIRST_DAY = '2026-08-01'::DATE;
-- name: weekly_checked | int
SELECT COUNT(*) FROM MART.RECONCILIATION WHERE KIND = 'week';
-- name: weekly_equal | int
SELECT COUNT(*) FROM MART.RECONCILIATION WHERE KIND = 'week' AND ABS(OFFICIAL_QAR - WHOLE_QAR) < 1;
-- name: fortnight_whole | qar_m
SELECT WHOLE_QAR FROM MART.RECONCILIATION WHERE KIND = 'week' AND FIRST_DAY = '2026-07-12'::DATE;
-- name: fortnight_paid | qar_m
SELECT PAID_QAR FROM MART.RECONCILIATION WHERE KIND = 'week' AND FIRST_DAY = '2026-07-12'::DATE;
-- name: land_2026_on_2024 | pct_change1
SELECT EXP(MEDIAN(IFF(YEAR(REGISTERED_ON) = 2026, ABOVE_USUAL, NULL)) - MEDIAN(IFF(YEAR(REGISTERED_ON) = 2024, ABOVE_USUAL, NULL))) - 1 FROM MART.LAND_COMPARED;
-- name: land_2026_on_2025 | pct_change1
SELECT EXP(MEDIAN(IFF(YEAR(REGISTERED_ON) = 2026, ABOVE_USUAL, NULL)) - MEDIAN(IFF(YEAR(REGISTERED_ON) = 2025, ABOVE_USUAL, NULL))) - 1 FROM MART.LAND_COMPARED;
-- name: land_2024_on_2021 | pct_change1
SELECT EXP(MEDIAN(IFF(YEAR(REGISTERED_ON) = 2024, ABOVE_USUAL, NULL)) - MEDIAN(IFF(YEAR(REGISTERED_ON) = 2021, ABOVE_USUAL, NULL))) - 1 FROM MART.LAND_COMPARED;
-- name: districts_watched | int
SELECT COUNT(*) FROM MART.WATCH_LIST;
-- name: wukair_change | pct_change1
SELECT CHANGE / 100 FROM MART.WATCH_LIST WHERE DISTRICT = 'Al Wukair';
-- name: wukair_plots | int
SELECT AFTER FROM MART.WATCH_LIST WHERE DISTRICT = 'Al Wukair';
-- name: izghawa_change | pct_change1
SELECT CHANGE / 100 FROM MART.WATCH_LIST WHERE DISTRICT = 'Izghawa 51';
