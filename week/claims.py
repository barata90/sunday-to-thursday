"""Every published number has a query. This module runs them, formats them, and compares them with what is published."""

import json
import re
from dataclasses import dataclass
from datetime import date

import sqlglot

from .paths import SITE_DATA, SQL
from .warehouse import Warehouse, connect

PUBLISHED = SITE_DATA / "claims.json"
HEADER = re.compile(r"-- name: (\w+) \| (\w+)\n")

FORMATS = {
    "int": lambda v: f"{v:,.0f}",
    "per100": lambda v: f"{100 * v:.0f}",
    "pct": lambda v: f"{100 * v:.0f}%",
    "pct1": lambda v: f"{100 * v:.1f}%",
    "pct_change": lambda v: f"{100 * abs(v):.0f}%",
    "pct_change1": lambda v: f"{100 * abs(v):.1f}%",
    "gbp": lambda v: f"£{v:,.0f}",
    "usd0": lambda v: f"${v:,.0f}",
    "usd2": lambda v: f"${v:,.2f}",
    "qar": lambda v: f"QAR {v:,.0f}",
    "qar_m": lambda v: f"QAR {v / 1e6:,.1f} million".replace(".0 million", " million"),
    "qar_bn": lambda v: f"QAR {v / 1e9:,.1f} billion",
    "date": lambda v: f"{v.day} {v:%B %Y}",
}


@dataclass(frozen=True)
class Claim:
    name: str
    form: str
    sql: str

    @property
    def for_browser(self) -> str:
        """The same query in the dialect of DuckDB, which runs in the browser."""
        return sqlglot.transpile(self.sql, read="snowflake", write="duckdb", pretty=True)[0]


def claims() -> list[Claim]:
    text = (SQL / "claims.sql").read_text()
    parts = HEADER.split(text)[1:]
    found = []
    for name, form, body in zip(parts[::3], parts[1::3], parts[2::3], strict=True):
        found.append(Claim(name, form, re.sub(r"\n-- ==.*", "", body).strip().rstrip(";")))
    if len({c.name for c in found}) != len(found):
        raise ValueError("Two claims share a name")
    return found


def answer(warehouse: Warehouse, claim: Claim) -> float | date:
    value = warehouse.value(claim.sql)
    if value is None:
        raise ValueError(f"{claim.name} has no answer")
    return value if isinstance(value, date) else float(value)


def publish(warehouse: Warehouse) -> dict:
    table = {}
    for claim in claims():
        value = answer(warehouse, claim)
        table[claim.name] = {
            "display": FORMATS[claim.form](value),
            "value": value.isoformat() if isinstance(value, date) else value,
            "form": claim.form,
            "snowflake": claim.sql,
            "duckdb": claim.for_browser,
        }
    PUBLISHED.parent.mkdir(parents=True, exist_ok=True)
    PUBLISHED.write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n")
    return table


def differences(warehouse: Warehouse, published: dict) -> list[str]:
    wrong = []
    for claim in claims():
        value = answer(warehouse, claim)
        shown, now = published[claim.name]["display"], FORMATS[claim.form](value)
        if shown != now:
            wrong.append(f"{claim.name}: published {shown}, worked out {now}")
    return wrong


def check(target: str | None = None) -> int:
    """Build everything again from the source files, then compare. Returns 1 when a published number is wrong."""
    from .build import analyse

    published = json.loads(PUBLISHED.read_text())
    with connect(target) as warehouse:
        analyse(warehouse, say=lambda _: None)
        wrong = differences(warehouse, published)
    print("\n".join(wrong) if wrong else f"All {len(published)} published numbers match.")
    return 1 if wrong else 0
