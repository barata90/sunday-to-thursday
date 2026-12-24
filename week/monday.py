"""Monday, Product and Marketing: did the email work, and who should get the next one?

Three groups, drawn by chance. So a difference between them is the effect of the email and nothing else.
"""

import numpy as np
import pandas as pd
from scipy import stats

from .stats import welch
from .warehouse import Warehouse

EMAILS = ["Men's email", "Women's email"]
NOBODY = "No email"
MEASURES = {"visited": "visits", "bought": "buyers", "spend": "spend"}


def customers(cells: pd.DataFrame) -> pd.DataFrame:
    """One row per customer again, from the totals."""
    return cells.loc[cells.index.repeat(cells["customers"])].drop(columns="customers").reset_index(drop=True)


def fair_split(groups: pd.Series) -> float:
    """Were the groups drawn as planned? A very small p-value means the draw was broken and the test is void."""
    return float(stats.chisquare(groups).pvalue)


def effects(people: pd.DataFrame, by: str | None = None) -> pd.DataFrame:
    rows = []
    for name, part in people.groupby(by) if by else [("everyone", people)]:
        control = part[part["email"] == NOBODY]
        for email in EMAILS:
            treated = part[part["email"] == email]
            for column in MEASURES:
                gap = welch(treated[column].to_numpy(float), control[column].to_numpy(float))
                rows.append(
                    {
                        "who": name,
                        "email": email,
                        "measure": column,
                        "with": float(treated[column].mean()),
                        "without": float(control[column].mean()),
                        **gap.as_dict(),
                    }
                )
    return pd.DataFrame(rows)


def worth(people: pd.DataFrame, plan: dict[str, str]) -> np.ndarray:
    """What each customer tells us about a plan. Only customers who, by chance, got what the plan would send them count."""
    share = people["email"].value_counts(normalize=True)
    planned = people["bought_before"].map(plan)
    follows = people["email"] == planned
    return np.where(follows, people["spend"] / planned.map(share), 0.0)


PLANS = {
    "Men's email to everyone": dict.fromkeys(("men's range", "women's range", "both ranges"), "Men's email"),
    "Women's email to everyone": dict.fromkeys(("men's range", "women's range", "both ranges"), "Women's email"),
    "Match the email to past purchases": {"men's range": "Men's email", "women's range": "Women's email", "both ranges": "Men's email"},
    "No email": dict.fromkeys(("men's range", "women's range", "both ranges"), NOBODY),
}


def plans(people: pd.DataFrame, rng: np.random.Generator, draws: int = 2000) -> tuple[pd.DataFrame, dict]:
    values = {name: worth(people, plan) for name, plan in PLANS.items()}
    table = pd.DataFrame([{"plan": name, "spend_per_customer": float(v.mean())} for name, v in values.items()])
    gap = values["Match the email to past purchases"] - values["Men's email to everyone"]
    means = np.array([gap[rng.integers(0, len(gap), len(gap))].mean() for _ in range(draws)])
    return table, {"value": float(gap.mean()), "low": float(np.quantile(means, 0.025)), "high": float(np.quantile(means, 0.975))}


def false_alarms(people: pd.DataFrame, rng: np.random.Generator, tests: int = 4000, looks: int = 14) -> dict[str, float]:
    """Split the customers who got nothing into two halves, thousands of times. Nothing differs, so every 'winner' is false."""
    visits = people.loc[people["email"] == NOBODY, "visited"].to_numpy(float)
    half = len(visits) // 2
    checkpoints = (half * np.arange(1, looks + 1) / looks).astype(int)
    peeked = waited = 0
    for _ in range(tests):
        shuffled = rng.permutation(visits)
        a, b = np.cumsum(shuffled[:half])[checkpoints - 1] / checkpoints, np.cumsum(shuffled[half : 2 * half])[checkpoints - 1] / checkpoints
        pooled = (a + b) / 2
        z = np.abs(a - b) / np.sqrt(2 * pooled * (1 - pooled) / checkpoints)
        peeked += bool((z > 1.96).any())
        waited += bool(z[-1] > 1.96)
    return {"tests": tests, "looks": looks, "peeking": peeked / tests, "waiting": waited / tests}


def sample_size(rate: float, change: float, power: float = 0.8, level: float = 0.05) -> int:
    """Customers needed in each of two groups to notice a change from `rate` to `rate + change`."""
    z = stats.norm.ppf(1 - level / 2) + stats.norm.ppf(power)
    other = rate + change
    return int(np.ceil(z**2 * (rate * (1 - rate) + other * (1 - other)) / change**2))


def run(warehouse: Warehouse) -> dict:
    cells = warehouse.frame("SELECT * FROM CLEAN.EMAIL_CELLS ORDER BY EMAIL, BOUGHT_BEFORE, VISITED, BOUGHT, SPEND")
    groups = warehouse.frame("SELECT * FROM MART.EMAIL_GROUPS ORDER BY SPEND_PER_CUSTOMER DESC")
    people = customers(cells)
    rng = np.random.default_rng(11)
    overall, inside = effects(people), effects(people, by="bought_before")
    plan_table, matching = plans(people, rng)
    warehouse.save("MART.EMAIL_EFFECTS", pd.concat([overall, inside], ignore_index=True))
    warehouse.save("MART.EMAIL_PLANS", plan_table)
    alarms = false_alarms(people, rng)
    warehouse.save("MART.FALSE_ALARMS", pd.DataFrame([alarms]))
    return {
        "customers": int(cells["customers"].sum()),
        "fair_split": fair_split(groups["customers"]),
        "groups": groups.to_dict("records"),
        "effects": overall.to_dict("records"),
        "effects_by_past_purchase": inside.to_dict("records"),
        "plans": plan_table.to_dict("records"),
        "matching_vs_everyone": matching,
        "false_alarms": alarms,
        "call_test_per_group": sample_size(0.48, -0.10),
    }
