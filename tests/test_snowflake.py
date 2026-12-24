"""What can be known about the Snowflake side without an account."""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from week.paths import ROOT, SITE_PUBLIC, SQL
from week.warehouse import split

SCRIPTS = sorted((ROOT / "snowflake").glob("*.sql"))
TOO_NEW = {"6_ask_in_words.sql"}  # CREATE SEMANTIC VIEW is not in the grammar of sqlfluff yet; written from the documentation


@pytest.mark.parametrize("script", [p for p in SCRIPTS if p.name not in TOO_NEW] + sorted(SQL.glob("*.sql")), ids=lambda p: p.name)
def test_every_script_is_snowflake_sql(script: Path):
    pytest.importorskip("sqlfluff")
    done = subprocess.run([Path(sys.executable).with_name("sqlfluff"), "parse", "--dialect", "snowflake", script], capture_output=True, text=True)
    assert done.returncode == 0 and "unparsable" not in done.stdout, done.stdout[-800:]


def test_no_password_and_no_account_name_in_the_scripts():
    for script in SCRIPTS:
        text = script.read_text()
        assert "PASSWORD =" not in text.upper()
        assert not re.search(r"\w+\.snowflakecomputing\.com", text)


def test_the_model_in_sql_gives_the_list_of_the_model_in_python(warehouse):
    """3_score.sql scores with one line of arithmetic. The list must be the one that scikit-learn made."""
    view = next(s for s in split((ROOT / "snowflake" / "3_score.sql").read_text()) if s.startswith("CREATE OR REPLACE VIEW"))
    warehouse.run(view)
    in_sql = warehouse.frame("SELECT * FROM MART.CALL_LIST ORDER BY CALL_NO")
    in_python = pd.DataFrame(json.loads((SITE_PUBLIC / "calls.json").read_text())["2011-09-04"])
    assert in_sql["customer_id"].astype(int).tolist() == in_python["customer_id"].tolist()
    np.testing.assert_allclose(in_sql["chance"], in_python["chance"], rtol=2e-3)


def test_snowpark_learns_the_same_eight_numbers(warehouse):
    """Snowpark's local testing mode runs the procedure without an account."""
    snowpark = pytest.importorskip("snowflake.snowpark")
    sys.path.insert(0, str(ROOT / "snowflake"))
    from refit_in_snowpark import refit

    session = snowpark.Session.builder.config("local_testing", True).create()
    try:
        features = warehouse.frame("SELECT * FROM MART.SUNDAY_FEATURES")
        daily = warehouse.frame("SELECT DAY, SUM(NET_SALES) AS SALES FROM CLEAN.CUSTOMER_DAYS GROUP BY DAY ORDER BY DAY")
        features.columns, daily.columns = ([c.upper() for c in f.columns] for f in (features, daily))
        for frame, day in ((features, "SUNDAY"), (features, "LAST_ORDER"), (daily, "DAY")):
            frame[day] = pd.to_datetime(frame[day]).dt.strftime("%Y-%m-%d")
        session.create_dataframe(features).write.save_as_table("MART.SUNDAY_FEATURES")
        # local testing knows no GROUP BY in session.sql, so the daily totals are handed over ready-made
        real = session.sql
        session.sql = lambda query: session.create_dataframe(daily) if "CUSTOMER_DAYS" in query else real(query)
        assert refit(session, "2011-09-04").startswith("Learned from")
        learned = session.table("MART.SUNDAY_MODEL").to_pandas().set_index("INPUT")["WEIGHT"]
    finally:
        session.close()
    stored = warehouse.frame("SELECT INPUT, WEIGHT FROM MART.SUNDAY_MODEL").set_index("input")["weight"]
    np.testing.assert_allclose(learned.reindex(stored.index).astype(float), stored.astype(float), rtol=1e-6)
