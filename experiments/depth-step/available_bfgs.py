"""Independent FL38 verifier, written from availability-plan.md alone.

Only NumPy arrays supplied by the caller are used; no data or file access.
NumPy-only BFGS fits the frozen, file-weighted ridge logistic objective.
"""

import numpy as np


def expit(x):
    return np.exp(-np.logaddexp(0.0, -x))


def _bfgs(objective, initial):
    """Inverse-BFGS with Armijo backtracking; no Newton/Hessian solve."""
    beta = initial.copy()
    value, gradient = objective(beta)
    inverse = np.eye(len(beta))
    for iteration in range(4000):
        if np.max(np.abs(gradient)) < 5e-11:
            return beta
        direction = -inverse @ gradient
        descent = float(gradient @ direction)
        if not np.isfinite(descent) or descent >= 0:
            inverse = np.eye(len(beta))
            direction = -gradient
            descent = -float(gradient @ gradient)
        step = 1.0
        for _ in range(80):
            candidate = beta + step * direction
            new_value, new_gradient = objective(candidate)
            # At floating-point loss resolution, accept genuine gradient
            # improvement within roundoff of the objective.
            roundoff = 8 * np.finfo(float).eps * max(1.0, abs(value))
            armijo = new_value <= value + 1e-4 * step * descent
            resolved = (abs(new_value-value) <= roundoff and
                        np.max(np.abs(new_gradient)) < np.max(np.abs(gradient)))
            if np.isfinite(new_value) and (armijo or resolved):
                break
            step *= 0.5
        else:
            break
        displacement = candidate - beta
        change = new_gradient - gradient
        curvature = float(change @ displacement)
        if curvature > 1e-14 * np.linalg.norm(change) * np.linalg.norm(displacement):
            rho = 1.0 / curvature
            transform = np.eye(len(beta)) - rho * np.outer(displacement, change)
            inverse = transform @ inverse @ transform.T + rho * np.outer(displacement, displacement)
            inverse = (inverse + inverse.T) * 0.5
        beta, value, gradient = candidate, new_value, new_gradient
    return beta


def _weights(groups, n):
    groups = np.asarray(groups)
    if groups.ndim != 1 or len(groups) != n or n == 0:
        raise ValueError("File labels must be a nonempty vector matching rows")
    _, inverse, counts = np.unique(groups, return_inverse=True, return_counts=True)
    return 1.0 / (len(counts) * counts[inverse])


def _fit_predict(x, y, weights, evaluation):
    # Training-only, file-weighted population standardization.
    mean = weights @ x
    centered = x - mean
    variance = weights @ (centered * centered)
    # Explicit equality handles constants even if mean rounding is imperfect.
    varying = np.any(x != x[0], axis=0)
    keep = varying & (variance > 0.0)
    scale = np.sqrt(variance[keep])
    z = np.column_stack((np.ones(len(x)), centered[:, keep] / scale))
    ze = np.column_stack((np.ones(len(evaluation)),
                          (evaluation[:, keep] - mean[keep]) / scale))
    penalty = np.full(z.shape[1], 0.01)
    penalty[0] = 0.0

    def objective(beta):
        eta = z @ beta
        loss = weights @ (np.logaddexp(0.0, eta) - y * eta)
        loss += 0.5 * np.dot(penalty * beta, beta)
        gradient = z.T @ (weights * (expit(eta) - y)) + penalty * beta
        return float(loss), gradient

    rate = float(weights @ y)
    if not 0.0 < rate < 1.0:
        raise ValueError("Unpenalized intercept has no finite optimum for one-class training")
    initial = np.zeros(z.shape[1])
    initial[0] = np.log(rate) - np.log1p(-rate)
    beta = _bfgs(objective, initial)
    residual = float(np.max(np.abs(objective(beta)[1])))
    if not np.isfinite(residual) or residual >= 1e-8:
        raise RuntimeError(f"Independent optimizer gradient {residual:.3g} exceeds plan tolerance")
    return expit(ze @ beta)


def alternative(x_train, y_train, train_files, x_eval, y_eval, eval_files):
    """Return base/augmented probabilities and file-weighted Brier improvement.

    The final input column is companion depth. All preceding columns form
    the base. Each split gets its own equal-file/equal-within-file weights.
    Evaluation outcomes affect only the returned Brier gain, never fitting.
    """
    xt = np.asarray(x_train, dtype=np.float64)
    xe = np.asarray(x_eval, dtype=np.float64)
    yt = np.asarray(y_train, dtype=np.float64)
    ye = np.asarray(y_eval, dtype=np.float64)
    if xt.ndim != 2 or xe.ndim != 2 or xt.shape[1] < 1 or xt.shape[1] != xe.shape[1]:
        raise ValueError("X arrays must be 2D with matching columns including companion depth")
    if yt.shape != (len(xt),) or ye.shape != (len(xe),):
        raise ValueError("Targets must be 1D and match their respective rows")
    if not all(np.all(np.isfinite(a)) for a in (xt, xe, yt, ye)):
        raise ValueError("Inputs must be finite; missing values require prior plan-defined assembly")
    if not np.all((yt == 0) | (yt == 1)) or not np.all((ye == 0) | (ye == 1)):
        raise ValueError("Targets must be binary")
    wt = _weights(train_files, len(xt))
    we = _weights(eval_files, len(xe))
    pb = _fit_predict(xt[:, :-1], yt, wt, xe[:, :-1])
    pa = _fit_predict(xt, yt, wt, xe)
    gain = float(we @ ((ye - pb) ** 2 - (ye - pa) ** 2))
    return pb, pa, gain
