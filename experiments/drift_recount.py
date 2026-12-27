"""Independent integer/rational recount of the preregistered drift statistic."""

from collections import defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from random import Random
from statistics import fmean


def check(rows, delta):
    """Return run gains, positive-run count, bootstrap bound, drop-run minimum."""
    assert all(abs(v) < 50000 for v in delta.values())
    by_date = defaultdict(list)
    for row in rows:
        rec, file, m = row["rec"], row["file"], row["m"]
        b, c = row["B"], row["C"]
        correction = (delta.get((rec, file, m + 4, b), 0)
                      - delta.get((rec, file, m + 4, c), 0)
                      - delta.get((rec, file, m + 3, b), 0)
                      + delta.get((rec, file, m + 3, c), 0))
        value = (row["later"] * 100000 + correction + 180000000) % 360000000 - 180000000
        y = Fraction(1, 2) if value == 0 else Fraction(int(value > 0))
        early = row["early"]
        p = Fraction(1, 2) + Fraction((early > 0) - (early < 0), 10)
        full = p + Fraction(row["vote"], 20)
        by_date[row["date"]].append((y - p) ** 2 - (y - full) ** 2)

    dates = sorted(by_date)
    days = [datetime.strptime(date, "%Y%m%d").date() for date in dates]
    gains = [sum(by_date[date], Fraction()) / len(by_date[date]) for date in dates]
    runs = [[i] for i in range(len(dates)) if i == 0 or days[i] - days[i - 1] != timedelta(days=1)]
    for i in range(1, len(dates)):
        if days[i] - days[i - 1] == timedelta(days=1):
            # The run containing the preceding date is the last one starting no later than i.
            next(run for run in reversed(runs) if run[0] <= i).append(i)

    assert len(runs) == 15
    exact_runs = [sum((gains[i] for i in run), Fraction()) / len(run) for run in runs]
    run_means = list(map(float, exact_runs))
    rng = Random(3245)
    boot = sorted(fmean(rng.choices(run_means, k=len(runs))) for _ in range(20000))
    leave_one = []
    for dropped in range(len(runs)):
        remaining = exact_runs[:dropped] + exact_runs[dropped + 1:]
        leave_one.append(sum(remaining, Fraction()) / len(remaining))
    return tuple(run_means), sum(g > Fraction(1, 10**12) for g in exact_runs), boot[499], float(min(leave_one))


if __name__ == "__main__":
    fixture = [dict(rec="r", file="f", date=(datetime(2024, 1, 1) + timedelta(days=2 * day)).strftime("%Y%m%d"), m=0,
                    B=1, C=2, early=1, vote=1, later=1) for day in range(15)]
    values, wins, lower, dropped = check(fixture, {})
    assert len(values) == 15 and all(abs(x - 0.0375) < 1e-12 for x in values)
    assert wins == 15 and abs(lower - 0.0375) < 1e-12 and abs(dropped - 0.0375) < 1e-12
    for row in fixture:
        row["later"] = 0
    values, wins, _, _ = check(fixture, {("r", "f", 4, 1): -1})
    assert wins == 0 and all(abs(x + 0.0625) < 1e-12 for x in values)
    print("synthetic checks passed")
