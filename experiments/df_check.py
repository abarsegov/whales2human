"""Independent floating-point cross-check of the depth-pair construction and DP."""
import csv
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


def build(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["depth"] and r.get("clear", "1") == "1"]
    rec = np.array([r["recorder"] for r in rows])
    count = Counter(rec)
    start = np.array([datetime.strptime(r["file"], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp() + float(r["start"]) for r in rows])
    end = np.array([datetime.strptime(r["file"], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp() + float(r["end"]) for r in rows])
    spacing = np.array([float(r["spacing"]) for r in rows])
    angle = np.radians([float(r["bearing"]) for r in rows])
    size = np.log(spacing)
    distance = np.array([float(r["range"] or "nan") / 1000 for r in rows])
    depth = np.array([float(r["depth"]) for r in rows])
    residual = np.full(len(rows), np.nan)
    for name in dict.fromkeys(rec):
        mask = rec == name
        if count[name] < 20:
            continue
        x = size[mask] - size[mask].mean()
        X = np.column_stack((np.ones(mask.sum()), np.cos(angle[mask]), np.sin(angle[mask]), x, x*x, distance[mask], distance[mask]**2))
        e = depth[mask] - X @ np.linalg.lstsq(X, depth[mask], rcond=None)[0]
        residual[mask] = e / e.std()
    ii, jj = [], []
    for a in range(len(rows)):
        if count[rec[a]] < 20:
            continue
        wait = (start - end[a]) / 60
        hits = np.flatnonzero((rec == rec[a]) & (wait >= 1) & (wait < 45) & (np.abs(spacing[a] - spacing) > .30))
        ii.extend([a] * len(hits))
        jj.extend(hits.tolist())
    i, j = np.asarray(ii, dtype=int), np.asarray(jj, dtype=int)
    top = residual[i] * residual[j]
    low = (residual[i]**2 + residual[j]**2) / 2
    return i, j, top, low


def validate(j, top, low, ratio, budget=100):
    """Minimum sum(top - ratio*low), reweighted by surviving group size."""
    j, top, low = np.asarray(j), np.asarray(top), np.asarray(low)
    if not (j.ndim == top.ndim == low.ndim == 1 and len(j) == len(top) == len(low)):
        raise ValueError("inputs must be equally sized one-dimensional arrays")
    if budget < 0 or int(budget) != budget:
        raise ValueError("budget must be a nonnegative integer")
    budget = min(int(budget), len(j))
    dp = np.full(budget + 1, np.inf)
    dp[0] = 0.0
    for group in np.unique(j):
        terms = np.sort(top[j == group] - ratio * low[j == group])
        n = len(terms)
        cumulative = np.r_[0.0, np.cumsum(terms)]
        new = np.full_like(dp, np.inf)
        for deleted in range(min(n, budget) + 1):
            keep = n - deleted
            value = cumulative[keep] / keep if keep else 0.0
            new[deleted:] = np.minimum(new[deleted:], dp[:budget + 1 - deleted] + value)
        dp = new
    return float(np.min(dp))
