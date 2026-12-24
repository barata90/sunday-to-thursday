"""The published numbers, worked out twice: on the emulator of Snowflake and in the engine of the browser."""

import gzip
import io
import json
import os
import subprocess
import sys
from datetime import date

import duckdb
import pyarrow as pa
import pytest

from week.claims import differences
from week.paths import ROOT, SITE_DATA, SITE_PUBLIC

CLAIMS = json.loads((SITE_DATA / "claims.json").read_text())


@pytest.fixture(scope="module")
def browser() -> duckdb.DuckDBPyConnection:
    """The files that the site serves, in the engine that runs in the page."""
    con = duckdb.connect()
    for file in SITE_PUBLIC.glob("*.arrow.gz"):
        schema, table = file.name.removesuffix(".arrow.gz").split(".")
        con.register("incoming", pa.ipc.open_stream(io.BytesIO(gzip.decompress(file.read_bytes()))).read_all())
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        con.execute(f"CREATE TABLE {schema}.{table} AS SELECT * FROM incoming")
        con.unregister("incoming")
    return con


def test_the_warehouse_gives_every_published_number(warehouse):
    assert differences(warehouse, CLAIMS) == []


@pytest.mark.parametrize("name", CLAIMS)
def test_the_browser_gives_the_same_number(browser, name):
    claim = CLAIMS[name]
    (answer,) = browser.execute(claim["duckdb"]).fetchone()
    if claim["form"] == "date":
        assert answer == date.fromisoformat(claim["value"])
    else:
        assert float(answer) == pytest.approx(claim["value"], rel=1e-6)


def test_no_row_disappears(warehouse, results):
    """Used rows and the rows left out for a reason add up to the file."""
    lines = {}
    for row in results["ledger"]:
        lines[row["source"]] = lines.get(row["source"], 0) + row["lines"]
    assert lines == {"orders": results["rows"]["ORDER_LINES"], "property": results["rows"]["PROPERTY_DEALS"]}


def test_nobody_pays_more_than_the_whole_value(warehouse):
    assert warehouse.value("SELECT COUNT(*) FROM CLEAN.DEALS WHERE PAID_QAR > WHOLE_QAR * 1.001") == 0


def test_the_money_fits_the_shares(warehouse):
    """Whoever buys 600 of 2,400 shares pays a quarter of the value. In fewer than one of a thousand rows the register disagrees with itself."""
    rows = warehouse.value("SELECT COUNT(*) FROM CLEAN.DEALS WHERE SHARES > 0")
    odd = warehouse.value("SELECT COUNT(*) FROM CLEAN.DEALS WHERE SHARES > 0 AND ABS(PAID_QAR / WHOLE_QAR - SHARES / 2400) > 0.005")
    assert rows > 24_000
    assert odd < rows / 1000


def test_every_silent_week_has_one_explanation(warehouse):
    weeks = warehouse.frame("SELECT STATUS, COUNT(*) AS WEEKS, SUM(PROPERTIES) AS PROPERTIES FROM CLEAN.REGISTER_WEEKS GROUP BY STATUS").set_index("status")
    assert set(weeks.index) == {"published", "closed for Eid", "missing from the file"}
    assert weeks.loc[["closed for Eid", "missing from the file"], "properties"].sum() == 0


def test_the_open_file_agrees_with_the_ministry_to_the_riyal(warehouse):
    months = warehouse.frame("SELECT * FROM MART.RECONCILIATION WHERE KIND = 'month' AND IS_EXACT")
    whole = months[months["file_deals"] == months["official_deals"]]
    assert len(whole) >= 2
    assert (whole["paid_qar"].round() == whole["official_qar"]).all()


@pytest.mark.slow
def test_another_processor_gives_the_same_numbers():
    """Processors disagree about the last digit of a logarithm. Once that was enough to move a published number by a pound."""
    code = "import sys; from week.claims import check; sys.exit(check('local'))"
    other = {"NPY_DISABLE_CPU_FEATURES": "X86_V4 AVX512_SPR AVX512_ICL AVX512_CLX AVX512_SKX AVX512F AVX512CD", "OPENBLAS_CORETYPE": "Haswell"}
    done = subprocess.run([sys.executable, "-W", "ignore", "-c", code], env=os.environ | other, capture_output=True, text=True, cwd=ROOT)
    assert done.returncode == 0, done.stdout + done.stderr[-1500:]
    assert f"All {len(CLAIMS)} published numbers match." in done.stdout
