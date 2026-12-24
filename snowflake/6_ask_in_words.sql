-- A semantic view tells Cortex Analyst what the columns mean, so that a manager can ask in plain words and get the right total.
-- The rule about the two totals is written into it. That is the mistake a language model would make first.

USE ROLE WEEK_BUILDER;
USE WAREHOUSE WEEK_XS;
USE DATABASE WEEK;

CREATE OR REPLACE SEMANTIC VIEW MART.PROPERTY_MARKET
    TABLES (
        DEALS AS CLEAN.DEALS
            COMMENT = 'One row for every property in every registered sale since July 2020'
    )
    FACTS (
        DEALS.PAID AS PAID_QAR,
        DEALS.WHOLE AS WHOLE_QAR
    )
    DIMENSIONS (
        DEALS.REGISTERED_ON AS REGISTERED_ON WITH SYNONYMS = ('date', 'sale date'),
        DEALS.MONTH AS DATE_TRUNC('MONTH', REGISTERED_ON),
        DEALS.MUNICIPALITY AS MUNICIPALITY WITH SYNONYMS = ('city', 'area', 'baladiya'),
        DEALS.DISTRICT AS DISTRICT WITH SYNONYMS = ('neighbourhood', 'zone'),
        DEALS.KIND AS KIND WITH SYNONYMS = ('type', 'property type')
            COMMENT = 'Land, House or Building. Use this and not LABEL: the ministry renamed villas to House in 2025.'
    )
    METRICS (
        DEALS.PROPERTIES AS COUNT(CONTRACT_ID),
        DEALS.MONEY_PAID AS SUM(DEALS.PAID)
            WITH SYNONYMS = ('turnover', 'volume', 'value of sales', 'trading value')
            COMMENT = 'What buyers paid. This is the number of the monthly bulletin. Use it unless somebody asks for the weekly release.',
        DEALS.WHOLE_VALUE AS SUM(DEALS.WHOLE)
            COMMENT = 'Counts the whole property even when only a share was sold. This is the number of the weekly release.',
        DEALS.MIDDLE_PRICE AS MEDIAN(QAR_PER_M2)
            WITH SYNONYMS = ('price per square metre')
            COMMENT = 'Compare it inside one district only. Across districts it shows what was sold, not what became dearer.'
    )
    COMMENT = 'Property sales registered by the Ministry of Justice of Qatar'
    AI_SQL_GENERATION 'When somebody asks how much was traded, answer with MONEY_PAID and say that it counts what buyers paid. Weeks without sales outside Eid are missing from the open file, so warn before adding up a period that contains one.';

GRANT SELECT ON SEMANTIC VIEW MART.PROPERTY_MARKET TO ROLE WEEK_READER;

SELECT * FROM SEMANTIC_VIEW(MART.PROPERTY_MARKET METRICS DEALS.MONEY_PAID, DEALS.WHOLE_VALUE DIMENSIONS DEALS.MONTH) ORDER BY MONTH DESC LIMIT 12;
