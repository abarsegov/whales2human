"""Independent ridge-logistic reference for the cue-or-grid audit."""

import numpy as np
from scipy.optimize import minimize, root
from scipy.special import expit


def probabilities(x_train, y_train, x_test):
    """Fit sum-loss logistic regression with unit slope penalty, and predict."""
    x_train = np.asarray(x_train, dtype=float)
    y_train = np.asarray(y_train, dtype=float)
    x_test = np.asarray(x_test, dtype=float)
    if (x_train.ndim != 2 or x_test.ndim != 2 or y_train.ndim != 1
            or x_train.shape[0] != y_train.size or not y_train.size
            or x_train.shape[1] != x_test.shape[1]
            or not np.isfinite(x_train).all() or not np.isfinite(x_test).all()
            or not np.isfinite(y_train).all()
            or not np.isin(y_train, (0, 1)).all()):
        raise ValueError("Expected finite compatible matrices and binary labels")
    if np.unique(y_train).size != 2:
        raise ValueError("An unpenalized intercept requires both label classes")
    mean = x_train.mean(axis=0)
    scale = x_train.std(axis=0, ddof=0)
    scale = np.where(scale == 0, 1, scale)
    train = np.column_stack((np.ones(y_train.size), (x_train - mean) / scale))
    test = np.column_stack((np.ones(x_test.shape[0]), (x_test - mean) / scale))
    penalty = np.ones(train.shape[1])
    penalty[0] = 0

    def score(beta):
        return train.T @ (expit(train @ beta) - y_train) + penalty * beta

    def objective(beta):
        z = train @ beta
        return np.logaddexp(0, z).sum() - y_train @ z + 0.5 * np.dot(penalty * beta, beta)

    def jacobian(beta):
        p = expit(train @ beta)
        return train.T @ ((p * (1 - p))[:, None] * train) + np.diag(penalty)

    initial = minimize(objective, np.zeros(train.shape[1]), jac=score,
                       method="BFGS", options={"gtol": 1e-10, "maxiter": 2000})
    refined = root(score, initial.x, jac=jacobian, method="hybr",
                   options={"xtol": 1e-12})
    beta = refined.x
    if not np.isfinite(beta).all() or np.max(np.abs(score(beta))) > 1e-8:
        raise RuntimeError("Independent logistic optimization did not converge")
    return expit(test @ beta)
