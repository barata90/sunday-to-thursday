"""The real file, broken in seven ways, and what the contract says about each. The Saturday page shows the result."""

from collections.abc import Callable

import pandas as pd

from . import quality
from .paths import SITE_DATA, SNAPSHOT

DAYS = 28  # the last four weeks play the part of the new delivery


def renamed(new: pd.DataFrame, _since: pd.Timestamp) -> pd.DataFrame:
    return new.rename(columns={"property_value": "value_qar"})


def shortened(new: pd.DataFrame, _since: pd.Timestamp) -> pd.DataFrame:
    return new[new["registration_date"].isna() | (new["registration_date"] >= "2021-01-01")]


def emptied(new: pd.DataFrame, since: pd.Timestamp) -> pd.DataFrame:
    out = new.copy()
    fresh = out.index[out["registration_date"] > since]
    out.loc[fresh[::4], "property_value"] = 0
    return out


def in_feet(new: pd.DataFrame, since: pd.Timestamp) -> pd.DataFrame:
    out = new.astype({"area_square_meters": float})
    out.loc[out["registration_date"] > since, "area_square_meters"] *= 10.7639
    return out


def swapped(new: pd.DataFrame, since: pd.Timestamp) -> pd.DataFrame:
    """This one happened. From 9 to 12 March 2026 the file came like this."""
    out = new.astype({"number_of_shares_2400": float, "share_value": float})
    fresh = out["registration_date"] > since
    out.loc[fresh, "share_value"] = out.loc[fresh, "number_of_shares_2400"]
    out.loc[fresh, "number_of_shares_2400"] = out.loc[fresh, "property_value"] / out.loc[fresh, "area_square_meters"]
    out.loc[fresh, "price_per_square_meter"] = float("nan")
    return out


def relabelled(new: pd.DataFrame, since: pd.Timestamp) -> pd.DataFrame:
    out = new.copy()
    out.loc[(out["registration_date"] > since) & (out["property_type"] == "House"), "property_type"] = "Residential house"
    return out


def with_a_gap(new: pd.DataFrame, since: pd.Timestamp) -> pd.DataFrame:
    """Leave out the first full week that has sales. Some weeks of the real file are missing already."""
    fresh = new.loc[new["registration_date"] > since, "registration_date"]
    sundays = fresh - pd.to_timedelta((fresh.dt.dayofweek + 1) % 7, unit="D")
    start = sundays[sundays > since].min()
    return new[~new["registration_date"].between(start, start + pd.Timedelta(days=6))]


FAULTS: list[tuple[str, Callable[[pd.DataFrame, pd.Timestamp], pd.DataFrame]]] = [
    ("A column gets another name", renamed),
    ("A year of old sales disappears", shortened),
    ("One new price in four is empty", emptied),
    ("New sizes arrive in square feet", in_feet),
    ("Two columns change places", swapped),
    ("The label House gets a new name", relabelled),
    ("A whole week is left out", with_a_gap),
]


def try_all() -> list[dict]:
    today = quality.read(SNAPSHOT / "property_deals.csv.gz")
    since = today["registration_date"].max() - pd.Timedelta(days=DAYS)
    last_time = today[~(today["registration_date"] > since)]
    rows = []
    for name, breaks in [("Nothing. This is the real file", lambda new, _: new), *FAULTS]:
        findings = quality.inspect(breaks(today, since), last_time)
        rows.append({"fault": name, "may_build": quality.may_build(findings), "findings": [f.as_dict() for f in findings]})
    return rows


def write() -> None:
    from .export import write_json

    levels = [{"rule": name, "level": level} for name, level, _ in quality.RULES]
    write_json(SITE_DATA / "contract.json", {"rules": levels, "tries": try_all()})
