"""The contract for the weekly property file: what a new file must look like before anybody builds on it.

Every rule exists because of something that went wrong in the real file, or would hurt if it did. `stop` means that nothing is
built. `tell` means that the build goes on and a person hears about it.
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .calendar import calendar


@dataclass(frozen=True)
class Finding:
    rule: str
    level: str  # stop or tell
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"rule": self.rule, "level": self.level, "message": self.message}


Rule = Callable[[pd.DataFrame, pd.DataFrame], str | None]
RULES: list[tuple[str, str, Rule]] = []


def rule(name: str, level: str):
    def keep(check: Rule) -> Rule:
        RULES.append((name, level, check))
        return check

    return keep


def read(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "registration_date" in frame:
        frame["registration_date"] = pd.to_datetime(frame["registration_date"], errors="coerce")
    return frame


def added(new: pd.DataFrame, old: pd.DataFrame) -> pd.DataFrame:
    """The part that is new since last week."""
    return new[new["registration_date"] > old["registration_date"].max()]


@rule("same columns", "stop")
def same_columns(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    missing, extra = sorted(set(old) - set(new)), sorted(set(new) - set(old))
    if missing:
        return f"These columns are gone: {', '.join(missing)}."
    return f"These columns are new: {', '.join(extra)}. Add them to RAW.PROPERTY_DEALS first." if extra else None


@rule("history stays", "stop")
def history_stays(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    last = old["registration_date"].max()
    before, now = (old["registration_date"] <= last).sum(), (new["registration_date"] <= last).sum()
    return f"{before - now:,} of {before:,} older sales have disappeared." if now < 0.99 * before else None


@rule("prices are filled", "stop")
def prices_are_filled(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    part = added(new, old)
    if part.empty:
        return None
    empty = (part["property_value"].fillna(0) <= 0) | (part["area_square_meters"].fillna(0) <= 0)
    return f"{empty.mean():.0%} of the new sales have no price or no area." if empty.mean() > 0.05 else None


@rule("same units", "stop")
def same_units(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    """Square feet instead of square metres, or thousands of riyals, would move the middle price by a factor, not by percent."""
    part = added(new, old)
    if len(part) < 20:
        return None
    year = old[old["registration_date"] > old["registration_date"].max() - pd.Timedelta(days=365)]
    price = lambda f: (f["property_value"] / f["area_square_meters"].replace(0, np.nan)).median()  # noqa: E731
    factor = price(part) / price(year)
    return f"The middle price per square metre of the new sales is {factor:.1f} times that of last year. Check the units." if not 0.5 < factor < 2 else None


@rule("columns in their places", "tell")
def columns_in_their_places(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    """In March 2026 the price per square metre stood in the column for the shares, and the shares in the one for their value."""
    part = added(new, old)
    swapped = part["price_per_square_meter"].isna() & part["share_value"].between(1, 2400)
    if not swapped.any():
        return None
    return f"In {swapped.sum():,} of {len(part):,} new sales two columns have changed places. The load puts them back. Tell the publisher."


@rule("something is new", "tell")
def something_is_new(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    return f"No sale is newer than {old['registration_date'].max():%-d %B %Y}." if added(new, old).empty else None


@rule("known labels", "tell")
def known_labels(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    unknown = sorted(set(added(new, old)["property_type"].dropna()) - set(old["property_type"].dropna()))
    return f"New property types: {', '.join(unknown)}. Check that each lands in the right kind." if unknown else None


@rule("labels keep their share", "tell")
def labels_keep_their_share(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    """In 2025 and 2026 villas moved to the label House. Nobody announced it."""
    part = added(new, old)
    recent = old[old["registration_date"] > old["registration_date"].max() - pd.Timedelta(days=365)]
    if len(part) < 60:
        return None
    before, now = (f["property_type"].value_counts(normalize=True) for f in (recent, part))
    moved = (now.sub(before, fill_value=0)).loc[lambda x: x.abs() > 0.15]
    return f"The share of {', '.join(f'{k} moved by {100 * v:+.0f} points' for k, v in moved.items())}. A label may have changed." if len(moved) else None


@rule("no silent weeks", "tell")
def no_silent_weeks(new: pd.DataFrame, old: pd.DataFrame) -> str | None:
    start = old["registration_date"].max() - pd.Timedelta(days=70)
    end = new["registration_date"].max()
    days = calendar()
    days["day"] = pd.to_datetime(days["day"])
    open_days = days[days["is_work_day"].astype(bool) & ~days["is_eid"].astype(bool) & days["day"].between(start, end)]
    week = lambda d: d - pd.to_timedelta((d.dt.dayofweek + 1) % 7, unit="D")  # noqa: E731
    silent = sorted(set(week(open_days["day"])) - set(week(new["registration_date"].dropna())))
    return f"No sales at all in the week of {', '.join(f'{d:%-d %B %Y}' for d in silent)}. The ministry may have published them elsewhere." if silent else None


def inspect(new: pd.DataFrame, old: pd.DataFrame) -> list[Finding]:
    """Run every rule. A file whose columns are wrong is not read any further."""
    found = []
    for name, level, check in RULES:
        message = check(new, old)
        if message:
            found.append(Finding(name, level, message))
            if name == "same columns":
                break
    return found


def may_build(findings: list[Finding]) -> bool:
    return not any(f.level == "stop" for f in findings)
