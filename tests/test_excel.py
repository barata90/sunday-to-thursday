"""The workbook as a reader gets it: formulas that were calculated, without errors, and with the published results."""

import pytest
from openpyxl import load_workbook

from week.paths import ROOT

FILE = ROOT / "excel" / "week.xlsx"


@pytest.fixture(scope="module")
def values():
    return load_workbook(FILE, data_only=True)


@pytest.fixture(scope="module")
def formulas():
    return load_workbook(FILE)


def test_every_formula_was_calculated_and_none_failed(values, formulas):
    seen = 0
    for sheet in formulas:
        for row in sheet.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    seen += 1
                    result = values[sheet.title][cell.coordinate].value
                    assert not str(result).startswith("#"), f"{sheet.title}!{cell.coordinate} shows {result}"
    assert seen > 13_000


def test_the_checks_agree(values):
    verdicts = [row[3] for row in values["Checks"].iter_rows(min_row=5, values_only=True) if row[3]]
    assert verdicts == ["the same"] * 12
    assert values["Start"]["B16"].value == "All 12 numbers agree with the site."


def test_yellow_cells_hold_values_and_not_formulas(formulas):
    yellow = [c for sheet in formulas for row in sheet.iter_rows() for c in row if c.fill.start_color.rgb == "00FFFF00" and sheet.title != "Start"]
    assert len(yellow) > 20
    assert not [c.coordinate for c in yellow if isinstance(c.value, str) and c.value.startswith("=")]
