"""Shared statistics: Wilson intervals, paired bootstrap, exact McNemar, Cohen's h.

Only numpy is required. Bootstrap resamples are over items, matching the manuscript:
intervals for proportions use Wilson; differences between paired conditions use paired
bootstrap resampling over the items, 2,000 resamples, percentile 95% interval.
"""

from __future__ import annotations

import math

import numpy as np

Z = 1.96  # 95%


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion k/n."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def bootstrap_mean(values: np.ndarray, resamples: int = 2000,
                   alpha: float = 0.05, rng: np.random.Generator | None = None
                   ) -> tuple[float, float, float]:
    """Mean and percentile CI of a per-item array."""
    values = np.asarray(values, dtype=float)
    if rng is None:
        rng = np.random.default_rng(42)
    n = len(values)
    means = np.empty(resamples)
    for i in range(resamples):
        idx = rng.integers(0, n, n)
        means[i] = values[idx].mean()
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return float(values.mean()), float(lo), float(hi)


def paired_bootstrap_diff(a: np.ndarray, b: np.ndarray, resamples: int = 2000,
                          alpha: float = 0.05, rng: np.random.Generator | None = None
                          ) -> tuple[float, float, float]:
    """Paired bootstrap CI for mean(a) - mean(b), resampling items jointly."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if rng is None:
        rng = np.random.default_rng(42)
    n = len(a)
    diffs = np.empty(resamples)
    for i in range(resamples):
        idx = rng.integers(0, n, n)
        diffs[i] = a[idx].mean() - b[idx].mean()
    lo, hi = np.quantile(diffs, [alpha / 2, 1 - alpha / 2])
    return float(a.mean() - b.mean()), float(lo), float(hi)


def mcnemar_exact(a_right: np.ndarray, b_right: np.ndarray) -> dict:
    """Exact two-sided McNemar test on paired binary judgments.

    a_right, b_right: boolean arrays, True = the condition answered the item correctly.
    Returns b, c, the two-sided exact p-value under the binomial off-diagonal model.
    """
    a_right = np.asarray(a_right, dtype=bool)
    b_right = np.asarray(b_right, dtype=bool)
    b = int(np.sum(a_right & ~b_right))   # A right, B wrong
    c = int(np.sum(~a_right & b_right))  # A wrong, B right
    n = b + c
    if n == 0:
        return {"b": b, "c": c, "p": 1.0}
    k = min(b, c)
    # Exact two-sided: sum probabilities of outcomes at most as likely as observed.
    prob = [math.comb(n, i) * 0.5 ** n for i in range(n + 1)]
    obs_prob = prob[b]
    p = sum(prob[i] for i in range(n + 1) if prob[i] <= obs_prob + 1e-15)
    return {"b": b, "c": c, "p": min(1.0, p)}


def cohen_h(p1: float, p2: float) -> float:
    """Cohen's h effect size for the difference of two proportions."""
    p1 = min(1.0, max(0.0, p1))
    p2 = min(1.0, max(0.0, p2))
    return float(2 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(p2))))


def risk_difference(a_right: np.ndarray, b_right: np.ndarray) -> float:
    a_right = np.asarray(a_right, dtype=bool)
    b_right = np.asarray(b_right, dtype=bool)
    return float(a_right.mean() - b_right.mean())
