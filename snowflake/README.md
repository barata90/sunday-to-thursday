# Snowflake

Everything the week needs in a Snowflake account. Nothing here has run on a paid account yet. The models and all 92 published queries run in every test through the official Snowflake connector against [fakesnow](https://github.com/tekumara/fakesnow), an emulator, and the scripts in this folder are checked by a parser for Snowflake's SQL.

## Try it on a free trial

A trial account at [signup.snowflake.com](https://signup.snowflake.com) is enough. It takes about a quarter of an hour.

1. Run [`1_account.sql`](1_account.sql) as `ACCOUNTADMIN`. It creates one small warehouse that stops after a minute, a budget of five credits a month, one database, and two roles: one that writes and one that reads. The comment in the file shows how to make the key pair.
2. Tell the pipeline where to go:

   ```bash
   export WEEK_TARGET=snowflake
   export SNOWFLAKE_ACCOUNT=<your account> SNOWFLAKE_USER=WEEK_PIPELINE SNOWFLAKE_PRIVATE_KEY_FILE=week.p8
   python -m week build      # loads five sources, builds the tables, runs the models
   python -m week check      # runs the 92 published queries and compares the answers
   ```

3. If the check says that all numbers agree, the same SQL gives the same answers on the real thing.

## What each file shows

| File | What it does |
| --- | --- |
| [`1_account.sql`](1_account.sql) | Warehouse, budget, roles with as few rights as possible, a user with a key and no password |
| [`2_s3.sql`](2_s3.sql) | Lets Snowflake read the landing folder in S3 through a role, without any key |
| [`3_score.sql`](3_score.sql) | The call list as one view. The whole model is in the query, so it needs no server and no Python |
| [`4_publish_safely.sql`](4_publish_safely.sql) | Build in a clone, check, then swap. Readers see last week or this week, never half of each |
| [`5_watch.sql`](5_watch.sql) | Quality checks that Snowflake runs by itself, and the cost of each week |
| [`6_ask_in_words.sql`](6_ask_in_words.sql) | A semantic view, so that people can ask questions in English and get the agreed definitions |
| [`refit_in_snowpark.py`](refit_in_snowpark.py) | Fits the model again inside Snowflake |

The view in `3_score.sql` and the workbook, the site and Python all give the same list for 4 September 2011. The tests compare them.
