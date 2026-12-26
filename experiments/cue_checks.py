"""Independent aggregate checks for CR-04. Never prints row or dive identifiers."""
from itertools import permutations

import numpy as np
from scipy.optimize import linprog, minimize, root
from scipy.special import expit, log_expit


def separation(X, y, groups, cue):
    # With the full rival design a separating direction could also signal instability
    # for a smaller subset of columns. An all-zero margin is not separation.
    for group in ("pooled", *sorted(set(groups))):
        for use_cue in (False, True):
            mask = ((groups != group) & (use_cue | ~cue))
            cols = X[mask]
            scale = cols.std(0)
            scale[scale == 0] = 1.
            A = np.column_stack((np.ones(len(cols)),(cols-cols.mean(0))/scale))
            signed = A * (2*y[mask]-1)[:, None]
            result = linprog(-signed.sum(0), A_ub=-signed, b_ub=np.zeros(len(A)),
                             bounds=(-1,1), method="highs")
            assert result.success and (-result.fun < 1e-7 or -result.fun > 1e-5)
            if -result.fun < 1e-7:
                kind = "none"
            else:
                margins = signed @ result.x
                assert min(margins) > -1e-6
                full = linprog(np.zeros(A.shape[1]), A_ub=-signed, b_ub=-np.ones(len(A)),
                               bounds=(None,None),method="highs")
                assert full.status in (0,2)
                kind = "complete" if full.success else "quasi"
            print("unpenalized separation", group, "incl exposed" if use_cue else "noncue", kind)


def verify(X, y, groups, cue, elapsed, dive, values, parts, matched, pred):
    """Check pooled cell rates, all Shapley paths, and held-out ridge fits.

    Pooled control support is required. Agreement uses absolute tolerances of
    1e-10 (empirical and Shapley), 2e-6 (probabilities and model endpoint).
    Raises on mismatch, nonconvergence or a degenerate training outcome.
    """
    X = np.asarray(X, float)
    y, groups, cue, elapsed, dive = map(np.asarray, (y, groups, cue, elapsed, dive))
    values, parts, matched, pred = map(lambda a: np.asarray(a, float), (values, parts, matched, pred))
    n = len(y)
    assert X.shape == (n, 13) and all(a.shape == (n,) for a in (groups, cue, elapsed, dive, matched, pred))
    assert values.shape == (128,) and parts.shape == (7,)
    assert np.isfinite(X).all() and np.isfinite(elapsed).all() and np.isfinite(values).all()
    assert np.isin(y, [0, 1]).all() and np.isin(cue, [0, 1]).all()
    cue = cue.astype(bool)
    assert np.isnan(matched[~cue]).all() and np.isfinite(matched[cue]).all()
    assert np.isfinite(pred).all() and ((pred >= 0) & (pred <= 1)).all()

    # Accumulate counts separately from the caller's rate calculation.
    cells = np.column_stack((np.floor(elapsed / 30), np.floor(X[:, 0] / 50))).astype(int)
    totals, starts = {}, {}
    for i in np.flatnonzero(~cue):
        k = tuple(cells[i])
        totals[k] = totals.get(k, 0) + 1
        starts[k] = starts.get(k, 0) + int(y[i])
    check = np.full(n, np.nan)
    absent = zero = 0
    for i in np.flatnonzero(cue):
        k = tuple(cells[i])
        absent += k not in totals
        zero += k in totals and starts[k] == 0
        check[i] = starts.get(k, 0) / totals[k] if k in totals else 0.0
    np.testing.assert_allclose(check, matched, atol=1e-10, rtol=0, equal_nan=True)
    print(f"Pooled matched: sum={np.nansum(check):.9f} | cue rows without controls={absent} | with controls but zero starts={zero}")
    assert absent == 0, "cue rows lack pooled control support"

    paths = np.zeros(7)
    for order in permutations(range(7)):
        mask = 0
        for j in order:
            next_mask = mask | (1 << j)
            paths[j] += values[next_mask] - values[mask]
            mask = next_mask
    paths /= 5040
    np.testing.assert_allclose(paths, parts, atol=1e-10, rtol=0)
    np.testing.assert_allclose(paths.sum(), values[-1] - values[0], atol=1e-10, rtol=0)
    print("All 5040 decomposition paths agree | efficiency error=", abs(paths.sum() - values[-1] + values[0]))

    separation(X,y,groups,cue)
    independent = np.empty(n)
    outside = np.zeros(n, bool)
    supports = []
    worst_grad = 0.0
    for g in np.unique(groups):
        tr, te = groups != g, groups == g
        assert tr.any() and te.any() and 0 < y[tr].sum() < tr.sum(), "degenerate training outcome"
        supports.append((int((tr & cue).sum()), int(y[tr & cue].sum()),
                         int((tr & ~cue).sum()), int(y[tr & ~cue].sum())))
        mu, sd = X[tr].mean(axis=0), X[tr].std(axis=0)
        sd[sd == 0] = 1
        A = np.column_stack((np.ones(tr.sum()), (X[tr] - mu) / sd))
        B = np.column_stack((np.ones(te.sum()), (X[te] - mu) / sd))

        def objective(w):
            z = A @ w
            return float(-np.sum(y[tr] * log_expit(z) + (1 - y[tr]) * log_expit(-z)) + .5 * (w[1:] @ w[1:]))

        def gradient(w):
            grad = A.T @ (expit(A @ w) - y[tr])
            grad[1:] += w[1:]
            return grad

        def hessian(w):
            p = expit(A @ w)
            h = A.T @ (A * (p * (1 - p))[:, None])
            h[1:, 1:] += np.eye(X.shape[1])
            return h

        result = minimize(objective, np.zeros(A.shape[1]), jac=gradient, hess=hessian,
                          method="trust-exact", options={"gtol": 1e-9, "maxiter": 500})
        if not result.success:
            print("Initial trust-region warning", result.message, "max gradient", f"{max(abs(gradient(result.x))):.3g}")
        # Directly solve the same estimating equations in every fold. The objective
        # can cease to change at machine precision before the score is stationary.
        solved = root(gradient, result.x, jac=hessian, method="lm",
                      options={"ftol":1e-13,"xtol":1e-13,"gtol":1e-13,"maxiter":250})
        grad_norm = float(np.max(np.abs(gradient(solved.x))))
        worst_grad = max(worst_grad, grad_norm)
        assert solved.success and np.isfinite(solved.x).all()
        assert objective(solved.x) <= result.fun + 1e-9
        assert np.isfinite(result.fun) and grad_norm < 1e-7, "independent solver did not converge"
        independent[te] = expit(B @ solved.x)
        outside[te] = ((X[te] < X[tr].min(axis=0)) | (X[te] > X[tr].max(axis=0))).any(axis=1)
    np.testing.assert_allclose(independent, pred, atol=2e-6, rtol=0)
    np.testing.assert_allclose(independent[cue].sum(), values[127], atol=2e-6, rtol=0)
    print(f"Independent held-out solver: max difference={np.max(np.abs(independent-pred)):.3g} | max gradient={worst_grad:.3g}")
    print(f"Training support ranges across folds (cue rows, cue starts, no-cue rows, no-cue starts): {np.min(supports, axis=0).tolist()} to {np.max(supports, axis=0).tolist()}")
    print(f"Cue rows outside a training feature range: {int((cue & outside).sum())} | predicted sum={independent[cue & outside].sum():.9f}")

    # Dives are aggregated without emitting their identities or individual values.
    sums, stop_m, stop_p = [], 0.0, 0.0
    for d in np.unique(dive[cue]):
        mask = cue & (dive == d)
        sums.append(float(independent[mask].sum()))
        stop_m += 1 - np.prod(1 - check[mask])
        stop_p += 1 - np.prod(1 - independent[mask])
    largest = max(sums, default=0.0)
    total = float(independent[cue].sum())
    print(f"Largest dive sum={largest:.9f} | sum after removal={total-largest:.9f} | stop-at-first matched={stop_m:.9f}, rival={stop_p:.9f}")
    return {"matched_sum": float(np.nansum(check)), "rival_sum": total,
            "largest_dive_sum": largest, "stop_matched": float(stop_m),
            "stop_rival": float(stop_p), "out_of_range_rows": int((cue & outside).sum())}
