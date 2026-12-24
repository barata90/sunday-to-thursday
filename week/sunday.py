"""Sunday, Commercial: which fifty customers do we call this week?

A customer is late when the silence is longer than the usual gap between two orders of that customer. Among the late ones, the
list ranks by the chance that they stop, times what they usually spend. Every Sunday is scored with what was known that
morning, then checked against the next 90 days.
"""

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .warehouse import Warehouse

CALLS = 50
HORIZON = pd.Timedelta(days=90)
FIRST_TEST = pd.Timestamp("2010-12-05")  # the first Sunday with half a year of earlier Sundays to learn from
YEAR = pd.Timedelta(days=364)
INPUTS = ["lateness", "log_orders", "log_gap", "log_silence", "pace", "unevenness", "season"]


def prepare(frame: pd.DataFrame, daily_sales: pd.Series) -> pd.DataFrame:
    """Seven inputs, all on a scale where doubling means the same for a small and a large customer."""
    f = frame.copy()
    f["sunday"] = pd.to_datetime(f["sunday"])
    f["last_order"] = pd.to_datetime(f["last_order"])
    f["stopped"] = f["stopped"].astype(int)
    gap = f["usual_gap"].clip(lower=1)
    f["lateness"] = np.log1p(f["silence"] / gap)
    f["log_orders"] = np.log(f["orders"])
    f["log_gap"] = np.log1p(f["usual_gap"])
    f["log_silence"] = np.log1p(f["silence"])
    f["pace"] = np.log((f["sales_90"] + 1) / (f["usual_90"] + 1)).clip(-6, 3)
    f["unevenness"] = (f["gap_spread"] / gap).clip(0, 4)
    f["lost"] = np.where(f["stopped"] == 1, f["usual_90"], 0.0)
    # How busy the whole company was in the 90 days after each Sunday, and in the same 90 days a year before
    f["busy_then"] = f["sunday"].map({s: next_90(daily_sales, s) for s in f["sunday"].unique()})
    f["busy_last_year"] = f["sunday"].map({s: next_90(daily_sales, s - YEAR) for s in f["sunday"].unique()})
    # Two processors can disagree about the sixteenth digit of a logarithm. Boosted trees turn that into other trees.
    exact = [*INPUTS[:-1], "busy_then", "busy_last_year"]
    f[exact] = f[exact].round(8)
    return f


def next_90(daily_sales: pd.Series, day: pd.Timestamp) -> float:
    window = daily_sales[(daily_sales.index >= day) & (daily_sales.index < day + HORIZON)]
    return float(np.log(window.sum())) if len(window) else np.nan


def known(features: pd.DataFrame, sunday: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """What can be learned from, and what has to be judged, on the morning of one Sunday.

    For past Sundays the season is known. For today it is last year's.
    """
    train = features[features["sunday"] <= sunday - HORIZON]
    today = features[features["sunday"] == sunday]
    return train.assign(season=train["busy_then"]), today.assign(season=today["busy_last_year"])


def fit(train: pd.DataFrame):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=500)).fit(train[INPUTS], train["stopped"])


def fit_trees(train: pd.DataFrame):
    model = LGBMClassifier(
        n_estimators=200,
        learning_rate=0.03,
        num_leaves=15,
        min_child_samples=80,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        random_state=1,
        deterministic=True,
        force_row_wise=True,
        verbose=-1,
    )
    return model.fit(train[INPUTS], train["stopped"])


def textbook(today: pd.DataFrame) -> pd.Series:
    """The 'at risk' group of a textbook RFM table: recency score 1 or 2, frequency and money 3 to 5, largest first."""
    quiet = today["silence"].rank(pct=True) > 0.6
    frequent = today["orders"].rank(pct=True) > 0.4
    valuable = today["sales_365"].rank(pct=True) > 0.4
    return today["sales_365"].where(quiet & frequent & valuable, 0)


def backtest(features: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Make the list on every Sunday since December 2010, each time learning only from Sundays whose 90 days were over."""
    results, calls, scored = [], [], []
    for sunday in sorted(s for s in features["sunday"].unique() if s >= FIRST_TEST):
        train, today = known(features, sunday)
        today["chance"] = fit(train).predict_proba(today[INPUTS])[:, 1]
        today["chance_trees"] = fit_trees(train).predict_proba(today[INPUTS])[:, 1]
        late = today["silence"] >= today["usual_gap"]
        today["at_risk"] = today["chance"] * today["usual_90"]
        rankings = {
            "this list": today["at_risk"].where(late, 0),
            "boosted trees": (today["chance_trees"] * today["usual_90"]).where(late, 0),
            "textbook RFM": textbook(today),
            "the 50 biggest": today["usual_90"],
            "the 50 quietest": today["silence"],
            "50 at random": pd.Series(np.random.default_rng(sunday.toordinal()).random(len(today)), index=today.index),
            "perfect foresight": today["lost"],
        }
        for method, ranking in rankings.items():
            called = today.loc[ranking.nlargest(CALLS).index]
            results.append(
                {
                    "sunday": sunday,
                    "method": method,
                    "called": len(called),
                    "stopped": int(called["stopped"].sum()),
                    "lost_reached": float(called["lost"].sum()),
                    "lost_total": float(today["lost"].sum()),
                    "customers": len(today),
                }
            )
            if method == "this list":
                calls.append(called.assign(rank=range(1, len(called) + 1)))
        scored.append(today)
    return pd.DataFrame(results), pd.concat(calls), pd.concat(scored)


def compare(lists: pd.DataFrame) -> pd.DataFrame:
    total = lists.groupby("method").agg(called=("called", "sum"), stopped=("stopped", "sum"), reached=("lost_reached", "sum"), total=("lost_total", "sum"))
    out = pd.DataFrame(
        {
            "stopped_share": total["stopped"] / total["called"],
            "per_call": total["reached"] / total["called"],
            "reached_share": total["reached"] / total["total"],
        }
    )
    return out.sort_values("per_call", ascending=False).reset_index()


def weekly_edge(lists: pd.DataFrame, rng: np.random.Generator, against: str = "the 50 biggest") -> dict[str, float]:
    """How sure is the lead of the list? Draw whole blocks of 13 weeks, because neighbouring Sundays share their 90 days."""
    wide = lists.pivot(index="sunday", columns="method", values="lost_reached")
    gap = (wide["this list"] - wide[against]).to_numpy() / CALLS
    n, block = len(gap), 13
    starts = rng.integers(0, n, size=(4000, int(np.ceil(n / block))))
    picks = (starts[:, :, None] + np.arange(block)) % n  # the last weeks run on into the first, so every week counts the same
    draws = gap[picks.reshape(4000, -1)[:, :n]].mean(axis=1)
    return {
        "value": float(gap.mean()),
        "low": float(np.quantile(draws, 0.025)),
        "high": float(np.quantile(draws, 0.975)),
        "weeks_won": int((gap > 0).sum()),
        "weeks": len(gap),
    }


SEGMENTS = ["Call first", "Look after", "Write to", "Let grow"]


def segment(customers: pd.DataFrame) -> pd.Series:
    """Two questions make four groups. Is the customer among the biggest fifth? Is it quiet for 1.5 times its usual gap?"""
    big = customers["usual_90"] >= customers.groupby("sunday")["usual_90"].transform(lambda s: s.quantile(0.8))
    late = customers["silence"] >= 1.5 * customers["usual_gap"]
    return pd.Series(np.select([big & late, big, late], SEGMENTS[:3], SEGMENTS[3]), index=customers.index)


def equation(model) -> pd.DataFrame:
    """The whole model: seven weights and a constant, on the inputs as they are."""
    scaler, logit = model.named_steps["standardscaler"], model.named_steps["logisticregression"]
    weights = logit.coef_[0] / scaler.scale_
    constant = float(logit.intercept_[0] - (weights * scaler.mean_).sum())
    table = pd.DataFrame({"input": INPUTS, "weight": weights, "effect_of_one_spread": logit.coef_[0]})
    return pd.concat([table, pd.DataFrame([{"input": "constant", "weight": constant, "effect_of_one_spread": np.nan}])], ignore_index=True)


def run(warehouse: Warehouse) -> dict:
    daily = warehouse.frame("SELECT DAY, SUM(NET_SALES) AS SALES FROM CLEAN.CUSTOMER_DAYS GROUP BY DAY ORDER BY DAY")
    daily_sales = pd.Series(daily["sales"].to_numpy(float), index=pd.to_datetime(daily["day"]))
    features = prepare(warehouse.frame("SELECT * FROM MART.SUNDAY_FEATURES ORDER BY SUNDAY, CUSTOMER_ID"), daily_sales)
    results, calls, scored = backtest(features)
    scored["segment"] = segment(scored)

    habits = warehouse.frame("SELECT * FROM MART.SUNDAY_HABITS")
    habits["sunday"] = pd.to_datetime(habits["sunday"])
    calls = calls.merge(habits, how="left", on=["sunday", "customer_id"])
    columns = [
        "sunday",
        "rank",
        "customer_id",
        "country",
        "orders",
        "last_order",
        "usual_gap",
        "silence",
        "usual_90",
        "chance",
        "at_risk",
        "favourite",
        "best_hour",
        "stopped",
        "sales_next_90",
    ]
    calls = calls[columns].sort_values(["sunday", "rank"])

    groups = (
        scored.groupby("segment")
        .agg(customers=("customer_id", "size"), usual_90=("usual_90", "sum"), stopped=("stopped", "mean"), lost=("lost", "sum"))
        .reindex(SEGMENTS)
        .reset_index()
    )
    groups[["customers", "usual_90", "lost"]] /= scored["sunday"].nunique()  # an average Sunday

    last = scored["sunday"].max()
    train, today = known(features, last)
    weights = equation(fit(train))
    text = {"sunday": lambda d: d["sunday"].dt.strftime("%Y-%m-%d")}
    calls = calls.assign(last_order=calls["last_order"].dt.strftime("%Y-%m-%d"), **text)
    warehouse.save("MART.SUNDAY_BACKTEST", results.assign(**text))
    warehouse.save("MART.SUNDAY_CALLS", calls)
    warehouse.save("MART.SUNDAY_SEGMENTS", groups)
    warehouse.save("MART.SUNDAY_MODEL", weights)
    keep = [
        "sunday",
        "customer_id",
        "country",
        "orders",
        "silence",
        "usual_gap",
        "usual_90",
        "chance",
        "at_risk",
        "segment",
        "stopped",
        "lost",
    ]
    warehouse.save("MART.SUNDAY_CUSTOMERS", scored[keep].assign(**text))

    auc = {name: float(np.mean([roc_auc_score(g["stopped"], g[name]) for _, g in scored.groupby("sunday")])) for name in ("chance", "chance_trees")}
    bands = (
        scored.assign(band=pd.cut(scored["chance"], np.linspace(0, 1, 11)))
        .groupby("band", observed=True)
        .agg(said=("chance", "mean"), happened=("stopped", "mean"), customers=("stopped", "size"))
    )
    return {
        "sundays": int(results["sunday"].nunique()),
        "customers_per_sunday": float(scored.groupby("sunday").size().mean()),
        "methods": compare(results).to_dict("records"),
        "edge": weekly_edge(results, np.random.default_rng(7)),
        "auc": auc,
        "calibration": bands.reset_index(drop=True).to_dict("records"),
        "calls": calls.to_dict("records"),
        "segments": groups.to_dict("records"),
        "weights": weights.to_dict("records"),
        "season_today": float(today["season"].iloc[0]),
        "last_sunday": last.strftime("%Y-%m-%d"),
    }
