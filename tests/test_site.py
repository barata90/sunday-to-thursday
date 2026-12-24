"""The site works out prices, call lists and sample sizes in TypeScript. Here the same questions go to Python and to TypeScript."""

import json
import re
import shutil
import subprocess

import duckdb
import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

from week.monday import sample_size
from week.paths import ROOT, SITE_DATA, SITE_PUBLIC
from week.stats import welch
from week.tuesday import Comparables, Settings

SITE = ROOT / "site"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node.js is not installed")


def typescript(code: str, given) -> object:
    """Runs a few lines against the source files of the site. `given` arrives as `input`, the last line prints the answer."""
    script = f"import {{ readFileSync }} from 'node:fs'; const input = JSON.parse(readFileSync(0, 'utf8'));\n{code}"
    command = ["node", "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", script]
    done = subprocess.run(command, input=json.dumps(given), capture_output=True, text=True, cwd=SITE)
    assert done.returncode == 0, done.stderr[-1500:]
    return json.loads(done.stdout)


def test_both_versions_give_the_same_price_for_300_sales(warehouse):
    c = Comparables(warehouse.frame("SELECT * FROM CLEAN.PRICES ORDER BY REGISTERED_ON, PRICE_ID"))
    kinds = {k["kind"]: k for k in json.loads((SITE_DATA / "tuesday.json").read_text())["kinds"]}
    cases, expected = [], []
    for i in np.random.default_rng(6).permutation(np.flatnonzero(c.day > 2000)):
        kind = kinds[c.kind[i]]
        settings = Settings(kind["look_back"], kind["size"], kind["memory"], kind["likeness"])
        rows = c.earlier(i, settings.look_back)
        if not len(rows):
            continue  # too few earlier sales nearby, so neither version names a price
        deals = [[float(c.day[r]), float(np.exp(c.area[r])), float(np.exp(c.price[r]))] for r in rows]
        cases.append({"deals": deals, "kind": kind, "area": float(np.exp(c.area[i])), "today": float(c.day[i])})
        expected.append(float(np.exp(c.estimate(i, settings))))
        if len(cases) == 300:
            break
    code = "import { fairPrice } from './src/lib/price.ts'; console.log(JSON.stringify(input.map((c) => fairPrice(c.deals, c.kind, c.area, c.today).perM2)));"
    assert typescript(code, cases) == pytest.approx(expected, rel=1e-9)


def test_the_tool_for_your_own_orders_gives_the_list_of_the_pipeline(warehouse):
    """The page builds one query for any file with a customer, a day and an amount. On the wholesaler's orders it must find the same fifty."""
    sunday = json.loads((SITE_DATA / "sunday.json").read_text())
    code = """import { lateList } from './src/lib/orders.ts';
    console.log(JSON.stringify(lateList('SELECT customer_id AS customer, day, net_sales AS amount FROM customer_days', input.weights, input.season, input.day)));"""
    query = typescript(code, {"weights": sunday["weights"], "season": sunday["season_today"], "day": sunday["last_sunday"]})
    con = duckdb.connect()
    frame = warehouse.frame("SELECT * FROM CLEAN.CUSTOMER_DAYS")
    frame["day"] = pd.to_datetime(frame["day"]).dt.date
    con.register("customer_days", pa.Table.from_pandas(frame, preserve_index=False))
    found = con.execute(query).df()
    pipeline = pd.DataFrame(json.loads((SITE_PUBLIC / "calls.json").read_text())[sunday["last_sunday"]])
    assert found["customer"].astype(int).tolist() == pipeline["customer_id"].tolist()
    assert found["chance"].tolist() == pytest.approx(pipeline["chance"].tolist(), abs=1e-4)


def test_both_versions_plan_the_same_size():
    pairs = [(0.48, -0.10), (0.10, 0.02), (0.03, 0.003), (0.5, 0.05)]
    code = "import { peopleNeeded } from './src/lib/test.ts'; console.log(JSON.stringify(input.map(([rate, change]) => peopleNeeded(rate, change))));"
    assert typescript(code, pairs) == pytest.approx([sample_size(*p) for p in pairs], abs=1)


def test_the_test_reader_agrees_with_welch():
    """Two ways to read the same shares. With thousands of people they have to agree to the third digit."""
    a, b = np.repeat([1.0, 0.0], [530, 9470]), np.repeat([1.0, 0.0], [610, 9390])
    code = "import { read } from './src/lib/test.ts'; console.log(JSON.stringify(read({ people: 10000, buyers: 530 }, { people: 10000, buyers: 610 })));"
    page, ours = typescript(code, None), welch(b, a)
    assert (page["change"], page["low"], page["high"]) == pytest.approx((ours.value, ours.low, ours.high), rel=2e-3)
    assert page["p"] == pytest.approx(ours.p, rel=0.02)


# ---- links and promises


SOURCE = [p for p in (SITE / "src").rglob("*.tsx")]


def test_every_file_that_a_page_points_to_exists():
    folders = "sql|week|docs|aws|snowflake|bi|excel|notebooks|nusabi|tests|warehouses|data"
    missing = {f"{page.name}: {path}" for page in SOURCE for path in re.findall(rf"'((?:{folders})/[^']*)'", page.read_text()) if not (ROOT / path).exists()}
    assert not missing


def test_every_anchor_that_a_page_points_to_exists():
    pages = {p.parent.name: p.read_text() for p in SOURCE if p.name == "page.tsx"}
    for source in SOURCE:
        for page, anchor in re.findall(r'(?:href="|href: \'|\')/([a-z-]+)#([a-z-]+)', source.read_text()):
            assert f'id="{anchor}"' in pages[page], f"{source.name} points to /{page}#{anchor}"


def test_the_job_ad_is_answered_completely():
    text = (SITE / "src" / "lib" / "job-ad.tsx").read_text()
    counts = {}
    for name, body in re.findall(r"export const (\w+): Line\[\] = \[\n(.*?)\n\];", text, re.S):
        counts[name] = len(re.findall(r"^  \[", body, re.M))
    assert counts == {"DUTIES": 16, "REQUIRED": 12, "PREFERRED": 11, "SKILLS": 10}
