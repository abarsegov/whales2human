"""Independent penalized conditional-logit contrast check for WJ-04."""

import numpy as np
from scipy.optimize import minimize, root


def fit(sets):
    """Return b[0] - b[1], counting every row in every risk set once.

    Each element is (tag, rows, cluster); rows[0] is the observed event.
    Tag and cluster do not enter this point fit.
    """
    sets = list(sets)
    if not sets:
        raise ValueError("at least one risk set is required")
    arrays = []
    for _, rows, _ in sets:
        x = np.asarray(rows, dtype=np.float64)
        if x.ndim != 2 or x.shape[1] != 6 or x.shape[0] == 0:
            raise ValueError("each risk set must have one or more six-element rows")
        if not np.isfinite(x).all():
            raise ValueError("risk-set covariates must be finite")
        arrays.append(x)
    lengths = np.array([len(x) for x in arrays], dtype=np.intp)
    starts = np.r_[0, np.cumsum(lengths)[:-1]]
    x = np.concatenate(arrays)
    observed_sum = x[starts].sum(axis=0)

    def objective(beta):
        scores = np.einsum("ij,j->i", x, beta)
        maxima = np.maximum.reduceat(scores, starts)
        weights = np.exp(scores - np.repeat(maxima, lengths))
        totals = np.add.reduceat(weights, starts)
        probabilities = weights / np.repeat(totals, lengths)
        value = (maxima + np.log(totals)).sum() - observed_sum @ beta
        value += 0.5 * (beta @ beta)
        gradient = np.einsum("i,ij->j", probabilities, x) - observed_sum + beta
        return value, gradient

    result = minimize(objective, np.zeros(6), jac=True, method="BFGS",
                      options={"gtol": 1e-9, "maxiter": 250})
    beta = result.x
    # BFGS can report precision loss near the optimum; check the score directly.
    if not np.isfinite(beta).all() or np.max(np.abs(objective(beta)[1])) > 1e-7:
        retry = root(lambda b: objective(b)[1], beta, method="hybr",
                     options={"xtol": 1e-10, "maxfev": 500})
        beta = retry.x
    if not np.isfinite(beta).all() or np.max(np.abs(objective(beta)[1])) > 1e-7:
        raise RuntimeError("independent conditional-logit fit did not converge")
    return float(beta[0] - beta[1])
