"""Run the whole week: load, clean, analyse, export."""

import json
import logging
import time
from collections.abc import Callable

from . import monday, sunday, thursday, tuesday, wednesday
from .load import load
from .paths import BUILD
from .warehouse import Warehouse, connect

MODELS = ["10_property.sql", "11_customers.sql", "12_counters.sql", "20_sunday.sql", "21_monday.sql", "24_thursday.sql"]
DAYS: dict[str, Callable[[Warehouse], dict]] = {
    "sunday": sunday.run,
    "monday": monday.run,
    "tuesday": tuesday.run,
    "wednesday": wednesday.run,
    "thursday": thursday.run,
}


def analyse(warehouse: Warehouse, say: Callable[[str], None] = print) -> dict:
    started = time.time()
    rows = load(warehouse)
    say(f"loaded {sum(rows.values()):,} rows into {len(rows)} tables on {warehouse.target}")
    for model in MODELS:
        warehouse.run_file(model)
    ledger = warehouse.frame(
        "SELECT 'property' AS SOURCE, COALESCE(LEFT_OUT_BECAUSE, 'used') AS REASON, SUM(PLOTS) AS LINES FROM CLEAN.PRICE_CANDIDATES GROUP BY 2 "
        "UNION ALL SELECT 'orders', COALESCE(LEFT_OUT_BECAUSE, 'used'), COUNT(*) FROM CLEAN.ORDER_LINES GROUP BY 2 ORDER BY 1, 3 DESC"
    )
    warehouse.save("CLEAN.ROW_LEDGER", ledger)
    results = {"rows": rows, "ledger": ledger.to_dict("records")}
    for name, day in DAYS.items():
        at = time.time()
        results[name] = day(warehouse)
        say(f"{name:<10} {time.time() - at:5.1f} s")
    say(f"done in {time.time() - started:.0f} s")
    return results


def build(target: str | None = None) -> dict:
    logging.getLogger("snowflake").setLevel(logging.ERROR)
    logging.getLogger("sqlglot").setLevel(logging.ERROR)
    from .export import export  # imported late: analysis alone does not need it

    with connect(target) as warehouse:
        results = analyse(warehouse)
        BUILD.mkdir(parents=True, exist_ok=True)
        (BUILD / "results.json").write_text(json.dumps(results, default=float, indent=1))
        export(warehouse, results)
    return results
