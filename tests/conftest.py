"""The whole week is worked out once per test run, on the local Snowflake emulator, and every test looks at the same tables."""

import logging
import warnings
from collections.abc import Iterator

import pytest

from week.build import analyse
from week.warehouse import Warehouse, connect

logging.getLogger("snowflake").setLevel(logging.ERROR)
logging.getLogger("sqlglot").setLevel(logging.ERROR)
warnings.filterwarnings("ignore")


@pytest.fixture(scope="session")
def worked_out() -> Iterator[tuple[Warehouse, dict]]:
    with connect("local") as warehouse:
        yield warehouse, analyse(warehouse, say=lambda _: None)


@pytest.fixture(scope="session")
def warehouse(worked_out) -> Warehouse:
    return worked_out[0]


@pytest.fixture(scope="session")
def results(worked_out) -> dict:
    return worked_out[1]
