"""Independent checks of event-connected groups and penalized conditional fit."""
from collections import defaultdict, deque

import numpy as np
from scipy.optimize import minimize


def components(dates, wearers):
    """Return event-index components connected by a shared date or wearer."""
    if len(dates) != len(wearers):
        raise ValueError("dates and wearers must have equal lengths")
    by_date, by_wearer = defaultdict(list), defaultdict(list)
    for i, (date, wearer) in enumerate(zip(dates, wearers)):
        by_date[date].append(i)
        by_wearer[wearer].append(i)
    seen = set()
    result = []
    for start in range(len(dates)):
        if start in seen:
            continue
        queue = deque([start])
        seen.add(start)
        group = []
        while queue:
            i = queue.popleft()
            group.append(i)
            # Each key needs expanding only once, even for large components.
            neighbors = by_date.pop(dates[i], []) + by_wearer.pop(wearers[i], [])
            for j in neighbors:
                if j not in seen:
                    seen.add(j)
                    queue.append(j)
        result.append(tuple(sorted(group)))
    return result


def fit(D):
    """Return the first coefficient of the unit-ridge conditional likelihood.

    D contains (date, risk-set Counter, observed covariates) for each event.
    Repeated covariate rows in a risk set are represented by their counts.
    """
    if not D:
        raise ValueError("at least one event is required")
    rows, counts, starts, observed = [], [], [], []
    for _, risk, case in D:
        if not risk:
            raise ValueError("risk sets must be nonempty")
        starts.append(len(rows))
        for covariates, multiplicity in risk.items():
            if multiplicity <= 0 or int(multiplicity) != multiplicity:
                raise ValueError("risk-set multiplicities must be positive integers")
            rows.append(covariates)
            counts.append(multiplicity)
        observed.append(case)
    X = np.asarray(rows, dtype=float)
    Y = np.asarray(observed, dtype=float)
    if X.shape != (len(rows), 5) or Y.shape != (len(D), 5):
        raise ValueError("covariates must have length five")
    starts = np.asarray(starts, dtype=int)
    log_counts = np.log(np.asarray(counts, dtype=float))
    observed_sum = Y.sum(axis=0)

    def objective(beta):
        z = X @ beta + log_counts
        maxima = np.maximum.reduceat(z, starts)
        weights = np.exp(z - np.repeat(maxima, np.diff(np.r_[starts, len(z)])))
        totals = np.add.reduceat(weights, starts)
        value = np.sum(maxima + np.log(totals)) - observed_sum @ beta + 0.5 * (beta @ beta)
        weighted_sum = np.add.reduceat(weights[:, None] * X, starts, axis=0)
        gradient = (weighted_sum / totals[:, None]).sum(axis=0) - observed_sum + beta
        return value, gradient

    result = minimize(objective, np.zeros(5), jac=True, method="BFGS",
                      options={"gtol": 1e-8, "maxiter": 1000})
    # BFGS can report precision loss after reaching an accurate solution.
    if not result.success and np.linalg.norm(result.jac, ord=np.inf) > 1e-5:
        raise RuntimeError(f"conditional fit failed: {result.message}")
    return float(result.x[0])
