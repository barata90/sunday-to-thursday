-- Sunday's model inside the warehouse. The whole model is one line of arithmetic, so it needs no Python to score.
-- MART.SUNDAY_MODEL holds the eight numbers, written by week/sunday.py after every build.

USE ROLE WEEK_BUILDER;
USE WAREHOUSE WEEK_XS;
USE DATABASE WEEK;

CREATE OR REPLACE VIEW MART.CALL_LIST AS
WITH MODEL AS (
    SELECT
        MAX(IFF(INPUT = 'lateness', WEIGHT, NULL)) AS W_LATENESS,
        MAX(IFF(INPUT = 'log_orders', WEIGHT, NULL)) AS W_ORDERS,
        MAX(IFF(INPUT = 'log_gap', WEIGHT, NULL)) AS W_GAP,
        MAX(IFF(INPUT = 'log_silence', WEIGHT, NULL)) AS W_SILENCE,
        MAX(IFF(INPUT = 'pace', WEIGHT, NULL)) AS W_PACE,
        MAX(IFF(INPUT = 'unevenness', WEIGHT, NULL)) AS W_UNEVENNESS,
        MAX(IFF(INPUT = 'season', WEIGHT, NULL)) AS W_SEASON,
        MAX(IFF(INPUT = 'constant', WEIGHT, NULL)) AS CONSTANT
    FROM MART.SUNDAY_MODEL
),
TODAY AS (
    SELECT * FROM MART.SUNDAY_FEATURES WHERE SUNDAY = '2011-09-04'::DATE
),
SEASON AS (
    -- How busy the company was in the same 90 days a year before
    SELECT LN(SUM(NET_SALES)) AS SEASON
    FROM CLEAN.CUSTOMER_DAYS
    WHERE DAY >= DATEADD('DAY', -364, '2011-09-04'::DATE) AND DAY < DATEADD('DAY', -274, '2011-09-04'::DATE)
),
SCORED AS (
    SELECT
        T.*,
        1 / (1 + EXP(-(
            M.CONSTANT
            + M.W_LATENESS * LN(1 + T.SILENCE / GREATEST(T.USUAL_GAP, 1))
            + M.W_ORDERS * LN(T.ORDERS)
            + M.W_GAP * LN(1 + T.USUAL_GAP)
            + M.W_SILENCE * LN(1 + T.SILENCE)
            + M.W_PACE * LEAST(GREATEST(LN((T.SALES_90 + 1) / (T.USUAL_90 + 1)), -6), 3)
            + M.W_UNEVENNESS * LEAST(GREATEST(T.GAP_SPREAD / GREATEST(T.USUAL_GAP, 1), 0), 4)
            + M.W_SEASON * S.SEASON
        ))) AS CHANCE
    FROM TODAY AS T
    CROSS JOIN MODEL AS M
    CROSS JOIN SEASON AS S
)
SELECT
    ROW_NUMBER() OVER (ORDER BY CHANCE * USUAL_90 DESC) AS CALL_NO,
    CUSTOMER_ID,
    COUNTRY,
    SILENCE,
    USUAL_GAP,
    USUAL_90,
    CHANCE
FROM SCORED
WHERE SILENCE >= USUAL_GAP
QUALIFY CALL_NO <= 50;
