"""Thursday, Leadership: is the market up or down?

Before a number goes to the board it has to survive five questions: what was paid, what is missing, did a label change, is it
compared with the same thing, and does the ministry's own total agree?
"""

import numpy as np
import pandas as pd

from .stats import bootstrap_median, false_discovery
from .warehouse import Warehouse


def land_index(compared: pd.DataFrame, rng: np.random.Generator, base: tuple[str, str] = ("2024-01-01", "2025-01-01")) -> pd.DataFrame:
    """100 is the middle of 2024. Each quarter gets the range in which its middle falls when deals are drawn again."""
    level = compared.loc[compared["registered_on"].between(*base, inclusive="left"), "above_usual"].median()
    rows = []
    for quarter, part in compared.groupby("quarter"):
        values = part["above_usual"].to_numpy(float) - level
        low, high = bootstrap_median(values, rng)
        rows.append({"quarter": quarter, "plots": len(part), "index": 100 * np.exp(np.median(values)), "low": 100 * np.exp(low), "high": 100 * np.exp(high)})
    return pd.DataFrame(rows)


def change(compared: pd.DataFrame, before: tuple[str, str], after: tuple[str, str], rng: np.random.Generator, draws: int = 4000) -> dict[str, float]:
    """Like for like change between two periods, in percent."""
    a, b = (compared.loc[compared["registered_on"].between(*p, inclusive="left"), "above_usual"].to_numpy(float) for p in (before, after))
    draw = lambda v: np.median(v[rng.integers(0, len(v), (draws, len(v)))], axis=1)  # noqa: E731
    gaps = draw(b) - draw(a)
    pct = lambda x: float(100 * (np.exp(x) - 1))  # noqa: E731
    return {
        "value": pct(np.median(b) - np.median(a)),
        "low": pct(np.quantile(gaps, 0.025)),
        "high": pct(np.quantile(gaps, 0.975)),
        "before": len(a),
        "after": len(b),
    }


def watch_list(compared: pd.DataFrame, rng: np.random.Generator, fewest: int = 15, worth_a_look: float = 5.0) -> tuple[pd.DataFrame, float]:
    """Districts whose land moved differently from the rest of the country in the last twelve months. Many are tested, so the
    false discovery rate is held at five percent, and the gap has to be five points or more."""
    split, start, end = (pd.Timestamp(d) for d in ("2025-12-01", "2024-12-01", "2026-12-01"))
    recent = compared[compared["registered_on"].between(start, end, inclusive="left")]
    now = recent["registered_on"] >= split
    country = recent.loc[now, "above_usual"].median() - recent.loc[~now, "above_usual"].median()
    rows = []
    for (municipality, district), part in recent.groupby(["municipality", "district"]):
        a, b = (part.loc[part["registered_on"] < split, "above_usual"].to_numpy(float), part.loc[part["registered_on"] >= split, "above_usual"].to_numpy(float))
        if min(len(a), len(b)) < fewest:
            continue
        gap = np.median(b) - np.median(a)
        draws = np.median(b[rng.integers(0, len(b), (4000, len(b)))], axis=1) - np.median(a[rng.integers(0, len(a), (4000, len(a)))], axis=1)
        spread = draws.std(ddof=1)
        p = 2 * min((draws <= country).mean(), (draws >= country).mean())
        rows.append(
            {
                "municipality": municipality,
                "district": district,
                "before": len(a),
                "after": len(b),
                "change": 100 * (np.exp(gap) - 1),
                "spread": spread,
                "p": max(p, 1 / 4000),
            }
        )
    table = pd.DataFrame(rows)
    national = float(100 * (np.exp(country) - 1))
    table["stands_out"] = false_discovery(table["p"].to_numpy()) & ((table["change"] - national).abs() >= worth_a_look)
    return table.sort_values("change", ascending=False).reset_index(drop=True), national


def iso(frame: pd.DataFrame, *columns: str) -> pd.DataFrame:
    """Dates as text, the way JSON wants them."""
    return frame.assign(**{c: pd.to_datetime(frame[c]).dt.strftime("%Y-%m-%d") for c in columns})


HEADLINES = """
SELECT
    (SELECT AVG(PRICE_PER_SQUARE_METER) FROM RAW.PROPERTY_DEALS WHERE PROPERTY_TYPE = 'Empty Land' AND REGISTRATION_DATE BETWEEN '2023-07-01'::DATE AND '2023-09-30'::DATE) AS AVERAGE_BEFORE,
    (SELECT AVG(PRICE_PER_SQUARE_METER) FROM RAW.PROPERTY_DEALS WHERE PROPERTY_TYPE = 'Empty Land' AND REGISTRATION_DATE BETWEEN '2023-10-01'::DATE AND '2023-12-31'::DATE) AS AVERAGE_AFTER,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE LABEL = 'House' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE) AS LABEL_HOUSE_BEFORE,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE LABEL = 'House' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE) AS LABEL_HOUSE_AFTER,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE KIND = 'House' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE) AS HOUSES_BEFORE,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE KIND = 'House' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE) AS HOUSES_AFTER,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE LOWER(LABEL) LIKE '%villa%' AND REGISTERED_ON BETWEEN '2025-04-01'::DATE AND '2025-06-30'::DATE) AS VILLAS_BEFORE,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE LOWER(LABEL) LIKE '%villa%' AND REGISTERED_ON BETWEEN '2026-04-01'::DATE AND '2026-06-30'::DATE) AS VILLAS_AFTER,
    (SELECT COUNT(*) FROM CLEAN.DEALS WHERE REGISTERED_ON BETWEEN '2025-10-01'::DATE AND '2025-10-31'::DATE) AS OCTOBER_IN_FILE,
    (SELECT DEALS FROM RAW.OFFICIAL_TOTALS WHERE KIND = 'month' AND FIRST_DAY = '2025-10-01'::DATE) AS OCTOBER_OFFICIAL,
    (SELECT MAX(WHOLE_QAR) FROM CLEAN.DEALS WHERE SHARES = 12) AS SMALL_SHARE_WHOLE,
    (SELECT MAX_BY(PAID_QAR, WHOLE_QAR) FROM CLEAN.DEALS WHERE SHARES = 12) AS SMALL_SHARE_PAID
"""


def run(warehouse: Warehouse) -> dict:
    rng = np.random.default_rng(3)
    one = lambda q: warehouse.frame(q).iloc[0].to_dict()  # noqa: E731
    compared = warehouse.frame("SELECT * FROM MART.LAND_COMPARED ORDER BY PRICE_ID")
    for column in ("registered_on", "quarter"):
        compared[column] = pd.to_datetime(compared[column])

    index = land_index(compared, rng)
    index["quarter"] = index["quarter"].dt.strftime("%Y-%m-%d")
    plain = iso(warehouse.frame("SELECT QUARTER, AVERAGE_PRICE, MIDDLE_PRICE FROM MART.LAND_QUARTERS ORDER BY QUARTER"), "quarter")
    index = index.merge(plain, on="quarter")
    watch, national = watch_list(compared, rng)
    warehouse.save("MART.LAND_INDEX", index)
    warehouse.save("MART.WATCH_LIST", watch)

    totals = one(
        "SELECT COUNT(*) AS N, COUNT(DISTINCT CONTRACT_ID) AS CONTRACTS, SUM(PAID_QAR) AS PAID, SUM(WHOLE_QAR) AS WHOLE_VALUE, COUNT_IF(IS_PART_SALE) AS PART_SALES FROM CLEAN.DEALS"
    )
    weeks = warehouse.frame("SELECT STATUS, COUNT(*) AS WEEKS FROM CLEAN.REGISTER_WEEKS GROUP BY STATUS").set_index("status")["weeks"].to_dict()
    months = iso(warehouse.frame("SELECT * FROM MART.MARKET_MONTHS ORDER BY MONTH"), "month")
    recon = iso(warehouse.frame("SELECT * FROM MART.RECONCILIATION ORDER BY KIND, FIRST_DAY"), "first_day", "last_day")
    year = lambda y: (f"{y}-01-01", f"{y + 1}-01-01")  # noqa: E731
    return {
        "totals": totals,
        "weeks": weeks,
        "headlines": one(HEADLINES),
        "index": index.to_dict("records"),
        "change_2026_on_2024": change(compared, year(2024), year(2026), rng),
        "change_2026_on_2025": change(compared, year(2025), year(2026), rng),
        "change_2024_on_2021": change(compared, year(2021), year(2024), rng),
        "false_crash": change(compared, ("2023-07-01", "2023-10-01"), ("2023-10-01", "2024-01-01"), rng),
        "months": months.to_dict("records"),
        "reconciliation": recon.to_dict("records"),
        "municipalities": warehouse.frame("SELECT * FROM MART.MUNICIPALITIES ORDER BY PAID_12M DESC").to_dict("records"),
        "watch_list": watch.to_dict("records"),
        "national_change": national,
        "register_weeks": iso(warehouse.frame("SELECT WEEK_START, PROPERTIES, STATUS FROM CLEAN.REGISTER_WEEKS ORDER BY WEEK_START"), "week_start").to_dict(
            "records"
        ),
    }
