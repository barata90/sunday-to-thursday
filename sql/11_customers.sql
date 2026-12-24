-- Two years of invoices from a wholesaler of gifts. Every line is kept with the reason why it is, or is not, used.

CREATE OR REPLACE TABLE CLEAN.ORDER_LINES AS
WITH FIRST_SHEET AS (
    SELECT DISTINCT INVOICE FROM RAW.ORDER_LINES WHERE SHEET = 'Year 2009-2010'
)
SELECT
    L.INVOICE,
    L.STOCK_CODE,
    L.DESCRIPTION,
    L.QUANTITY,
    L.INVOICED_AT,
    L.INVOICED_AT::DATE AS DAY,
    L.UNIT_PRICE,
    L.QUANTITY * L.UNIT_PRICE AS NET_SALES,
    L.CUSTOMER_ID,
    L.COUNTRY,
    STARTSWITH(L.INVOICE, 'C') AS IS_RETURN,
    CASE
        -- The workbook holds 1 to 9 December 2010 on both sheets.
        WHEN L.SHEET = 'Year 2010-2011' AND F.INVOICE IS NOT NULL THEN 'second copy of 1 to 9 December 2010'
        WHEN L.UNIT_PRICE <= 0 THEN 'price of zero or less'
        WHEN UPPER(L.STOCK_CODE) IN ('POST', 'DOT', 'C2', 'M', 'D', 'S', 'B', 'BANK CHARGES', 'ADJUST', 'ADJUST2', 'AMAZONFEE', 'CRUK', 'TEST001', 'TEST002')
            THEN 'postage, fees, discounts and corrections'
        WHEN L.CUSTOMER_ID IS NULL THEN 'no customer number'
    END AS LEFT_OUT_BECAUSE
FROM RAW.ORDER_LINES AS L
LEFT JOIN FIRST_SHEET AS F ON F.INVOICE = L.INVOICE AND L.SHEET = 'Year 2010-2011';

-- What one customer bought, net of returns, on one day. A day counts as an order when something is left after returns.
CREATE OR REPLACE TABLE CLEAN.CUSTOMER_DAYS AS
SELECT
    CUSTOMER_ID,
    DAY,
    MAX(COUNTRY) AS COUNTRY,
    ROUND(SUM(NET_SALES), 2) AS NET_SALES,
    ROUND(SUM(NET_SALES), 2) > 0 AS IS_ORDER
FROM CLEAN.ORDER_LINES
WHERE LEFT_OUT_BECAUSE IS NULL
GROUP BY CUSTOMER_ID, DAY;
