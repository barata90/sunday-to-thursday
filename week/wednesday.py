"""Wednesday, Operations: how many people do we need at the counter in Ramadan?

Ramadan moves about eleven days a year, so last year's roster points at the wrong weeks. This plan counts weeks from the start
and the end of Ramadan. It learned from the Traffic Department: every first driving licence since 2005, day by day.
"""

import numpy as np
import pandas as pd
from hijridate import Hijri

from .warehouse import Warehouse

YEARS = [y for y in range(1426, 1446) if y not in (1441, 1442)]  # 2005 to 2024, without the two pandemic Ramadans
TESTS = [y for y in YEARS if y >= 1431 and y != 1443]  # five years to learn from; 2022 had a pandemic year before it
WEEKS = [f"{n} weeks before" for n in (4, 3, 2)] + ["the week before", "Ramadan week 1", "Ramadan week 2", "Ramadan week 3", "Ramadan week 4"]
WEEKS += ["the week of Eid", "the week after Eid"] + [f"{n} weeks after Eid" for n in (2, 3, 4, 5, 6)]


def days(n: int) -> pd.Timedelta:
    return pd.Timedelta(days=n)


def week_name(day: pd.Timestamp, start: pd.Timestamp, end: pd.Timestamp) -> str | None:
    """Where a day falls, counted from the first and the last day of Ramadan."""
    if day < start:
        n = ((start - day).days - 1) // 7
        return ["the week before", "2 weeks before", "3 weeks before", "4 weeks before"][n] if n < 4 else None
    if day <= end:
        return f"Ramadan week {min((day - start).days // 7 + 1, 4)}"
    n = ((day - end).days - 1) // 7
    return ["the week of Eid", "the week after Eid", *WEEKS[10:]][n] if n < 7 else None


class Counter:
    def __init__(self, frame: pd.DataFrame):
        f = frame.assign(day=pd.to_datetime(frame["day"])).sort_values("day").set_index("day")
        self.days = f
        self.open = f.loc[~f["is_closed"], "licences"].astype(float)

    def ramadan(self, year: int) -> tuple[pd.Timestamp, pd.Timestamp]:
        inside = self.days[(self.days["hijri_year"] == year) & self.days["is_ramadan"]].index
        return inside.min(), inside.max()

    def around(self, year: int) -> pd.DataFrame:
        """The open days from four weeks before Ramadan to seven weeks after it, relative to a normal day of that season."""
        start, end = self.ramadan(year)
        o = self.open
        normal = pd.concat(
            [o[(o.index >= start - days(56)) & (o.index < start - days(7))], o[(o.index > end + days(28)) & (o.index <= end + days(77))]]
        ).median()
        part = o[(o.index >= start - days(28)) & (o.index <= end + days(49))]
        return pd.DataFrame({"year": year, "week": [week_name(d, start, end) for d in part.index], "load": part / normal, "licences": part})


def shape(seasons: pd.DataFrame) -> pd.DataFrame:
    per_year = seasons.groupby(["week", "year"])["load"].mean().unstack().reindex(WEEKS)
    seen = per_year.notna().sum(axis=1)
    return pd.DataFrame(
        {
            "load": per_year.mean(axis=1),
            "error": per_year.std(axis=1) / np.sqrt(seen),
            "lowest": per_year.min(axis=1),
            "highest": per_year.max(axis=1),
            "years": seen,
        }
    ).reset_index()


def contest(counter: Counter, seasons: pd.DataFrame) -> pd.DataFrame:
    """Plan each Ramadan six weeks ahead in three ways, then compare each plan with what happened."""
    o = counter.open
    rows = []
    for year in TESTS:
        start, end = counter.ramadan(year)
        planned_on = start - days(42)
        level = o[o.index < planned_on].tail(30).mean()
        growth = level / o[o.index < planned_on - days(364)].tail(30).mean()
        moon = shape(seasons[seasons["year"] < year]).set_index("week")["load"]
        now = o[(o.index >= start - days(14)) & (o.index <= end + days(42))]
        plans = {
            "last year's roster": [growth * o[d - days(364)] if d - days(364) in o.index else level for d in now.index],
            "the same every week": np.full(len(now), level),
            "counted from Ramadan": [level * moon[week_name(d, start, end)] for d in now.index],
        }
        rows += [
            {"ramadan": start.year, "plan": name, "miss": float(np.abs(np.asarray(plan) - now.to_numpy()).sum() / now.sum())} for name, plan in plans.items()
        ]
    return pd.DataFrame(rows)


def next_season(table: pd.DataFrame, hijri_year: int = 1448) -> pd.DataFrame:
    """The same shape on the dates of the coming Ramadan."""
    start = pd.Timestamp(Hijri(hijri_year, 9, 1).to_gregorian().isoformat())
    end = pd.Timestamp(Hijri(hijri_year, 10, 1).to_gregorian().isoformat()) - days(1)
    named = pd.Series({d: week_name(d, start, end) for d in pd.date_range(start - days(28), end + days(49))})
    dates = named.reset_index().groupby(0, sort=False)["index"].agg(["min", "max"]).rename(columns={"min": "first_day", "max": "last_day"})
    plan = table.merge(dates, left_on="week", right_index=True)
    return plan.assign(first_day=plan["first_day"].dt.strftime("%Y-%m-%d"), last_day=plan["last_day"].dt.strftime("%Y-%m-%d"))


SECOND_COUNTER = """
SELECT C.HIJRI_YEAR, C.IS_RAMADAN, COUNT(DISTINCT C.DAY) AS OPEN_DAYS, COUNT(DISTINCT D.CONTRACT_ID) AS CONTRACTS
FROM CLEAN.REGISTER_WEEKS AS W
INNER JOIN RAW.CALENDAR AS C ON C.DAY BETWEEN W.WEEK_START AND DATEADD('DAY', 4, W.WEEK_START) AND NOT C.IS_EID
INNER JOIN CLEAN.DEALS AS D ON D.REGISTERED_ON = C.DAY
WHERE W.STATUS = 'published' AND C.HIJRI_MONTH IN (8, 9, 10, 11) AND C.HIJRI_YEAR BETWEEN 1442 AND 1446
GROUP BY C.HIJRI_YEAR, C.IS_RAMADAN
"""


def run(warehouse: Warehouse) -> dict:
    counter = Counter(warehouse.frame("SELECT * FROM CLEAN.LICENCE_DAYS ORDER BY DAY"))
    seasons = pd.concat([counter.around(y) for y in YEARS])
    seasons = seasons[seasons["week"].notna()]
    table = shape(seasons)
    plan = next_season(table)
    fights = contest(counter, seasons)
    wide = fights.pivot(index="ramadan", columns="plan", values="miss")

    fasting = seasons[seasons["week"].str.startswith("Ramadan")].groupby("year")["load"].mean()
    other = warehouse.frame(SECOND_COUNTER)
    other["per_day"] = other["contracts"] / other["open_days"]
    register = other.pivot(index="hijri_year", columns="is_ramadan", values="per_day")

    warehouse.save("MART.RAMADAN_WEEKS", plan)
    warehouse.save("MART.RAMADAN_CONTEST", fights)
    daily = seasons.reset_index().rename(columns={"index": "day"})
    warehouse.save("MART.RAMADAN_DAYS", daily.assign(day=daily["day"].dt.strftime("%Y-%m-%d"), start_year=daily["day"].dt.year))
    return {
        "licences": int(counter.days["licences"].sum()),
        "ramadans": len(YEARS),
        "weeks": plan.to_dict("records"),
        "average_ramadan": {
            "load": float(fasting.mean()),
            "error": float(fasting.std() / np.sqrt(len(fasting))),
            "lowest": float(fasting.min()),
            "highest": float(fasting.max()),
        },
        "contest": wide.reset_index().to_dict("records"),
        "average_miss": wide.mean().to_dict(),
        "won": int((wide["counted from Ramadan"] < wide["last year's roster"]).sum()),
        "tests": len(wide),
        "second_counter": float((register[True] / register[False]).mean()),
        "second_counter_years": len(register),
    }
