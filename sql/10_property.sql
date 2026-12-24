-- The register of the Ministry of Justice, typed and labelled. No row is dropped here.

CREATE OR REPLACE TABLE CLEAN.DEALS AS
WITH MARKED AS (
    SELECT
        *,
        -- On a few days in March and May 2026 two columns changed places. The price per square metre stands in the column for
        -- the shares, and the shares stand in the column for the value of the share.
        PRICE_PER_SQUARE_METER IS NULL AND COALESCE(SHARE_VALUE, 0) BETWEEN 1 AND 2400 AS WAS_SWAPPED
    FROM RAW.PROPERTY_DEALS
),
TYPED AS (
    SELECT
        ENCRYPTED_TRANSACTION_NUMBER AS CONTRACT_ID,
        ENCRYPTED_PARCEL_NUMBER AS PLOT_ID,
        REGISTRATION_DATE AS REGISTERED_ON,
        TRIM(REPLACE(MUNICIPALITY_NAME, 'Municipality', '')) AS MUNICIPALITY,
        TRIM(DISTRICT_NAME) AS DISTRICT,
        TRIM(DISTRICT_NAME_AR) AS DISTRICT_AR,
        TRIM(PROPERTY_TYPE) AS LABEL,
        CASE
            WHEN PROPERTY_TYPE = 'Empty Land' THEN 'Land'
            WHEN LOWER(PROPERTY_TYPE) LIKE '%villa%'
                OR LOWER(PROPERTY_TYPE) LIKE '%hous%'
                OR LOWER(PROPERTY_TYPE) LIKE '%home%'
                OR LOWER(PROPERTY_TYPE) LIKE '%palace%'
                OR LOWER(PROPERTY_TYPE) LIKE '%majlis%' THEN 'House'
            ELSE 'Building'
        END AS KIND,
        AREA_SQUARE_METERS AS AREA_M2,
        IFF(WAS_SWAPPED, SHARE_VALUE, NUMBER_OF_SHARES_2400) AS SHARES,
        PROPERTY_VALUE AS WHOLE_QAR,
        CASE
            WHEN WAS_SWAPPED THEN PROPERTY_VALUE * SHARE_VALUE / 2400
            -- One row has no amount paid but carries all 2,400 shares, so the whole value was paid.
            WHEN SHARE_VALUE IS NULL THEN IFF(NUMBER_OF_SHARES_2400 = 2400, PROPERTY_VALUE, NULL)
            -- Nobody pays more for a share than the whole is worth.
            ELSE LEAST(SHARE_VALUE, PROPERTY_VALUE)
        END AS PAID_QAR,
        WAS_SWAPPED
    FROM MARKED
)
SELECT
    CONTRACT_ID,
    PLOT_ID,
    REGISTERED_ON,
    MUNICIPALITY,
    DISTRICT,
    DISTRICT_AR,
    LABEL,
    KIND,
    AREA_M2,
    SHARES,
    WHOLE_QAR,
    PAID_QAR,
    WHOLE_QAR / NULLIF(AREA_M2, 0) AS QAR_PER_M2,
    PAID_QAR < WHOLE_QAR * 0.999 AS IS_PART_SALE,
    WAS_SWAPPED,
    -- The same plot at the same price can appear again months later. It counts once as a price.
    ROW_NUMBER() OVER (PARTITION BY PLOT_ID, WHOLE_QAR ORDER BY REGISTERED_ON NULLS LAST, CONTRACT_ID) AS LISTING_NO
FROM TYPED;

-- One price per contract and price level. Forty-nine plots sold in one contract at one price per square metre are one price.
CREATE OR REPLACE TABLE CLEAN.PRICE_CANDIDATES AS
WITH LEVELS AS (
    SELECT
        *,
        ROUND(QAR_PER_M2, -1) AS PRICE_LEVEL,
        -- the largest plot gives the group its district and kind
        ROW_NUMBER() OVER (PARTITION BY CONTRACT_ID, ROUND(QAR_PER_M2, -1) ORDER BY AREA_M2 DESC, PLOT_ID, LISTING_NO) = 1 AS IS_LARGEST
    FROM CLEAN.DEALS
),
BLENDED AS (
    SELECT
        CONTRACT_ID,
        PRICE_LEVEL,
        MIN(REGISTERED_ON) AS REGISTERED_ON,
        MAX(IFF(IS_LARGEST, MUNICIPALITY, NULL)) AS MUNICIPALITY,
        MAX(IFF(IS_LARGEST, DISTRICT, NULL)) AS DISTRICT,
        MAX(IFF(IS_LARGEST, KIND, NULL)) AS KIND,
        MAX(IFF(IS_LARGEST, LABEL, NULL)) AS LABEL,
        COUNT(*) AS PLOTS,
        SUM(AREA_M2) / COUNT(*) AS AREA_M2,
        ROUND(SUM(WHOLE_QAR) / NULLIF(SUM(AREA_M2), 0), 4) AS QAR_PER_M2,
        MIN(LISTING_NO) AS LISTING_NO
    FROM LEVELS
    GROUP BY CONTRACT_ID, PRICE_LEVEL
),
COMPARED AS (
    SELECT
        *,
        MEDIAN(IFF(QAR_PER_M2 > 0, LN(QAR_PER_M2), NULL)) OVER (PARTITION BY DISTRICT, KIND) AS USUAL_LN
    FROM BLENDED
)
SELECT
    CONTRACT_ID,
    REGISTERED_ON,
    MUNICIPALITY,
    DISTRICT,
    KIND,
    LABEL,
    PLOTS,
    AREA_M2,
    QAR_PER_M2,
    CASE
        WHEN REGISTERED_ON IS NULL THEN 'no date'
        WHEN DISTRICT IS NULL THEN 'no district'
        WHEN LISTING_NO > 1 THEN 'listed before at the same price'
        WHEN QAR_PER_M2 IS NULL OR QAR_PER_M2 <= 0 THEN 'no usable price'
        WHEN AREA_M2 NOT BETWEEN 80 AND 20000 THEN 'smaller than 80 or larger than 20,000 square metres'
        WHEN ABS(LN(QAR_PER_M2) - USUAL_LN) > LN(4) THEN 'under a quarter or over four times the usual price of its district'
    END AS LEFT_OUT_BECAUSE
FROM COMPARED;

CREATE OR REPLACE TABLE CLEAN.PRICES AS
SELECT
    ROW_NUMBER() OVER (ORDER BY REGISTERED_ON, CONTRACT_ID, QAR_PER_M2) AS PRICE_ID,
    CONTRACT_ID,
    REGISTERED_ON,
    MUNICIPALITY,
    DISTRICT,
    KIND,
    LABEL,
    PLOTS,
    AREA_M2,
    QAR_PER_M2,
    CASE
        WHEN AREA_M2 < 400 THEN '1. under 400'
        WHEN AREA_M2 < 600 THEN '2. 400 to 599'
        WHEN AREA_M2 < 800 THEN '3. 600 to 799'
        WHEN AREA_M2 < 1200 THEN '4. 800 to 1,199'
        WHEN AREA_M2 < 2500 THEN '5. 1,200 to 2,499'
        ELSE '6. 2,500 and more'
    END AS SIZE_BAND
FROM CLEAN.PRICE_CANDIDATES
WHERE LEFT_OUT_BECAUSE IS NULL;

-- Every week the register should cover. A silent week is either Eid or a bulletin that never reached the open file.
CREATE OR REPLACE TABLE CLEAN.REGISTER_WEEKS AS
WITH DAYS AS (
    SELECT
        DATEADD('DAY', -MOD(DATEDIFF('DAY', '2020-07-05'::DATE, DAY), 7), DAY) AS WEEK_START,
        DAY,
        IS_EID,
        IS_RAMADAN
    FROM RAW.CALENDAR
    WHERE IS_WORK_DAY AND DAY BETWEEN '2020-07-05'::DATE AND '2026-11-26'::DATE
),
PER_DAY AS (
    SELECT REGISTERED_ON, COUNT(*) AS PROPERTIES, SUM(PAID_QAR) AS PAID_QAR
    FROM CLEAN.DEALS
    WHERE REGISTERED_ON IS NOT NULL
    GROUP BY REGISTERED_ON
)
SELECT
    D.WEEK_START,
    COUNT(*) AS WORK_DAYS,
    COUNT_IF(D.IS_EID) AS EID_DAYS,
    COUNT_IF(D.IS_RAMADAN) AS RAMADAN_DAYS,
    COALESCE(SUM(P.PROPERTIES), 0) AS PROPERTIES,
    COALESCE(SUM(P.PAID_QAR), 0) AS PAID_QAR,
    CASE
        WHEN COALESCE(SUM(P.PROPERTIES), 0) > 0 THEN 'published'
        WHEN COUNT_IF(D.IS_EID) > 0 THEN 'closed for Eid'
        ELSE 'missing from the file'
    END AS STATUS
FROM DAYS AS D
LEFT JOIN PER_DAY AS P ON P.REGISTERED_ON = D.DAY
GROUP BY D.WEEK_START;
