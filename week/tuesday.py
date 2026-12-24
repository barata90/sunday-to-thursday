"""Tuesday, Finance: is this a fair price?

The answer is a list of real deals nearby, not a black box. The newest and most similar ones weigh most. The range around it
comes from the errors that the same method made the year before, so its promise can be checked: eight deals in ten inside.
"""

from dataclasses import dataclass
from itertools import product

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor

from .stats import weighted_median
from .warehouse import Warehouse

TUNE = (pd.Timestamp("2024-12-01"), pd.Timestamp("2025-12-01"))  # settings and ranges are chosen on this year
TEST = (pd.Timestamp("2025-12-01"), pd.Timestamp("2026-12-01"))  # and judged on the next one
PROMISE = 0.80
KINDS = ("Land", "House", "Building")
FEWEST = 5


@dataclass(frozen=True)
class Settings:
    look_back: int  # how many earlier deals to look at
    size: float  # by how much the price per square metre moves when a plot is larger
    memory: float  # days after which a deal weighs about a third
    likeness: float  # how different in size a deal may be before it loses weight


GRID = {
    "Land": product((40, 80), (0.0, -0.08, -0.15), (180, 365, 900), (0.25, 0.5, 1.0)),
    "House": product((40, 80), (-0.2, -0.35, -0.5), (180, 365, 900), (0.25, 0.5, 1.0)),
    "Building": product((40, 80), (-0.1, -0.3), (180, 365, 900), (0.25, 0.5, 1.0)),
}


class Comparables:
    """Every usable price, ready to be searched by district and kind. Only deals before the asked day are ever used."""

    def __init__(self, prices: pd.DataFrame):
        p = prices.assign(registered_on=pd.to_datetime(prices["registered_on"])).sort_values(["registered_on", "price_id"]).reset_index(drop=True)
        self.prices = p
        self.day = (p["registered_on"] - pd.Timestamp("2020-07-01")).dt.days.to_numpy(float)
        self.price = np.log(p["qar_per_m2"].to_numpy(float))
        self.area = np.log(p["area_m2"].to_numpy(float))
        self.kind = p["kind"].to_numpy()
        self.near = {key: rows.index.to_numpy() for key, rows in p.groupby(["district", "kind"])}
        self.far = {key: rows.index.to_numpy() for key, rows in p.groupby(["municipality", "kind"])}
        self.district, self.municipality = p["district"].to_numpy(), p["municipality"].to_numpy()

    def earlier(self, i: int, deals: int) -> np.ndarray:
        for rows in (self.near[self.district[i], self.kind[i]], self.far[self.municipality[i], self.kind[i]]):
            found = rows[self.day[rows] < self.day[i]][-deals:]
            if len(found) >= FEWEST:
                return found
        return np.empty(0, dtype=int)

    def estimate(self, i: int, s: Settings) -> float:
        rows = self.earlier(i, s.look_back)
        if not len(rows):
            return np.nan
        adjusted = self.price[rows] + s.size * (self.area[i] - self.area[rows])
        weights = np.exp(-(self.day[i] - self.day[rows]) / s.memory - 0.5 * ((self.area[i] - self.area[rows]) / s.likeness) ** 2) + 1e-9
        return weighted_median(adjusted, weights)

    def between(self, start: pd.Timestamp, end: pd.Timestamp, kind: str) -> np.ndarray:
        on = self.prices["registered_on"]
        return np.flatnonzero((on >= start) & (on < end) & (self.kind == kind))


def miss(estimate: np.ndarray, actual: np.ndarray) -> np.ndarray:
    return np.abs(np.exp(estimate - actual) - 1)


def tune(c: Comparables) -> dict[str, Settings]:
    best = {}
    for kind in KINDS:
        rows = c.between(*TUNE, kind)
        scored = [(np.nanmedian(miss(np.array([c.estimate(i, s) for i in rows]), c.price[rows])), s) for s in (Settings(*g) for g in GRID[kind])]
        best[kind] = min(scored, key=lambda x: x[0])[1]
    return best


def ranges(c: Comparables, settings: dict[str, Settings]) -> dict[str, tuple[float, float]]:
    """How far the real price fell below or above the estimate, for the middle eighty percent of the tuning year."""
    out = {}
    for kind, s in settings.items():
        rows = c.between(*TUNE, kind)
        errors = c.price[rows] - np.array([c.estimate(i, s) for i in rows])
        out[kind] = tuple(np.nanquantile(errors, [(1 - PROMISE) / 2, (1 + PROMISE) / 2]))
    return out


def test(c: Comparables, settings: dict[str, Settings], limits: dict[str, tuple[float, float]]) -> pd.DataFrame:
    parts = []
    for kind, s in settings.items():
        rows = c.between(*TEST, kind)
        estimate = np.array([c.estimate(i, s) for i in rows])
        low, high = limits[kind]
        frame = c.prices.loc[rows, ["price_id", "registered_on", "municipality", "district", "kind", "area_m2", "qar_per_m2"]].copy()
        frame["estimate"], frame["low"], frame["high"] = np.exp(estimate), np.exp(estimate + low), np.exp(estimate + high)
        frame["miss"] = miss(estimate, c.price[rows])
        frame["inside"] = frame["qar_per_m2"].between(frame["low"], frame["high"])
        parts.append(frame[np.isfinite(estimate)])
    return pd.concat(parts, ignore_index=True)


def challenger(c: Comparables, settings: dict[str, Settings]) -> pd.DataFrame:
    """Boosted trees that start from the same estimate and may correct it, trained again every month."""
    p = c.prices[c.prices["registered_on"] >= "2022-01-01"].copy()
    p["base"] = [c.estimate(i, settings[c.kind[i]]) for i in p.index]
    p["log_price"], p["log_area"], p["day"] = c.price[p.index], c.area[p.index], c.day[p.index]
    p = p.dropna(subset=["base"]).round({"base": 8, "log_price": 8, "log_area": 8})  # so that every processor grows the same trees
    names = ["base", "log_area", "day", "district", "municipality", "kind", "label"]
    for name in names[3:]:
        p[name] = p[name].astype("category")
    parts = []
    for month in pd.period_range(TEST[0], "2026-11", freq="M"):
        train, now = p[p["registered_on"] < month.start_time], p[p["registered_on"].dt.to_period("M") == month]
        trees = LGBMRegressor(
            objective="l1", n_estimators=500, learning_rate=0.03, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
            colsample_bytree=0.8, cat_smooth=30, random_state=1, deterministic=True, force_row_wise=True, verbose=-1,
        ).fit(train[names], train["log_price"] - train["base"])  # fmt: skip
        parts.append(now.assign(miss=miss(now["base"].to_numpy() + trees.predict(now[names]), now["log_price"].to_numpy())))
    return pd.concat(parts)


def month_by_month(tested: pd.DataFrame) -> list[dict]:
    """Did the promise hold in every month, or only on average? The band is where a true 80% falls by chance in 95 of 100 months."""
    rows = []
    for month, part in tested.groupby(tested["registered_on"].dt.strftime("%Y-%m-01")):
        spread = 1.96 * np.sqrt(PROMISE * (1 - PROMISE) / len(part))
        rows.append({"month": month, "deals": len(part), "inside": float(part["inside"].mean()), "low": PROMISE - spread, "high": min(1.0, PROMISE + spread)})
    return rows


def run(warehouse: Warehouse) -> dict:
    c = Comparables(warehouse.frame("SELECT * FROM CLEAN.PRICES ORDER BY REGISTERED_ON, PRICE_ID"))
    settings = tune(c)
    limits = ranges(c, settings)
    tested = test(c, settings, limits)
    trees = challenger(c, settings)
    warehouse.save("MART.PRICE_TEST", tested.assign(registered_on=tested["registered_on"].dt.strftime("%Y-%m-%d")))
    summary = []
    for kind, part in tested.groupby("kind"):
        rival = trees.loc[trees["kind"] == kind, "miss"]
        summary.append(
            {
                "kind": kind,
                "deals": len(part),
                "typical_miss": float(part["miss"].median()),
                "within_20": float((part["miss"] < 0.2).mean()),
                "inside": float(part["inside"].mean()),
                "trees_typical_miss": float(rival.median()),
                "low": float(np.exp(limits[kind][0]) - 1),
                "high": float(np.exp(limits[kind][1]) - 1),
                **settings[kind].__dict__,
            }
        )
    main = tested[tested["kind"] != "Building"]
    return {
        "prices": len(c.prices),
        "tested": len(tested),
        "promise": PROMISE,
        "kept_land_and_houses": float(main["inside"].mean()),
        "tested_land_and_houses": len(main),
        "kinds": summary,
        "months": month_by_month(main),
    }
