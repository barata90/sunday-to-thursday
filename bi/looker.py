"""Writes the key figures as a LookML project that reads the Snowflake warehouse directly."""

import shutil
from pathlib import Path

from .kpis import Kpi, Table, lookml, snake

HERE = Path(__file__).parent / "looker"
VALUE_FORMATS = {
    "whole": "#,##0",
    "gbp": '\\"£\\"#,##0',
    "usd": '\\"$\\"#,##0',
    "qar_billion": '\\"QAR \\"0.0,,,\\" billion\\"',
    "percent": "0%",
    "percent1": "0.0%",
}
DATES, YES_NO = ("Registered on", "Sunday", "Week of", "Month"), ()


def view(table: Table, kpis: list[Kpi]) -> str:
    out = [f"# {table.about}\nview: {snake(table.name)} {{\n  sql_table_name: {table.warehouse} ;;"]
    for name, source in table.columns.items():
        column = source if source.startswith(("DATE_TRUNC", "IFF")) else "${TABLE}." + source
        for word in ("REGISTERED_ON", "INSIDE"):
            if source.startswith(("DATE_TRUNC", "IFF")):
                column = column.replace(word, "${TABLE}." + word)
        kind = (
            "date"
            if name in DATES
            else "string"
            if name in table.labels or name in ("Email", "Status", "Municipality", "District", "Kind", "Week in words")
            else "number"
        )
        extra = "\n    convert_tz: no\n    datatype: date" if kind == "date" else ""
        out.append(f'  dimension: {snake(name)} {{\n    label: "{name}"\n    type: {kind}{extra}\n    sql: {column} ;;\n  }}')
    for k in kpis:
        out.append(
            f'  # {k.decision}\n  measure: {k.id} {{\n    label: "{k.name}"\n    description: "{k.about}"\n    group_label: "{k.team}"\n    type: number\n    sql: {lookml(k)} ;;\n    value_format: "{VALUE_FORMATS[k.format]}"\n  }}'
        )
    return "\n\n".join(out) + "\n}\n"


def model(tables: list[Table]) -> str:
    explores = "\n\n".join(f'explore: {snake(t.name)} {{\n  label: "{t.name}"\n  description: "{t.about}"\n}}' for t in tables)
    return (
        '# The name of the Snowflake connection as it is set up in Looker\'s admin pages.\nconnection: "week_snowflake"\nlabel: "Sunday to Thursday"\n\n'
        'include: "/views/*.view.lkml"\ninclude: "/dashboards/*.dashboard.lookml"\n\n'
        '# The pipeline runs once a week, on Saturday evening.\ndatagroup: saturday {\n  sql_trigger: SELECT MAX(REGISTERED_ON) FROM CLEAN.DEALS ;;\n  max_cache_age: "168 hours"\n}\n\npersist_with: saturday\n\n'
        + explores
        + "\n"
    )


def dashboard(kpis: list[Kpi]) -> str:
    lines = ["- dashboard: the_week", "  title: The week in key figures", "  layout: newspaper", "  preferred_viewer: dashboards-next", "  elements:"]
    for i, k in enumerate(kpis):
        lines += [
            f"  - name: {k.id}",
            f'    title: "{k.name}"',
            f'    note_text: "{k.decision}"',
            "    note_state: expanded",
            "    note_display: below",
            "    model: week",
            f"    explore: {snake(k.table.name)}",
            "    type: single_value",
            f"    fields: [{snake(k.table.name)}.{k.id}]",
            f"    row: {i // 4 * 4}",
            f"    col: {i % 4 * 6}",
            "    width: 6",
            "    height: 4",
        ]
    return "\n".join(lines) + "\n"


def write(tables: dict[str, Table], kpis: dict[str, Kpi]) -> None:
    shutil.rmtree(HERE, ignore_errors=True)
    for folder in ("models", "views", "dashboards"):
        (HERE / folder).mkdir(parents=True)
    (HERE / "models" / "week.model.lkml").write_text(model(list(tables.values())))
    for t in tables.values():
        (HERE / "views" / f"{snake(t.name)}.view.lkml").write_text(view(t, [k for k in kpis.values() if k.table is t]))
    (HERE / "dashboards" / "the_week.dashboard.lookml").write_text(dashboard(list(kpis.values())))
