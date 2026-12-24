-- Build next door, check, then swap. Whoever has a report open sees either last week or this week, never half of each.
-- A clone copies no data, so this costs nothing to speak of.

USE ROLE WEEK_BUILDER;
USE WAREHOUSE WEEK_XS;

CREATE OR REPLACE SCHEMA WEEK.MART_NEXT CLONE WEEK.MART;

-- ... the models write to MART_NEXT and `python -m week check` compares every published number ...

ALTER SCHEMA WEEK.MART_NEXT SWAP WITH WEEK.MART;

-- Something wrong after all? The old schema is one swap away, and Time Travel holds each table for another day:
--   ALTER SCHEMA WEEK.MART_NEXT SWAP WITH WEEK.MART;
--   SELECT * FROM WEEK.MART.MARKET_MONTHS AT(OFFSET => -3600);
DROP SCHEMA IF EXISTS WEEK.MART_NEXT;
