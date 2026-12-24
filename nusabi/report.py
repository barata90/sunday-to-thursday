"""The week as a NusaBI report: one page for each day, on the same tables as the site.

NusaBI is the business intelligence tool I built. It runs in the browser on DuckDB, with a measure language close to DAX. This
file writes the report the way NusaBI would save it: tables, relationships, measures, pages and the data itself.

    python -m nusabi.report
"""

import base64
import gzip
import io
import json
from dataclasses import dataclass, field

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from bi.kpis import catalogue, dax
from week.paths import PARQUET, ROOT, SITE_DATA, SNAPSHOT

OUT = ROOT / "site" / "public" / "report"
TYPES = {
    "int64": ("BIGINT", "integer"),
    "double": ("DOUBLE", "decimal"),
    "string": ("VARCHAR", "text"),
    "bool": ("BOOLEAN", "boolean"),
    "date32[day]": ("DATE", "date"),
}
E = "2.718281828459045"

QAR = {"kind": "currency", "currency": "QAR", "compact": True}
QAR_FULL = {"kind": "currency", "currency": "QAR", "decimals": 0}
GBP = {"kind": "currency", "currency": "GBP", "decimals": 0}
USD = {"kind": "currency", "currency": "USD", "decimals": 0}
INT = {"kind": "number", "decimals": 0}
ONE = {"kind": "number", "decimals": 1}
PCT = {"kind": "percent", "decimals": 0}
PCT1 = {"kind": "percent", "decimals": 1}
BN = {"kind": "currency", "currency": "QAR", "compact": True}
FORMATS = {"whole": INT, "gbp": GBP, "usd": USD, "qar_billion": BN, "percent": PCT, "percent1": PCT1}


@dataclass
class Report:
    tables: list[dict] = field(default_factory=list)
    frames: dict[str, pd.DataFrame] = field(default_factory=dict)
    data: dict[str, dict] = field(default_factory=dict)
    relationships: list[dict] = field(default_factory=list)
    measures: list[dict] = field(default_factory=list)
    pages: list[dict] = field(default_factory=list)

    def table(
        self, id_: str, name: str, frame: pd.DataFrame, *, hidden: tuple[str, ...] = (), sort_by: dict[str, str] | None = None, dates: str | None = None
    ) -> None:
        self.frames[name] = frame
        arrow = pa.Table.from_pandas(frame, preserve_index=False).replace_schema_metadata(None)
        columns = [{"name": f.name, "sqlType": TYPES[str(f.type)][0], "dataType": TYPES[str(f.type)][1]} for f in arrow.schema]
        stream = io.BytesIO()
        with pa.ipc.new_stream(stream, arrow.schema) as writer:
            writer.write_table(arrow.combine_chunks())
        payload = base64.b64encode(gzip.compress(stream.getvalue(), 9, mtime=0)).decode()
        self.data[id_] = {"encoding": "arrow-ipc-stream+gzip+base64", "rows": arrow.num_rows, "payload": payload}
        meta = {
            "id": id_,
            "name": name,
            "sqlName": f"tbl_{id_}",
            "rowCount": 0,
            "source": {"format": "parquet", "fileName": f"{name}.parquet"},
            "columns": columns,
        }
        if hidden:
            meta["hiddenColumns"] = list(hidden)
        if sort_by:
            meta["sortBy"] = sort_by
        if dates:
            meta["dateTable"] = {"column": dates}
        self.tables.append(meta)

    def relate(self, many: str, many_column: str, one: str, one_column: str) -> None:
        self.relationships.append(
            {
                "id": f"r_{len(self.relationships) + 1:02}",
                "fromTableId": many,
                "fromColumn": many_column,
                "toTableId": one,
                "toColumn": one_column,
                "active": True,
            }
        )

    def measure(self, id_: str, name: str, table: str, expression: str, format_: dict, description: str) -> None:
        self.measures.append({"id": id_, "name": name, "tableId": table, "expression": expression, "format": format_, "description": description})

    def page(self, id_: str, name: str, *visuals: dict) -> None:
        self.pages.append({"id": id_, "name": name, "visuals": list(visuals)})

    def file(self) -> dict:
        return {
            "format": "nusabi-report",
            "version": 11,
            "app": "NusaBI 0.1.0",
            "savedAt": "2026-12-24T09:00:00.000Z",
            "name": "Sunday to Thursday",
            "model": {"tables": self.tables, "relationships": self.relationships, "measures": self.measures},
            "report": {"pages": self.pages, "theme": {"mode": "light", "paletteId": "doha"}, "bookmarks": [], "geo": [outlines()], "filters": []},
            "data": self.data,
        }


def col(table: str, column: str) -> dict:
    return {"kind": "column", "tableId": table, "column": column}


def m(id_: str) -> dict:
    return {"kind": "measure", "measureId": id_}


def visual(id_: str, kind: str, at: tuple[int, int, int, int], title: str | None = None, options: dict | None = None, **fields) -> dict:
    x, y, w, h = at
    out = {
        "id": id_,
        "type": kind,
        "layout": {"x": x, "y": y, "w": w, "h": h},
        "fields": {k.rstrip("_"): v if isinstance(v, list) else [v] for k, v in fields.items() if k not in ("filters", "selection", "formats")},
        "options": options or {},
    }
    if title:
        out["title"] = title
    if "filters" in fields:
        out["filters"] = fields["filters"]
    if "selection" in fields:
        out["selection"] = fields["selection"]
    if "formats" in fields:
        out["conditionalFormats"] = fields["formats"]
    return out


def only(id_: str, table: str, column: str, *values) -> dict:
    """A filter that belongs to one visual and that the reader does not have to think about."""
    return {
        "id": id_,
        "field": {"tableId": table, "column": column},
        "filter": {"kind": "basic", "mode": "include", "values": list(values)},
        "locked": True,
        "hidden": True,
    }


def text(id_: str, at: tuple[int, int, int, int], heading: str, body: str) -> dict:
    return visual(id_, "text", at, options={"text": {"heading": heading, "body": body}})


# Where the name of a municipality is written, so that neighbours do not touch.
LABEL_AT = {
    "Al Shamal": [51.2, 26.02], "Al Khor and Al Thakhira": [51.36, 25.72], "Al Shahniya": [51.02, 25.38], "Umm Slal": [51.36, 25.48],
    "Al Daayen": [51.6, 25.55], "Al Rayyan": [51.08, 24.9], "Doha": [51.52, 25.29], "Al Wakra": [51.42, 24.95],
}  # fmt: skip


def outlines() -> dict:
    shapes = json.loads(gzip.decompress((SNAPSHOT / "municipalities.geojson.gz").read_bytes()))
    names = {"Al Sheehaniya": "Al Shahniya"}
    features = []
    for shape in shapes["features"]:
        name = names.get(shape["properties"]["shapeName"], shape["properties"]["shapeName"])
        rings = shape["geometry"]["coordinates"] if shape["geometry"]["type"] == "MultiPolygon" else [shape["geometry"]["coordinates"]]
        kept = [[[[round(x, 4), round(y, 4)] for x, y in ring] for ring in polygon] for polygon in rings if len(polygon[0]) > 12]
        features.append(
            {"type": "Feature", "properties": {"Municipality": name, "cp": LABEL_AT[name]}, "geometry": {"type": "MultiPolygon", "coordinates": kept}}
        )
    data = {"type": "FeatureCollection", "features": features}
    size = len(json.dumps(data, separators=(",", ":")))
    return {
        "id": "geo_qatar",
        "name": "Municipalities of Qatar",
        "fileName": "qatar.geojson",
        "bytes": size,
        "featureCount": len(features),
        "properties": ["Municipality"],
        "data": data,
    }


def read(name: str) -> pd.DataFrame:
    return pq.read_table(PARQUET / f"{name}.parquet").to_pandas()


def rename(frame: pd.DataFrame, **names: str) -> pd.DataFrame:
    """Keep only the named columns, under the names a reader sees."""
    return frame[list(names)].rename(columns={k: v.replace("_", " ") for k, v in names.items()})


def calendar() -> pd.DataFrame:
    days = pd.DataFrame({"Date": pd.date_range("2010-01-01", "2027-12-31")})
    d = days["Date"]
    days["Year"] = d.dt.year.astype("int64")
    days["Quarter"] = d.dt.to_period("Q").dt.start_time.dt.date
    days["Month"] = d.dt.to_period("M").dt.start_time.dt.date
    days["Last twelve months"] = d.between("2025-12-01", "2026-11-30")
    days["Date"] = d.dt.date
    return days


WEEK_NAMES = {
    "4 weeks before": "-4", "3 weeks before": "-3", "2 weeks before": "-2", "the week before": "-1",
    "Ramadan week 1": "R1", "Ramadan week 2": "R2", "Ramadan week 3": "R3", "Ramadan week 4": "R4", "the week of Eid": "Eid",
    "the week after Eid": "+1", "2 weeks after Eid": "+2", "3 weeks after Eid": "+3", "4 weeks after Eid": "+4", "5 weeks after Eid": "+5", "6 weeks after Eid": "+6",
}  # fmt: skip
METHODS = {
    "perfect foresight": "A crystal ball",
    "this list": "This list",
    "boosted trees": "Boosted trees",
    "textbook RFM": "Textbook RFM",
    "the 50 biggest": "The 50 biggest",
    "the 50 quietest": "The 50 quietest",
    "50 at random": "50 at random",
}


def tables(r: Report) -> None:
    r.table("date", "Calendar", calendar(), dates="Date")

    deals = read("clean.deals")  # 1,043 of them have no date; they still belong in a total
    r.table(
        "sales",
        "Property sales",
        rename(
            deals,
            registered_on="Registered on",
            municipality="Municipality",
            district="District",
            kind="Kind",
            label="Label",
            area_m2="Plot m2",
            paid_qar="Paid QAR",
            whole_qar="Whole value QAR",
        ),
        hidden=("Registered on",),
    )
    land = read("mart.land_compared")
    r.table(
        "land",
        "Land compared",
        rename(land, registered_on="Registered on", municipality="Municipality", district="District", qar_per_m2="QAR per m2", above_usual="Above usual"),
        hidden=("Registered on", "Above usual"),
    )
    index = read("mart.land_index")
    r.table("range", "Land index range", rename(index, quarter="Quarter start", low="Lowest", high="Highest"), hidden=("Quarter start",))
    weeks = read("clean.register_weeks")
    r.table("weeks", "Register weeks", rename(weeks, week_start="Week of", properties="Properties", status="Status"))
    watch = read("mart.watch_list")
    r.table(
        "watch",
        "Watch list",
        rename(
            watch,
            municipality="Municipality",
            district="District",
            before="Plots before",
            after="Plots since",
            change="Change in percent",
            stands_out="Stands out",
        ),
    )
    towns = pd.DataFrame({"Municipality": sorted(deals["municipality"].dropna().unique())})
    r.table("town", "Municipality", towns)
    official = read("mart.reconciliation")
    official["period"] = [
        f"{pd.Timestamp(d):%b %Y}" if k == "month" else f"{pd.Timestamp(d):%-d %b} to {pd.Timestamp(e):%-d %b %Y}"
        for k, d, e in zip(official["kind"], official["first_day"], official["last_day"], strict=True)
    ]
    official["release"] = official["kind"]
    r.table(
        "official",
        "Official totals",
        rename(
            official, release="Release", period="Period", first_day="First day", official_qar="Official QAR", paid_qar="Paid QAR", whole_qar="Whole value QAR"
        ),
        sort_by={"Period": "First day"},
        hidden=("First day",),
    )

    calls = read("mart.sunday_calls")
    calls["favourite"] = calls["favourite"].str.capitalize()
    calls["stopped_words"] = calls["stopped"].map({1: "ordered nothing", 0: "ordered again"})
    calls["customer"] = calls["customer_id"].astype(str)
    r.table(
        "calls",
        "Call list",
        rename(
            calls,
            sunday="Sunday",
            rank="Call no",
            customer="Customer",
            country="Country",
            usual_gap="Orders every days",
            silence="Silent days",
            usual_90="Usual 90-day sales",
            chance="Chance to stop",
            favourite="Start with",
            stopped="Stopped",
            stopped_words="Next 90 days",
        ),
    )
    test = read("mart.sunday_backtest")
    test["method"] = test["method"].map(METHODS)
    r.table("backtest", "Backtest", rename(test, sunday="Sunday", method="Method", called="Called", stopped="Stopped", lost_reached="Sales at stake"))

    cells = read("clean.email_cells")
    cells["bought_before"] = cells["bought_before"].map({"men's range": "Men's clothes", "women's range": "Women's clothes", "both ranges": "Both"})
    r.table(
        "shoppers",
        "Email test",
        rename(cells, email="Email", bought_before="Bought before", visited="Visited", bought="Bought", spend="Spend", customers="Customers"),
    )
    effects = read("mart.email_effects")
    effects = effects[(effects["measure"] == "spend") & (effects["who"] == "everyone")]
    r.table("effects", "Email effect", rename(effects, email="Email", value="Extra sales", low="Lowest", high="Highest"))

    prices = read("mart.price_test")
    prices["month"] = pd.to_datetime(prices["registered_on"]).dt.to_period("M").dt.start_time.dt.date
    prices["inside"] = prices["inside"].astype("int64")
    prices["sale"] = prices["price_id"].astype(str)
    prices["sold_in"] = pd.to_datetime(prices["month"]).dt.strftime("%b %Y")
    r.table(
        "prices",
        "Price test",
        rename(
            prices,
            sale="Sale",
            month="Month",
            sold_in="Sold in",
            municipality="Municipality",
            district="District",
            kind="Kind",
            area_m2="Plot m2",
            qar_per_m2="Real price per m2",
            estimate="Estimated price per m2",
            low="Low end",
            high="High end",
            miss="Miss",
            inside="Inside",
        ),
        sort_by={"Sold in": "Month"},
    )

    season = read("mart.ramadan_weeks").reset_index(drop=True)
    order = {w: i for i, w in enumerate(WEEK_NAMES)}
    season["n"] = season["week"].map(order)
    season["short"] = season["week"].map(WEEK_NAMES)
    season["part"] = season["week"].map(
        lambda w: "Ramadan" if w.startswith("Ramadan") else "Eid" if w == "the week of Eid" else "after Eid" if "after" in w else "before"
    )
    season = season.sort_values("n")
    r.table(
        "season",
        "Ramadan season",
        rename(
            season,
            short="Week",
            week="Week in words",
            n="Order",
            part="Part",
            load="Share of a normal day",
            lowest="Lowest year",
            highest="Highest year",
            first_day="From in 2027",
        ),
        sort_by={"Week": "Order"},
        hidden=("Order",),
    )
    days = read("mart.ramadan_days")
    days = days[days["week"] != "the week of Eid"].copy()
    days["n"] = days["week"].map(order)
    days["short"] = days["week"].map(WEEK_NAMES)
    starts = days[days["week"] == "Ramadan week 1"].groupby("year")["day"].min().map(lambda d: d.year)
    days["ramadan"] = days["year"].map(starts).astype("int64")
    r.table(
        "licence",
        "Licences by day",
        rename(days, ramadan="Ramadan of", short="Week", n="Order", load="Share of a normal day", licences="Licences"),
        sort_by={"Week": "Order"},
        hidden=("Order",),
    )
    contest = read("mart.ramadan_contest")
    contest["plan"] = contest["plan"].map(
        {"counted from Ramadan": "Counted from Ramadan", "last year's roster": "Last year's roster", "the same every week": "The same every week"}
    )
    r.table("contest", "Roster contest", rename(contest, ramadan="Ramadan", plan="Plan", miss="Miss"))

    for table, column in (("sales", "Registered on"), ("land", "Registered on"), ("range", "Quarter start")):
        r.relate(table, column, "date", "Date")
    for table in ("sales", "land", "watch", "prices"):
        r.relate(table, "Municipality", "town", "Municipality")


def measures(r: Report) -> None:
    # The key figures are defined once in bi/kpis.yaml, for this report and for Power BI, Tableau and Looker.
    ids = {t["name"]: t["id"] for t in r.tables}
    for k in catalogue()[1].values():
        r.measure(k.id, k.name, ids[k.table.name], dax(k), FORMATS[k.format], f"{k.about} {k.decision}")

    # The measures below are for the charts.
    r.measure(
        "paid", "Money paid", "sales", "SUM('Property sales'[Paid QAR])", QAR, "What buyers paid. The monthly bulletin of the ministry counts the same way."
    )
    r.measure(
        "whole",
        "Whole value",
        "sales",
        "SUM('Property sales'[Whole value QAR])",
        QAR,
        "Counts the whole property even when only a share was sold. The weekly release counts this way.",
    )
    r.measure("properties", "Properties", "sales", "COUNTROWS('Property sales')", INT, "Registered properties.")
    r.measure(
        "paid_year",
        "Paid in twelve months",
        "sales",
        "CALCULATE([Money paid], Calendar[Last twelve months] = TRUE())",
        QAR,
        "December 2025 to November 2026. Too low where weeks are missing.",
    )
    r.measure(
        "index", "Land index", "land",
        f"VAR now = MEDIAN('Land compared'[Above usual]) VAR base = CALCULATE(MEDIAN('Land compared'[Above usual]), ALL(Calendar), Calendar[Year] = 2024) RETURN 100 * POWER({E}, now - base)",
        ONE, "Like for like price of land. Every plot is compared with the usual price of its own district. 2024 is 100.",
    )  # fmt: skip
    r.measure(
        "average", "Plain average", "land",
        "VAR now = AVERAGE('Land compared'[QAR per m2]) VAR base = CALCULATE(AVERAGE('Land compared'[QAR per m2]), ALL(Calendar), Calendar[Year] = 2024) RETURN 100 * DIVIDE(now, base)",
        ONE, "What a report shows when nobody asks which plots were sold.",
    )  # fmt: skip
    everything = "COUNTROWS('Land compared') = CALCULATE(COUNTROWS('Land compared'), ALL('Land compared'[Municipality]), ALL('Land compared'[District]), ALL(Municipality))"
    r.measure("low", "Lowest", "range", f"IF({everything}, SUM('Land index range'[Lowest]), BLANK())", ONE, "Bootstrap range, only for the whole country.")
    r.measure("high", "Highest", "range", f"IF({everything}, SUM('Land index range'[Highest]), BLANK())", ONE, "Bootstrap range, only for the whole country.")
    r.measure(
        "land_price",
        "Middle price of land",
        "land",
        "CALCULATE(MEDIAN('Land compared'[QAR per m2]), Calendar[Last twelve months] = TRUE())",
        QAR_FULL,
        "Middle price per square metre of empty land in the last twelve months.",
    )
    r.measure("week_sales", "Properties registered", "weeks", "SUM('Register weeks'[Properties])", INT, "Properties registered in the week.")
    r.measure(
        "moved",
        "Change in a year, %",
        "watch",
        "AVERAGE('Watch list'[Change in percent])",
        ONE,
        "Like for like change of the last twelve months against the twelve before.",
    )
    r.measure("off_official", "Official total", "official", "SUM('Official totals'[Official QAR])", QAR_FULL, "As published.")
    r.measure("off_paid", "Paid, from the file", "official", "SUM('Official totals'[Paid QAR])", QAR_FULL, "The same days, added up from the open file.")
    r.measure(
        "off_whole",
        "Whole value, from the file",
        "official",
        "SUM('Official totals'[Whole value QAR])",
        QAR_FULL,
        "The same days, added up from the open file.",
    )

    r.measure(
        "hit",
        "Stopped, of 100 called",
        "backtest",
        "100 * DIVIDE(SUM(Backtest[Stopped]), SUM(Backtest[Called]))",
        INT,
        "Customers who ordered nothing in the 90 days after the call.",
    )
    r.measure(
        "per_call",
        "Sales at stake per call",
        "backtest",
        "DIVIDE(SUM(Backtest[Sales at stake]), SUM(Backtest[Called]))",
        GBP,
        "Usual 90-day sales of the customers who then stopped, per call.",
    )
    r.measure("stake_big", "At stake per call, 50 biggest", "backtest", 'CALCULATE([Sales at stake per call], Backtest[Method] = "The 50 biggest")', GBP, "")
    r.measure("usual", "Usual 90-day sales", "calls", "SUM('Call list'[Usual 90-day sales])", GBP, "")
    r.measure("chance", "Chance to stop", "calls", "AVERAGE('Call list'[Chance to stop])", PCT, "")
    r.measure("silent", "Silent for, days", "calls", "AVERAGE('Call list'[Silent days])", INT, "")
    r.measure("gap", "Orders every, days", "calls", "AVERAGE('Call list'[Orders every days])", INT, "")
    r.measure("on_list", "Customers on the list", "calls", "COUNTROWS('Call list')", INT, "")

    r.measure("shoppers", "Shoppers", "shoppers", "SUM('Email test'[Customers])", INT, "")
    r.measure(
        "sales_1000",
        "Sales per 1,000 shoppers",
        "shoppers",
        "1000 * DIVIDE(SUMX('Email test', 'Email test'[Spend] * 'Email test'[Customers]), [Shoppers])",
        USD,
        "Sales in the two weeks after the email.",
    )
    r.measure(
        "visit",
        "Visited",
        "shoppers",
        "DIVIDE(SUMX('Email test', 'Email test'[Visited] * 'Email test'[Customers]), [Shoppers])",
        PCT1,
        "Share of shoppers who came to the site within two weeks.",
    )
    r.measure(
        "buy",
        "Bought",
        "shoppers",
        "DIVIDE(SUMX('Email test', 'Email test'[Bought] * 'Email test'[Customers]), [Shoppers])",
        {"kind": "percent", "decimals": 2},
        "Share of shoppers who bought within two weeks.",
    )

    r.measure("inside", "Inside the range", "prices", "DIVIDE(SUM('Price test'[Inside]), COUNTROWS('Price test'))", PCT1, "The range promises 80 of 100.")
    r.measure("miss", "Typical miss", "prices", "MEDIAN('Price test'[Miss])", PCT1, "Half of the prices are closer than this.")
    r.measure("real", "Real price per m2", "prices", "AVERAGE('Price test'[Real price per m2])", QAR_FULL, "")
    r.measure("guess", "Estimated price per m2", "prices", "AVERAGE('Price test'[Estimated price per m2])", QAR_FULL, "")

    r.measure("plot", "Plot, m2", "prices", "AVERAGE('Price test'[Plot m2])", INT, "")
    r.measure("low_end", "Low end of the range", "prices", "AVERAGE('Price test'[Low end])", QAR_FULL, "")
    r.measure("high_end", "High end of the range", "prices", "AVERAGE('Price test'[High end])", QAR_FULL, "")

    r.measure(
        "load",
        "Share of a normal day",
        "season",
        "AVERAGE('Ramadan season'[Share of a normal day])",
        PCT,
        "Licences per open day against a normal day of the same season.",
    )
    r.measure("day_load", "Share of a normal day, by year", "licence", "AVERAGE('Licences by day'[Share of a normal day])", PCT, "")
    r.measure("off", "Planned for the wrong day", "contest", "AVERAGE('Roster contest'[Miss])", PCT, "Average miss of the plan.")


def pages(r: Report) -> None:
    list_only = only("f_list", "backtest", "Method", "This list", "The 50 biggest")
    r.page(
        "sunday", "Sunday, customers",
        text("s_text", (0, 0, 9, 4), "Call the ones who are late by their own standards", "The list compares each customer with its own habit. Pick a Sunday to see who was on it, and what they did next."),
        visual("s_hit", "kpi", (9, 0, 5, 4), "Stopped, of 100 on the list", {"compare": "against", "compareLabel": "among the 50 biggest"}, values=m("list_hit"), target=m("biggest_hit"), trend=col("backtest", "Sunday")),
        visual("s_stake", "kpi", (14, 0, 5, 4), "Sales at stake per call", {"compare": "against", "compareLabel": "for the 50 biggest"}, values=m("list_per_call"), target=m("stake_big"), trend=col("backtest", "Sunday")),
        visual("s_pick", "slicer", (19, 0, 5, 3), "Sunday", {"slicerMode": "dropdown", "singleSelect": True}, field=col("calls", "Sunday"), selection={"kind": "in", "values": ["2011-01-30"]}),
        visual("s_bars", "bar", (0, 4, 10, 9), "One call from this list reaches almost twice the money", {"subtitle": "Usual 90-day sales of customers who then stopped, per call, over 40 Sundays", "highlight": ["This list"], "sort": "valueDesc", "dataLabels": True, "showLegend": False}, axis=col("backtest", "Method"), values=m("per_call")),
        visual("s_line", "line", (10, 4, 14, 9), "It found more of them on every single Sunday", {"subtitle": "Customers who stopped, of 100 called", "endLabels": True, "highlight": ["This list"], "sort": "axisAsc", "maxCategories": 100}, axis=col("backtest", "Sunday"), legend=col("backtest", "Method"), values=m("hit"), filters=[list_only]),
        visual(
            "s_table", "table", (0, 13, 24, 14), "The list for that Sunday", {"totals": False},
            columns=[col("calls", c) for c in ("Call no", "Customer", "Country", "Start with", "Next 90 days")],
            values=[m("gap"), m("silent"), m("usual"), m("chance")],
            formats=[
                {"id": "cf1", "target": m("chance"), "kind": "dataBar", "bar": {"min": {"kind": "number", "value": 0}, "max": {"kind": "number", "value": 1}, "positive": "gray", "negative": "gray"}},
                {"id": "cf2", "target": m("usual"), "kind": "dataBar", "bar": {"min": {"kind": "number", "value": 0}, "max": {"kind": "auto"}, "positive": "gray", "negative": "gray"}},
            ],
        ),
    )  # fmt: skip
    r.page(
        "monday", "Monday, the email test",
        text("m_text", (0, 0, 9, 3), "Both emails earned money. The men's email earned more, from everybody.", "64,000 shoppers in three groups drawn by chance. Click a group to see it alone."),
        visual("m_men", "kpi", (9, 0, 5, 3), "The men's email", {"subtitle": "extra sales per 1,000 shoppers"}, values=m("men_per_1000")),
        visual("m_women", "kpi", (14, 0, 5, 3), "The women's email", {"subtitle": "extra sales per 1,000 shoppers"}, values=m("women_per_1000")),
        visual("m_n", "kpi", (19, 0, 5, 3), "Shoppers in the test", {"subtitle": "a third got no email"}, values=m("rows_email")),
        visual("m_sales", "bar", (0, 3, 12, 8), "Sales per 1,000 shoppers in two weeks", {"subtitle": "US dollars", "highlight": ["Men's email"], "sort": "valueDesc", "dataLabels": True, "showLegend": False}, axis=col("shoppers", "Email"), values=m("sales_1000")),
        visual("m_visit", "column", (12, 3, 12, 8), "The women's email hardly moved people who had only bought men's clothes", {"subtitle": "Share who visited, by what they had bought before", "dataLabels": True, "stacking": "clustered", "sort": "axisAsc"}, axis=col("shoppers", "Bought before"), legend=col("shoppers", "Email"), values=m("visit")),
        visual("m_matrix", "matrix", (0, 11, 24, 9), "All of it in numbers", {"totals": True}, rows=[col("shoppers", "Bought before"), col("shoppers", "Email")], values=[m("shoppers"), m("visit"), m("buy"), m("sales_1000")]),
    )  # fmt: skip
    homes = only("f_homes", "prices", "Kind", "Land", "House")
    r.page(
        "tuesday", "Tuesday, prices",
        text("t_text", (0, 0, 9, 3), "Eight of ten real prices fall inside the range, month after month", "Every point is a sale that the method had never seen. Click a municipality to check its own record."),
        visual("t_in", "kpi", (9, 0, 5, 3), "Sold inside the range", {"subtitle": "the range promises 80%"}, values=m("range_kept")),
        visual("t_land", "kpi", (14, 0, 5, 3), "Typical miss, land", {"subtitle": "half of the prices are closer"}, values=m("land_miss")),
        visual("t_house", "kpi", (19, 0, 5, 3), "Typical miss, houses", {"subtitle": "the register knows no age or state"}, values=m("house_miss")),
        visual("t_scatter", "scatter", (0, 3, 13, 13), "Estimated and real price of every sale", {"subtitle": "QAR per square metre, up to 12,000. On the line the estimate was exact.", "maxCategories": 4000, "showLegend": True, "diagonal": True}, details=col("prices", "Sale"), legend=col("prices", "Kind"), x=m("guess"), y=m("real"), tooltips=[], filters=[homes, {"id": "f_max", "field": {"tableId": "prices", "column": "Real price per m2"}, "filter": {"kind": "range", "min": 0, "max": 12000}, "locked": True, "hidden": True}]),
        visual("t_month", "line", (13, 3, 11, 6), "The promise is 80%", {"subtitle": "Share of sales inside the range", "reference": {"value": 0.8, "label": "promised"}, "axisMin": 0.6, "sort": "axisAsc", "showLegend": False}, axis=col("prices", "Month"), values=m("inside"), filters=[homes]),
        visual("t_town", "bar", (13, 9, 11, 7), "Typical miss by municipality", {"sort": "valueAsc", "dataLabels": True, "showLegend": False}, axis=col("town", "Municipality"), values=m("miss"), filters=[homes]),
        visual("t_worst", "table", (0, 16, 24, 10), "Sales outside the range, the first ones for a valuer", {"totals": False, "sortBy": {"kind": "measure", "index": 4, "dir": "desc"}}, columns=[col("prices", c) for c in ("Sale", "Sold in", "District", "Kind")], values=[m("plot"), m("low_end"), m("high_end"), m("real"), m("miss")], filters=[homes, only("f_out", "prices", "Inside", 0)]),
    )  # fmt: skip
    r.page(
        "wednesday", "Wednesday, Ramadan",
        text("w_text", (0, 0, 9, 3), "Fewer visitors, shorter hours, longer queues", "Offices open five hours a day in Ramadan and seven otherwise. The rush comes after Eid and stays for a month."),
        visual("w_early", "kpi", (9, 0, 5, 3), "Early Ramadan", {"subtitle": "visitors against a normal day"}, values=m("ramadan_start_load")),
        visual("w_busy", "kpi", (14, 0, 5, 3), "Busier per open hour", {"subtitle": "five open hours instead of seven"}, values=m("busier_per_hour")),
        visual("w_peak", "kpi", (19, 0, 5, 3), "The busiest week", {"subtitle": "the fourth week after Eid"}, values=m("ramadan_peak_load")),
        visual("w_season", "column", (0, 3, 24, 9), "Plan by Ramadan week, not by date", {"subtitle": "Driving licences per open day, average of eighteen Ramadans. R1 to R4 are the weeks of Ramadan.", "highlight": ["R1", "R2", "R3", "R4"], "reference": {"value": 1, "label": "a normal day"}, "dataLabels": True, "sort": "axisAsc", "showLegend": False}, axis=col("season", "Week"), values=m("load")),
        visual("w_heat", "heatmap", (0, 12, 15, 15), "Eighteen Ramadans, week by week", {"subtitle": "Share of a normal day. The two pandemic years are left out.", "colorScale": "palette", "dataLabels": True}, rows=col("licence", "Ramadan of"), columns=col("licence", "Week"), values=m("day_load")),
        visual("w_contest", "bar", (15, 12, 9, 6), "Last year's roster misses most", {"subtitle": "Visitors planned for the wrong day", "highlight": ["Counted from Ramadan"], "sort": "valueAsc", "dataLabels": True, "showLegend": False}, axis=col("contest", "Plan"), values=m("off")),
        visual("w_years", "line", (15, 18, 9, 9), "Twelve Ramadans, planned six weeks ahead", {"subtitle": "Visitors planned for the wrong day", "sort": "axisAsc", "showLegend": True}, axis=col("contest", "Ramadan"), legend=col("contest", "Plan"), values=m("off")),
    )  # fmt: skip
    r.page(
        "thursday", "Thursday, the market",
        text("h_text", (0, 0, 9, 3), "The market is up, by a moderate and steady amount", "Click a municipality on the map. Every number on the page follows."),
        visual("h_index", "kpi", (9, 0, 5, 3), "Land price, up on 2024", {"compare": "against", "compareLabel": "on 2025"}, values=m("land_2026_on_2024"), target=m("land_2026_on_2025")),
        visual("h_price", "kpi", (14, 0, 5, 3), "Middle price of land", {"subtitle": "per square metre, twelve months"}, values=m("land_price")),
        visual("h_missing", "kpi", (19, 0, 5, 3), "Weeks missing", {"subtitle": "from the open file, since 2020"}, values=m("missing_weeks")),
        visual("h_line", "line", (0, 3, 15, 10), "Like for like, land was flat until 2024 and has risen since", {"subtitle": "Price of empty land, 2024 is 100. The band is the range of the index for the whole country.", "band": True, "endLabels": True, "highlight": ["Land index"], "sort": "axisAsc", "axisMin": 85, "maxCategories": 60}, axis=col("date", "Quarter"), values=[m("index"), m("average")], tooltips=[m("low"), m("high")], filters=[{"id": "f_from", "field": {"tableId": "date", "column": "Quarter"}, "filter": {"kind": "range", "min": "2020-07-01", "max": "2026-10-01"}, "locked": True, "hidden": True}]),
        visual("h_map", "map", (15, 3, 9, 16), "Doha and Al Rayyan take most of the money", {"subtitle": "Paid from December 2025 to November 2026", "colorScale": "palette", "dataLabels": True, "map": {"geoId": "geo_qatar", "property": "Municipality"}}, location=col("town", "Municipality"), values=m("paid_year"), tooltips=[m("properties")]),
        visual("h_weeks", "calendar", (0, 13, 15, 6), "Whole weeks are missing from the open file", {"subtitle": "One square is one week. A total that runs across a missing week is too low.", "colorScale": "palette"}, axis=col("weeks", "Week of"), values=m("week_sales"), legend=col("weeks", "Status")),
        visual("h_watch", "bar", (0, 19, 12, 14), "Two districts moved differently from the rest", {"subtitle": "Like for like change of land in twelve months, %", "highlight": ["Izghawa 51", "Al Wukair"], "sort": "valueDesc", "dataLabels": True, "showLegend": False}, axis=col("watch", "District"), values=m("moved")),
        visual("h_official", "table", (12, 19, 12, 14), "Every official total, next to ours", {"totals": False, "subtitle": "The monthly bulletin counts what was paid. The weekly release counts the whole property."}, columns=[col("official", "Period"), col("official", "Release")], values=[m("off_official"), m("off_paid"), m("off_whole")]),
    )  # fmt: skip

    figures = list(catalogue()[1].values())
    r.page(
        "figures", "All key figures",
        text("k_text", (0, 0, 24, 2), "Every key figure is defined once", "Below each number is the decision it serves. The same definitions become the measures in Power BI, Tableau and Looker."),
        *[visual(f"k_{k.id}", "kpi", (6 * (i % 4), 2 + 4 * (i // 4), 6, 4), k.name, {"subtitle": k.decision}, values=m(k.id)) for i, k in enumerate(figures)],
    )  # fmt: skip


def build() -> dict:
    r = Report()
    tables(r)
    measures(r)
    pages(r)
    return r.file()


def main() -> None:
    folder = OUT / "data"
    folder.mkdir(parents=True, exist_ok=True)
    report = build()
    text_ = json.dumps(report, ensure_ascii=False, separators=(",", ":"))
    (folder / "week.nusabi.json").write_text(text_)
    publish = {
        "report": "data/week.nusabi.json",
        "title": "Sunday to Thursday, the live report",
        "lang": "en",
        "home": {"label": "Back to the site", "href": "/"},
    }
    (OUT / "publish.json").write_text(json.dumps(publish, indent=2) + "\n")
    claims = json.loads((SITE_DATA / "claims.json").read_text())
    print(
        f"{len(report['report']['pages'])} pages, {len(report['model']['measures'])} measures, {len(report['model']['tables'])} tables, {len(text_) / 1e6:.1f} MB, next to {len(claims)} published numbers"
    )


if __name__ == "__main__":
    main()
