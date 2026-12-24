"""The data contract, tried on the real file and on seven broken copies of it."""

import pytest

from week.faults import try_all
from week.quality import RULES

EXPECTED = {
    "A column gets another name": ("same columns", False),
    "A year of old sales disappears": ("history stays", False),
    "One new price in four is empty": ("prices are filled", False),
    "New sizes arrive in square feet": ("same units", False),
    "Two columns change places": ("columns in their places", True),
    "The label House gets a new name": ("known labels", True),
    "A whole week is left out": ("no silent weeks", True),
}


@pytest.fixture(scope="module")
def tries() -> dict[str, dict]:
    return {t["fault"]: t for t in try_all()}


@pytest.mark.parametrize("fault", EXPECTED)
def test_each_fault_is_caught_by_its_rule(tries, fault):
    rule, may_build = EXPECTED[fault]
    assert rule in {f["rule"] for f in tries[fault]["findings"]}
    assert tries[fault]["may_build"] is may_build


def test_the_real_file_may_be_built(tries):
    (real,) = [t for name, t in tries.items() if name.startswith("Nothing")]
    assert real["may_build"]


def test_the_week_that_was_left_out_is_named(tries):
    silent = lambda name: next(f["message"] for f in tries[name]["findings"] if f["rule"] == "no silent weeks")  # noqa: E731
    real = next(name for name in tries if name.startswith("Nothing"))
    assert len(silent("A whole week is left out")) > len(silent(real))


def test_every_rule_that_stops_has_a_fault_that_shows_it():
    stops = {name for name, level, _ in RULES if level == "stop"}
    assert stops == {rule for rule, may_build in EXPECTED.values() if not may_build}
