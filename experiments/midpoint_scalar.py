"""Independent scalar replay of the frozen midpoint decision."""

from itertools import product
from statistics import mean


def decision(mp, scores, forecasts, y):
    if len(scores) != len(y):
        raise ValueError("outcomes must align with scores")
    if not scores:
        raise ValueError("scores must not be empty")

    def errors(indices, model):
        days = {}
        for i in indices:
            g = scores[i]
            days.setdefault(g.b.day, []).append(abs(forecasts[g][model] - y[i]) / 1000)
        return mean(mean(values) for values in days.values())

    all_rows = list(range(len(scores)))
    days = sorted({g.b.day for g in scores})
    daily = []
    for day in days:
        rows = [i for i, g in enumerate(scores) if g.b.day == day]
        daily.append(errors(rows, "history") - errors(rows, "midpoint"))
    gain = mean(daily)
    midpoint = errors(all_rows, "midpoint")
    if gain <= 0 or midpoint >= errors(all_rows, "reverse"):
        return "retire", gain
    if gain < 2 or midpoint >= errors(all_rows, "repeat") or len(days) < 2:
        return "inconclusive", gain
    if any(mean(daily[:i] + daily[i + 1:]) <= 0 for i in range(len(days))):
        return "inconclusive", gain
    flips = sum(sum(s * d for s, d in zip(signs, daily)) >= sum(daily) - 1e-10
                for signs in product((-1, 1), repeat=len(days)))
    if flips / (2 ** len(days)) > 0.05:
        return "inconclusive", gain
    rotated = [i for i, g in enumerate(scores) if "rotated" in forecasts[g]]
    if not rotated or errors(rotated, "midpoint") >= errors(rotated, "rotated"):
        return "inconclusive", gain
    subsets = (
        [i for i, g in enumerate(scores) if g.single],
        [i for i, g in enumerate(scores) if 0.75 * g.p - g.x >= 50_000],
        [i for i, g in enumerate(scores) if not mp.echo(g)],
    )
    for rows in subsets:
        if len(rows) < 10 or errors(rows, "history") <= errors(rows, "midpoint"):
            return "inconclusive", gain
    return "candidate", gain
