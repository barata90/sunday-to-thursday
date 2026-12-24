"""Bring every file into the RAW schema through a stage, the way Snowflake wants it."""

import csv
import gzip

from python_calamine import CalamineWorkbook

from .calendar import calendar
from .paths import BUILD, DATA
from .sources import SOURCES, order_lines_workbook
from .warehouse import Warehouse


def order_lines_csv():
    """The workbook has two sheets. Write both to one CSV and keep the name of the sheet, because the sheets overlap."""
    out = BUILD / "order_lines.csv.gz"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    book = CalamineWorkbook.from_path(order_lines_workbook())
    with gzip.open(out, "wt", newline="", encoding="utf-8", compresslevel=4) as file:
        writer = csv.writer(file)
        writer.writerow(["sheet", "invoice", "stock_code", "description", "quantity", "invoiced_at", "unit_price", "customer_id", "country"])
        for sheet in book.sheet_names:
            rows = book.get_sheet_by_name(sheet).to_python()
            for invoice, code, text, quantity, at, price, customer, country in rows[1:]:
                writer.writerow(
                    [
                        sheet,
                        plain(invoice),
                        plain(code),
                        plain(text),
                        int(quantity),
                        at.isoformat(sep=" "),
                        price,
                        int(customer) if customer != "" else "",
                        country,
                    ]
                )
    return out


def calendar_csv():
    out = BUILD / "calendar.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    calendar().to_csv(out, index=False)
    return out


def plain(value) -> str:
    """Excel stores some codes as numbers: 85048.0 is the code 85048."""
    return str(int(value)) if isinstance(value, float) and value.is_integer() else str(value).strip()


def load(warehouse: Warehouse) -> dict[str, int]:
    for source in SOURCES.values():
        source.fetch()
    warehouse.run_file("01_raw.sql")
    rows = {
        "PROPERTY_DEALS": warehouse.copy_in("RAW.PROPERTY_DEALS", SOURCES["property_deals"].path),
        "APARTMENT_DEALS": warehouse.copy_in("RAW.APARTMENT_DEALS", SOURCES["apartment_deals"].path),
        "LICENCES": warehouse.copy_in("RAW.LICENCES", SOURCES["licences"].path),
        "ORDER_LINES": warehouse.copy_in("RAW.ORDER_LINES", order_lines_csv()),
        "EMAIL_TEST": warehouse.copy_in("RAW.EMAIL_TEST", SOURCES["email_test"].path),
        "OFFICIAL_TOTALS": warehouse.copy_in("RAW.OFFICIAL_TOTALS", DATA / "official_totals.csv"),
        "CALENDAR": warehouse.copy_in("RAW.CALENDAR", calendar_csv()),
    }
    return rows
