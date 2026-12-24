"""One pipeline, two places to run it.

`local` (the default) uses fakesnow, an open-source emulator that runs Snowflake SQL on DuckDB behind the official Snowflake
connector. `snowflake` uses the same connector with a real account. The SQL files and every line of Python stay the same.
"""

import os
import re
from collections.abc import Iterator
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

import fakesnow
import pandas as pd
import snowflake.connector
from snowflake.connector import pandas_tools

from .paths import SQL

DATABASE = "WEEK"
SCHEMAS = ("RAW", "CLEAN", "MART")
FROM_S3 = ("property_deals.csv.gz", "licences.csv.gz")


class Warehouse:
    def __init__(self, connection, target: str):
        self.connection = connection
        self.target = target

    def run(self, statement: str):
        cursor = self.connection.cursor()
        cursor.execute(statement)
        return cursor

    def run_file(self, name: str) -> int:
        """Run one file from sql/, statement by statement, and say how many there were."""
        statements = split(Path(SQL / name).read_text())
        for statement in statements:
            self.run(statement)
        return len(statements)

    def frame(self, query: str) -> pd.DataFrame:
        frame = self.run(query).fetch_pandas_all()
        frame.columns = [c.lower() for c in frame.columns]
        for name in frame.columns:  # the connector returns exact numbers as Decimal
            filled = frame[name].dropna()
            if len(filled) and isinstance(filled.iloc[0], Decimal):
                frame[name] = frame[name].astype(float)
        return frame

    def value(self, query: str):
        return self.run(query).fetchone()[0]

    def copy_in(self, table: str, file: Path, options: str = "") -> int:
        """PUT a file on the stage and COPY it into a table that already exists. Returns the number of rows.

        On AWS the weekly files are already in S3. Then WEEK_S3_STAGE names the external stage and Snowflake reads them from there.
        """
        landing = os.environ.get("WEEK_S3_STAGE") if file.name in FROM_S3 else None
        if not landing:
            landing = "@RAW.LANDING"
            self.run(f"PUT 'file://{file.as_posix()}' {landing} AUTO_COMPRESS = FALSE OVERWRITE = TRUE")
        self.run(
            f"COPY INTO {table} FROM {landing}/{file.name} FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1 "
            f"FIELD_OPTIONALLY_ENCLOSED_BY = '\"' NULL_IF = ('') {options}) FORCE = TRUE"
        )
        return self.value(f"SELECT COUNT(*) FROM {table}")

    def save(self, table: str, frame: pd.DataFrame) -> None:
        """Write a result that Python worked out back into the warehouse, so SQL and the reports can use it."""
        schema, name = table.split(".")
        out = frame.copy()
        out.columns = [c.upper() for c in out.columns]
        pandas_tools.write_pandas(self.connection, out, name, schema=schema, database=DATABASE, auto_create_table=True, overwrite=True)


def split(script: str) -> list[str]:
    """Cut a script into statements. Comments go first, so a semicolon inside a comment does no harm."""
    without_comments = re.sub(r"--[^\n]*", "", script)
    return [s.strip() for s in without_comments.split(";") if s.strip()]


@contextmanager
def connect(target: str | None = None) -> Iterator[Warehouse]:
    target = target or os.environ.get("WEEK_TARGET", "local")
    if target == "local":
        with fakesnow.patch():
            yield prepare(Warehouse(snowflake.connector.connect(), target))
    elif target == "snowflake":
        connection = snowflake.connector.connect(
            account=os.environ["SNOWFLAKE_ACCOUNT"],
            user=os.environ["SNOWFLAKE_USER"],
            private_key_file=os.environ["SNOWFLAKE_PRIVATE_KEY_FILE"],
            role=os.environ.get("SNOWFLAKE_ROLE", "WEEK_BUILDER"),
            warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE", "WEEK_XS"),
        )
        try:
            yield prepare(Warehouse(connection, target))
        finally:
            connection.close()
    else:
        raise ValueError(f"Unknown target {target!r}: use local or snowflake")


def prepare(warehouse: Warehouse) -> Warehouse:
    warehouse.run(f"CREATE DATABASE IF NOT EXISTS {DATABASE}")
    warehouse.run(f"USE DATABASE {DATABASE}")
    for schema in SCHEMAS:
        warehouse.run(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    warehouse.run("USE SCHEMA CLEAN")
    warehouse.run("CREATE STAGE IF NOT EXISTS RAW.LANDING")
    return warehouse
