"""One set of queries, five engines.

Every published number is a query in the SQL of Snowflake (sql/claims.sql). Here each of them is translated, run on four other
engines, and compared with the published value. What does not translate is named, not hidden.

    python warehouses/everywhere.py              # all engines that are installed
    python warehouses/everywhere.py postgres     # one of them
"""

import json
import logging
import os
import sys
import tempfile
import time
from collections.abc import Callable
from datetime import date, datetime
from decimal import Decimal

import duckdb
import pyarrow.parquet as pq
import sqlglot
from sqlglot import exp

from week.claims import FORMATS, claims
from week.paths import PARQUET, SITE_DATA

logging.getLogger("sqlglot").setLevel(logging.ERROR)


def tables() -> dict[str, object]:
    return {p.stem: pq.read_table(p) for p in sorted(PARQUET.glob("*.parquet"))}


# ---- Each engine gives back a function that runs one query and returns the one value in its answer.


def on_duckdb() -> tuple[str, str, Callable[[str], object]]:
    con = duckdb.connect()
    con.execute("CREATE SCHEMA clean; CREATE SCHEMA mart")
    for name in tables():
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM read_parquet('{PARQUET / f'{name}.parquet'}')")
    return "duckdb", f"DuckDB {duckdb.__version__}", lambda q: con.execute(q).fetchone()[0]


def on_postgres() -> tuple[str, str, Callable[[str], object]]:
    import psycopg

    con = psycopg.connect(os.environ.get("POSTGRES_URL", "postgresql://postgres@127.0.0.1:5432/postgres"), autocommit=True)
    con.execute("DROP SCHEMA IF EXISTS clean CASCADE; DROP SCHEMA IF EXISTS mart CASCADE; CREATE SCHEMA clean; CREATE SCHEMA mart")
    kinds = {"int64": "bigint", "int32": "integer", "double": "double precision", "bool": "boolean", "date32[day]": "date"}
    for name, table in tables().items():
        columns = ", ".join(f'"{f.name}" {kinds.get(str(f.type), "text")}' for f in table.schema)
        con.execute(f"CREATE TABLE {name} ({columns})")
        with con.cursor().copy(f"COPY {name} FROM STDIN") as copy:
            for row in zip(*(column.to_pylist() for column in table.columns), strict=True):
                copy.write_row(row)
    version = con.execute("SHOW server_version").fetchone()[0].split()[0]
    return "postgres", f"PostgreSQL {version}", lambda q: con.execute(q).fetchone()[0]


def on_spark() -> tuple[str, str, Callable[[str], object]]:
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.master("local[2]").appName("week").config("spark.ui.enabled", "false").config("spark.sql.shuffle.partitions", "2").getOrCreate()
    )
    spark.sparkContext.setLogLevel("OFF")
    folder = tempfile.mkdtemp(prefix="week-spark-")
    for schema in ("clean", "mart"):
        spark.sql(f"CREATE DATABASE {schema} LOCATION '{folder}/{schema}'")
    for name in tables():
        spark.read.parquet(str(PARQUET / f"{name}.parquet")).write.mode("overwrite").saveAsTable(name)
    return "databricks", f"Apache Spark {spark.version}", lambda q: spark.sql(q).collect()[0][0]


def on_bigquery() -> tuple[str, str, Callable[[str], object]]:
    from google.api_core.client_options import ClientOptions
    from google.auth.credentials import AnonymousCredentials
    from google.cloud import bigquery

    client = bigquery.Client(
        "week", client_options=ClientOptions(api_endpoint=os.environ.get("BIGQUERY_URL", "http://127.0.0.1:9050")), credentials=AnonymousCredentials()
    )
    kinds = {"int64": "INT64", "int32": "INT64", "double": "FLOAT64", "bool": "BOOL", "date32[day]": "DATE"}
    for schema in ("clean", "mart"):
        client.create_dataset(schema, exists_ok=True)
    for name, table in tables().items():
        fields = [bigquery.SchemaField(f.name, kinds.get(str(f.type), "STRING")) for f in table.schema]
        client.delete_table(f"week.{name}", not_found_ok=True)
        made = client.create_table(bigquery.Table(f"week.{name}", schema=fields))
        rows = [{k: v.isoformat() if isinstance(v, date) else v for k, v in row.items()} for row in table.to_pylist()]
        for start in range(0, len(rows), 5000):
            wrong = client.insert_rows_json(made, rows[start : start + 5000])
            if wrong:
                raise RuntimeError(wrong[:1])
    return "bigquery", "BigQuery emulator", lambda q: next(iter(client.query(q, timeout=60, retry=None).result(timeout=60, retry=None)))[0]


ENGINES = {"duckdb": on_duckdb, "postgres": on_postgres, "spark": on_spark, "bigquery": on_bigquery}


def translate(sql: str, dialect: str) -> str:
    """sqlglot does the work. BigQuery needs two things more: it minds the case of table names, and it has no exact median."""
    tree = sqlglot.parse_one(sql, read="snowflake")
    if dialect == "bigquery":
        for node in list(tree.find_all(exp.Median)):
            sorted_values = f"ARRAY_AGG({node.this.sql('bigquery')} IGNORE NULLS ORDER BY {node.this.sql('bigquery')})"
            count = f"COUNT({node.this.sql('bigquery')})"
            node.replace(sqlglot.parse_one(f"(({sorted_values}[OFFSET(DIV({count} - 1, 2))] + {sorted_values}[OFFSET(DIV({count}, 2))]) / 2)", read="bigquery"))
        for table in tree.find_all(exp.Table):
            for part in ("this", "db"):
                name = table.args.get(part)
                if isinstance(name, exp.Identifier):
                    name.set("this", name.name.lower())
    return tree.sql(dialect=dialect, pretty=True)


def shown(value, form: str) -> str:
    if isinstance(value, datetime):
        value = value.date()
    return FORMATS[form](value if isinstance(value, date) else float(value) if isinstance(value, Decimal | int | float) else value)


EXAMPLE = "land_2026_on_2024"  # the claim whose five versions are shown on the site


def compare(name: str) -> dict:
    dialect, version, ask = ENGINES[name]()
    published = json.loads((SITE_DATA / "claims.json").read_text())
    same, problems = 0, {}
    started = time.perf_counter()
    for claim in claims():
        try:
            answer = shown(ask(translate(claim.sql, dialect)), claim.form)
            if answer == published[claim.name]["display"]:
                same += 1
            else:
                problems[claim.name] = f"{answer} instead of {published[claim.name]['display']}"
        except Exception as error:  # noqa: BLE001  the point is to list what an engine cannot do
            problems[claim.name] = str(error).strip().splitlines()[0][:160]
    example = next(translate(c.sql, dialect) for c in claims() if c.name == EXAMPLE)
    seconds = round(time.perf_counter() - started, 1)
    return {"engine": version, "dialect": dialect, "same": same, "asked": len(published), "seconds": seconds, "problems": problems, "example": example}


def main(wanted: list[str]) -> int:
    file = SITE_DATA / "warehouses.json"
    known = json.loads(file.read_text()) if file.exists() else {}
    for name in wanted or ENGINES:
        result = compare(name)
        known[name] = result
        print(f"{result['engine']:<22} {result['same']} of {result['asked']} the same, {result['seconds']} s")
        for claim, problem in result["problems"].items():
            print(f"    {claim}: {problem}")
        file.write_text(json.dumps(known, indent=1, ensure_ascii=False) + "\n")
    return 0 if all(r["same"] == r["asked"] for r in known.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
