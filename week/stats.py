"""The few statistical tools that more than one day needs."""

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class Difference:
    """A difference between two groups with its 95% range and p-value."""

    value: float
    low: float
    high: float
    p: float

    def as_dict(self) -> dict[str, float]:
        return {"value": self.value, "low": self.low, "high": self.high, "p": self.p}


def welch(a: np.ndarray, b: np.ndarray, level: float = 0.95) -> Difference:
    """Difference of two means without assuming equal spread."""
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    error = np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    gap = a.mean() - b.mean()
    half = stats.t.ppf(0.5 + level / 2, df) * error
    return Difference(float(gap), float(gap - half), float(gap + half), float(2 * stats.t.sf(abs(gap / error), df)))


def weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    order = np.argsort(values)
    running = np.cumsum(weights[order])
    return float(values[order][np.searchsorted(running, running[-1] / 2)])


def bootstrap_median(values: np.ndarray, rng: np.random.Generator, draws: int = 1000, level: float = 0.95) -> tuple[float, float]:
    """The range in which the median falls when the same number of deals is drawn again and again."""
    picks = rng.integers(0, len(values), size=(draws, len(values)))
    medians = np.median(values[picks], axis=1)
    return tuple(np.quantile(medians, [(1 - level) / 2, (1 + level) / 2]))


def false_discovery(p_values: np.ndarray, rate: float = 0.05) -> np.ndarray:
    """Benjamini and Hochberg: which findings survive when many are tested at once."""
    return stats.false_discovery_control(p_values) <= rate
