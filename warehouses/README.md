# One set of queries, five engines

The 92 published numbers are queries in the SQL of Snowflake ([`sql/claims.sql`](../sql/claims.sql)). `everywhere.py` translates each of them, runs it on four other engines, and compares the answer with the published one.

| Engine | Stands for | Same answer |
| --- | --- | --- |
| Snowflake, on the emulator fakesnow | Snowflake | 92 of 92 |
| DuckDB 2.0.1 | The browser on the site | 92 of 92 |
| PostgreSQL 16.16 | PostgreSQL, and close to Amazon Redshift | 92 of 92 |
| Apache Spark 4.3.0 | Databricks | 92 of 92 |
| BigQuery emulator | Google BigQuery | 92 of 92 |

```bash
python -m week build
python -m warehouses.everywhere duckdb spark
docker run -d -p 5432:5432 -e POSTGRES_HOST_AUTH_METHOD=trust postgres:16 && python -m warehouses.everywhere postgres
```

What the translation taught me:

* The queries avoid functions that only one engine knows. `MAX_BY` was replaced by `ORDER BY ... LIMIT 1`, because PostgreSQL does not have it.
* BigQuery has no exact median. The script writes one with sorted arrays, because `APPROX_QUANTILES` gives a slightly different number.
* None of these runs used a paid cloud account. Emulators can differ from the real service in speed, in limits, and in rare corners of the language.
