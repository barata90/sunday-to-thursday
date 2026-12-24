"""Reads bi/kpis.yaml and writes each key figure in the language of the tool that needs it."""

import ast
import functools
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

CATALOGUE = Path(__file__).with_name("kpis.yaml")
AGGREGATES = ("sum", "average", "median", "maximum", "count")


@dataclass(frozen=True)
class Table:
    name: str
    warehouse: str
    about: str
    columns: dict[str, str]
    labels: dict[str, dict[str, str]]


@dataclass(frozen=True)
class Rows:
    """Which rows count: a column with one of these values, or with anything but them, or a date in a year."""

    column: str
    values: tuple[str, ...] = ()
    keep: bool = True
    year: int | None = None


@dataclass(frozen=True)
class Part:
    aggregate: str
    columns: tuple[str, ...]
    rows: tuple[Rows, ...]


@dataclass(frozen=True)
class Kpi:
    id: str
    name: str
    team: str
    table: Table
    parts: dict[str, Part]
    value: str
    format: str
    better: str
    about: str
    decision: str
    per: int


def _rows(raw: dict, keep: bool) -> list[Rows]:
    out = []
    for column, value in raw.items():
        if isinstance(value, dict):
            out.append(Rows(column, year=value["year"]))
        else:
            out.append(Rows(column, tuple(value) if isinstance(value, list) else (value,), keep))
    return out


def _part(raw: dict) -> Part:
    (aggregate,) = [k for k in raw if k in AGGREGATES]
    columns = raw[aggregate]
    return Part(
        aggregate, tuple(columns) if isinstance(columns, list) else (columns,), tuple(_rows(raw.get("when", {}), True) + _rows(raw.get("unless", {}), False))
    )


@functools.cache
def catalogue() -> tuple[dict[str, Table], dict[str, Kpi]]:
    raw = yaml.safe_load(CATALOGUE.read_text())
    tables = {name: Table(name, t["warehouse"], t["about"], t["columns"], t.get("labels", {})) for name, t in raw["tables"].items()}
    kpis = {}
    for k in raw["kpis"]:
        parts = {name: _part(p) for name, p in k["parts"].items()}
        kpi = Kpi(
            k["id"], k["name"], k["team"], tables[k["table"]], parts, str(k["value"]), k["format"], k["better"], k["about"], k["decision"], k.get("per", 1)
        )
        for part in parts.values():
            for column in (*part.columns, *(r.column for r in part.rows)):
                if column not in kpi.table.columns:
                    raise ValueError(f"{kpi.id}: {kpi.table.name} has no column {column!r}")
        kpis[kpi.id] = kpi
    return tables, kpis


# ---------------------------------------------------------------- the arithmetic


def arithmetic(kpi: Kpi, part, *, divide=None, safe="{}", exp="EXP({})") -> str:
    """The value of a key figure as text.

    `part` writes one part. `divide` is a function that divides two texts, for languages that have one. Otherwise a slash is
    used, and `safe` wraps a divisor that could be zero.
    """

    def write(node: ast.expr, strength: int = 0) -> str:
        match node:
            case ast.Constant(value=int() | float() as number):
                return f"{number}"
            case ast.Name(id=name):
                return part(kpi.parts[name])
            case ast.Call(func=ast.Name(id="exp"), args=[inner]):
                return exp.format(write(inner))
            case ast.BinOp(left=left, op=ast.Div(), right=right):
                if divide:
                    return divide(write(left), write(right))
                known = all(isinstance(n, ast.Constant) for n in ast.walk(right) if isinstance(n, ast.expr) and not isinstance(n, ast.BinOp))
                below = write(right, 3) if known else safe.format(write(right, 0 if safe != "{}" else 3))
                text = f"{write(left, 2)} / {below}"
                return f"({text})" if strength > 2 else text
            case ast.BinOp(left=left, op=op, right=right):
                sign, own = {ast.Add: ("+", 1), ast.Sub: ("-", 1), ast.Mult: ("*", 2)}[type(op)]
                text = f"{write(left, own)} {sign} {write(right, own + 1)}"
                return f"({text})" if own < strength else text
        raise ValueError(f"{kpi.id}: cannot write {ast.unparse(node)}")

    return write(ast.parse(kpi.value, mode="eval").body)


# ---------------------------------------------------------------- SQL and LookML


def _quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _sql_part(kpi: Kpi, column):
    def rows(r: Rows) -> str:
        if r.year:
            return f"YEAR({column(r.column)}) = {r.year}"
        values = [_quote(kpi.table.labels.get(r.column, {}).get(v, v)) for v in r.values]
        if len(values) == 1:
            return f"{column(r.column)} {'=' if r.keep else '<>'} {values[0]}"
        return f"{column(r.column)} {'IN' if r.keep else 'NOT IN'} ({', '.join(values)})"

    def part(p: Part) -> str:
        value = " * ".join(column(c) for c in p.columns)
        if p.rows:
            value = f"CASE WHEN {' AND '.join(rows(r) for r in p.rows)} THEN {value} END"
        return f"{ {'sum': 'SUM', 'average': 'AVG', 'median': 'MEDIAN', 'maximum': 'MAX', 'count': 'COUNT'}[p.aggregate] }({value})"

    return part


def sql(kpi: Kpi) -> str:
    """The query on the warehouse, in Snowflake's SQL."""
    inner = _sql_part(kpi, lambda c: kpi.table.columns[c])
    return f"SELECT {arithmetic(kpi, inner, safe='NULLIF({}, 0)')} FROM {kpi.table.warehouse}"


def snake(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower().replace("'", "")).strip("_")


def lookml(kpi: Kpi) -> str:
    """The sql: of a LookML measure. Columns are written as references to the dimensions of the view."""
    inner = _sql_part(kpi, lambda c: "${" + snake(c) + "}")
    return arithmetic(kpi, inner, safe="NULLIF({}, 0)")


# ---------------------------------------------------------------- DAX, for Power BI and NusaBI


def _dax_table(name: str) -> str:
    return name if re.fullmatch(r"[A-Za-z]+", name) else f"'{name}'"


def dax(kpi: Kpi) -> str:
    table = _dax_table(kpi.table.name)

    def rows(r: Rows) -> str:
        if r.year:
            return f"Calendar[Year] = {r.year}"
        tests = [f'{table}[{r.column}] {"=" if r.keep else "<>"} "{v}"' for v in r.values]
        return tests[0] if len(tests) == 1 else f"FILTER({table}, {(' || ' if r.keep else ' && ').join(tests)})"

    def part(p: Part) -> str:
        if len(p.columns) > 1:
            value = f"{ {'sum': 'SUMX', 'average': 'AVERAGEX'}[p.aggregate] }({table}, {' * '.join(f'{table}[{c}]' for c in p.columns)})"
        else:
            value = f"{ {'sum': 'SUM', 'average': 'AVERAGE', 'median': 'MEDIAN', 'maximum': 'MAX', 'count': 'COUNTA'}[p.aggregate] }({table}[{p.columns[0]}])"
        return f"CALCULATE({value}, {', '.join(rows(r) for r in p.rows)})" if p.rows else value

    return arithmetic(kpi, part, divide="DIVIDE({}, {})".format, exp="POWER(2.718281828459045, {})")


# ---------------------------------------------------------------- Tableau


def tableau(kpi: Kpi) -> str:
    def rows(r: Rows) -> str:
        if r.year:
            return f"YEAR([{r.column}]) = {r.year}"
        tests = [f'[{r.column}] {"=" if r.keep else "<>"} "{v}"' for v in r.values]
        return tests[0] if len(tests) == 1 else f"({(' OR ' if r.keep else ' AND ').join(tests)})"

    def part(p: Part) -> str:
        value = " * ".join(f"[{c}]" for c in p.columns)
        if p.rows:
            value = f"IF {' AND '.join(rows(r) for r in p.rows)} THEN {value} END"
        return f"{ {'sum': 'SUM', 'average': 'AVG', 'median': 'MEDIAN', 'maximum': 'MAX', 'count': 'COUNT'}[p.aggregate] }({value})"

    return arithmetic(kpi, part)
