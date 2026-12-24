"""Writes a packaged Tableau workbook: the data as a Hyper extract, the key figures as calculated fields, one dashboard."""

import hashlib
import uuid
import zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd

from .kpis import Kpi, Table, snake, tableau

HERE = Path(__file__).parent / "tableau"
BUILD = "2026.1.0 (20261.26.0305.1010)"
NUMBERS = {
    "whole": "n#,##0;-#,##0",
    "gbp": 'c"£"#,##0;("£"#,##0)',
    "usd": 'c"$"#,##0;("$"#,##0)',
    "qar_billion": 'n"QAR "#,##0.0,,," billion"',
    "percent": "p0%",
    "percent1": "p0.0%",
}
KINDS = {"b": "boolean", "i": "integer", "f": "real", "O": "string"}
MAROON = "#a31f4b"


def data_type(values: pd.Series) -> str:
    kind = KINDS[values.dtype.kind]
    filled = values.dropna()
    return "date" if kind == "string" and len(filled) and isinstance(filled.iloc[0], date) else kind


# ---------------------------------------------------------------- the extract


def write_hyper(path: Path, frames: dict[str, pd.DataFrame]) -> None:
    from tableauhyperapi import NULLABLE, Connection, CreateMode, HyperProcess, Inserter, SqlType, TableDefinition, TableName, Telemetry

    types = {"boolean": SqlType.bool(), "integer": SqlType.big_int(), "real": SqlType.double(), "string": SqlType.text(), "date": SqlType.date()}
    with (
        HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_config": ""}) as hyper,
        Connection(hyper.endpoint, path, CreateMode.CREATE_AND_REPLACE) as connection,
    ):
        connection.catalog.create_schema("Extract")
        for name, frame in frames.items():
            table = TableDefinition(TableName("Extract", name), [TableDefinition.Column(c, types[data_type(frame[c])], NULLABLE) for c in frame.columns])
            connection.catalog.create_table(table)
            rows = frame.astype(object).where(frame.notna(), None).itertuples(index=False, name=None)
            with Inserter(connection, table) as inserter:
                inserter.add_rows([v.item() if hasattr(v, "item") else v for v in row] for row in rows)
                inserter.execute()


# ---------------------------------------------------------------- the workbook


def el(parent: ET.Element | None, tag: str, text: str | None = None, **attributes) -> ET.Element:
    attributes = {k.rstrip("_").replace("__", ":").replace("_", "-"): str(v) for k, v in attributes.items()}
    node = ET.Element(tag, attributes) if parent is None else ET.SubElement(parent, tag, attributes)
    node.text = text
    return node


def identity(parent: ET.Element, name: str) -> None:
    el(parent, "simple-id", uuid="{" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"sunday-to-thursday/tableau/{parent.tag}/{name}")).upper() + "}")


class Source:
    """One table of the extract, with its calculated fields."""

    def __init__(self, table: Table, frame: pd.DataFrame, calculations: list[tuple[str, str, str, str]]):
        self.name, self.caption, self.table = f"federated.{snake(table.name)}", table.name, table
        self.types = {c: data_type(frame[c]) for c in frame.columns}
        self.calculations = {id_: (caption, formula, number) for id_, caption, formula, number in calculations}

    def column(self, parent: ET.Element, name: str) -> None:
        kind = self.types[name]
        measure = kind in ("real", "integer") and name not in ("Ramadan",)
        el(
            parent,
            "column",
            datatype=kind,
            name=f"[{name}]",
            role="measure" if measure else "dimension",
            type="quantitative" if measure else "ordinal" if kind == "date" else "nominal",
        )

    def calculation(self, parent: ET.Element, id_: str) -> None:
        caption, formula, number = self.calculations[id_]
        node = el(parent, "column", caption=caption, datatype="real", default_format=number, name=f"[Calculation_{id_}]", role="measure", type="quantitative")
        el(node, "calculation", class_="tableau", formula=formula)

    def datasource(self, parent: ET.Element) -> None:
        d = el(parent, "datasource", caption=self.caption, inline="true", name=self.name, version="18.1")
        c = el(d, "connection", class_="federated")
        named = el(el(c, "named-connections"), "named-connection", caption="week", name=f"hyper.{snake(self.caption)}")
        el(
            named,
            "connection",
            authentication="auth-none",
            class_="hyper",
            dbname="Data/week.hyper",
            default_settings="yes",
            schema="Extract",
            sslmode="",
            tablename=self.caption,
            username="",
        )
        el(c, "relation", connection=f"hyper.{snake(self.caption)}", name=self.caption, table=f"[Extract].[{self.caption}]", type="table")
        for name in self.types:
            self.column(d, name)
        for id_ in self.calculations:
            self.calculation(d, id_)
        el(d, "layout", dim_ordering="alphabetic", measure_ordering="alphabetic", show_structure="true")


def worksheet(
    parent: ET.Element,
    name: str,
    source: Source,
    calculation: str,
    *,
    mark: str,
    by: tuple[str, str, str, str] | None = None,
    vertical: bool = True,
    note: str = "",
) -> None:
    """One sheet. Without `by` it is a single number, otherwise the calculation for each value of a column."""
    sheet = el(parent, "worksheet", name=name)
    title = el(el(el(sheet, "layout-options"), "title"), "formatted-text")
    el(title, "run", name, bold="true", fontsize="12")
    if note:
        el(
            title,
            "run",
            "Æ\n",
        )
        el(title, "run", note, fontcolor="#5a5a5a", fontsize="9")
    table = el(sheet, "table")
    view = el(table, "view")
    el(el(view, "datasources"), "datasource", caption=source.caption, name=source.name)
    needs = el(view, "datasource-dependencies", datasource=source.name)
    formula = source.calculations[calculation][1]
    for column in source.types:
        if f"[{column}]" in formula or (by and by[0] == column):
            source.column(needs, column)
    source.calculation(needs, calculation)
    value = f"usr:Calculation_{calculation}:qk"
    if by:
        column, derivation, instance, kind = by
        el(needs, "column-instance", column=f"[{column}]", derivation=derivation, name=f"[{instance}]", pivot="key", type=kind)
    el(needs, "column-instance", column=f"[Calculation_{calculation}]", derivation="User", name=f"[{value}]", pivot="key", type="quantitative")
    if by and by[3] == "nominal" and not vertical:
        el(view, "computed-sort", column=f"[{source.name}].[{by[2]}]", direction="DESC", using=f"[{source.name}].[{value}]")
    el(view, "aggregation", value="true")
    el(table, "style")
    pane = el(el(table, "panes"), "pane", selection_relaxation_option="selection-relaxation-allow")
    el(el(pane, "view"), "breakdown", value="auto")
    el(pane, "mark", class_=mark)
    if not by:
        el(el(pane, "encodings"), "text", column=f"[{source.name}].[{value}]")
        rule = el(el(pane, "style"), "style-rule", element="cell")
        el(rule, "format", attr="font-size", value="24")
        el(rule, "format", attr="text-align", value="left")
    else:
        rule = el(el(pane, "style"), "style-rule", element="mark")
        el(rule, "format", attr="mark-color", value=MAROON)
        el(rule, "format", attr="mark-labels-show", value="false" if mark == "Line" else "true")
    other = f"[{source.name}].[{by[2]}]" if by else ""
    el(table, "rows", (f"[{source.name}].[{value}]" if vertical else other) if by else "")
    el(table, "cols", (other if vertical else f"[{source.name}].[{value}]") if by else "")
    identity(sheet, name)


def workbook(tables: dict[str, Table], kpis: dict[str, Kpi], frames: dict[str, pd.DataFrame]) -> ET.Element:
    extra = {
        "Backtest": [("per_call", "Sales at stake per call", "SUM([Sales at stake]) / SUM([Called])", NUMBERS["gbp"])],
        "Ramadan season": [("load", "Share of a normal day", "AVG([Share of a normal day])", NUMBERS["percent"])],
        "Land compared": [
            (
                "index",
                "Land index, 2024 is 100",
                "100 * EXP(MEDIAN([Above usual]) - MIN({FIXED : MEDIAN(IF YEAR([Registered on]) = 2024 THEN [Above usual] END)}))",
                "n#,##0.0;-#,##0.0",
            )
        ],
    }
    sources = {}
    for t in tables.values():
        own = [(k.id, k.name, tableau(k), NUMBERS[k.format]) for k in kpis.values() if k.table is t]
        sources[t.name] = Source(t, frames[t.name], own + extra.get(t.name, []))

    book = el(
        None,
        "workbook",
        original_version="18.1",
        source_build=BUILD,
        source_platform="win",
        version="18.1",
        xmlns__user="http://www.tableausoftware.com/xml/user",
    )
    manifest = el(book, "document-format-change-manifest")
    for flag in ("SheetIdentifierTracking", "SortTagCleanup", "WindowsPersistSimpleIdentifiers"):
        el(manifest, flag)
    el(book, "preferences")
    holder = el(book, "datasources")
    for s in sources.values():
        s.datasource(holder)

    sheets, holder = [], el(book, "worksheets")
    for k in kpis.values():
        worksheet(holder, k.name, sources[k.table.name], k.id, mark="Text", note=k.decision)
        sheets.append(k.name)
    charts = [
        ("Sales at stake per call, by way of choosing", "Backtest", "per_call", ("Method", "None", "none:Method:nk", "nominal"), "Bar", False),
        ("Visitors around Ramadan, by week", "Ramadan season", "load", ("Week", "None", "none:Week:nk", "nominal"), "Bar", True),
        (
            "Land price like for like, 2024 is 100",
            "Land compared",
            "index",
            ("Registered on", "Quarter-Trunc", "tqr:Registered on:qk", "quantitative"),
            "Line",
            True,
        ),
    ]
    for name, table, calculation, by, mark, vertical in charts:
        worksheet(holder, name, sources[table], calculation, mark=mark, by=by, vertical=vertical)
        sheets.append(name)

    # a grid of four columns on Tableau's canvas of 100,000 by 100,000
    board = el(el(book, "dashboards"), "dashboard", name="The week")
    el(board, "style")
    el(board, "size", maxheight="1500", maxwidth="1400", minheight="1500", minwidth="1400", sizing_mode="fixed")
    el(board, "datasources")
    outer = el(el(board, "zones"), "zone", h="100000", id="1", type_v2="layout-basic", w="100000", x="0", y="0")
    boxes = [(i % 4 * 25000, i // 4 * 12000, 25000, 12000) for i in range(len(kpis))]
    below = (len(kpis) + 3) // 4 * 12000
    boxes += [(0, below, 33333, 100000 - below), (33333, below, 33333, 100000 - below), (66666, below, 33334, 100000 - below)]
    for i, (name, (x, y, w, h)) in enumerate(zip(sheets, boxes, strict=True)):
        el(outer, "zone", h=h, id=i + 2, name=name, w=w, x=x, y=y)
    identity(board, "The week")

    windows = el(book, "windows")
    main = el(windows, "window", class_="dashboard", maximized="true", name="The week")
    points = el(main, "viewpoints")
    for name in sheets:
        el(points, "viewpoint", name=name)
    el(main, "active", id="-1")
    identity(main, "The week")
    for name in sheets:
        window = el(windows, "window", class_="worksheet", hidden="true", name=name)
        cards = el(window, "cards")
        left = el(el(cards, "edge", name="left"), "strip", size="160")
        for kind in ("pages", "filters", "marks"):
            el(left, "card", type=kind)
        top = el(cards, "edge", name="top")
        for kind, size in (("columns", "2147483647"), ("rows", "2147483647"), ("title", "31")):
            el(el(top, "strip", size=size), "card", type=kind)
        identity(window, name)
    return book


def fingerprint(text: str, frames: dict[str, pd.DataFrame]) -> bytes:
    """Of everything that goes into the package. An extract looks different every time it is written, even with the same rows."""
    digest = hashlib.sha256(text.encode())
    for name, frame in frames.items():
        digest.update(name.encode() + pd.util.hash_pandas_object(frame, index=False).to_numpy().tobytes())
    return digest.hexdigest().encode()


def write(tables: dict[str, Table], kpis: dict[str, Kpi], frames: dict[str, pd.DataFrame]) -> None:
    HERE.mkdir(exist_ok=True)
    ET.register_namespace("user", "http://www.tableausoftware.com/xml/user")
    book = workbook(tables, kpis, frames)
    ET.indent(book)
    text = "<?xml version='1.0' encoding='utf-8' ?>\n" + ET.tostring(book, encoding="unicode").replace("xmlns_user", "xmlns:user") + "\n"
    (HERE / "week.twb").write_text(text)
    used = {t: frames[t] for t in tables}
    mark, packed = fingerprint(text, used), HERE / "week.twbx"
    if packed.exists() and zipfile.ZipFile(packed).comment == mark:
        return
    hyper = HERE / "week.hyper"
    write_hyper(hyper, used)
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as package:
        package.comment = mark
        for name, content in (("week.twb", text.encode()), ("Data/week.hyper", hyper.read_bytes())):
            package.writestr(zipfile.ZipInfo(name, (2026, 12, 24, 0, 0, 0)), content, zipfile.ZIP_DEFLATED)
    hyper.unlink()
