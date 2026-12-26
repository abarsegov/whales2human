"""Read-only held-out scoring; no fitting, file loading, or model selection.

Truth is used only here, after the caller has frozen all projections. The same
switched-family change marks score both placebo families. Steps never cross
sequence boundaries. ROC AUC assigns half credit to tied scores.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from sklearn.metrics import roc_auc_score
from s4_curvature import score


METHODS = (
    "H_time", "D_time", "H_perm", "D_perm", "H_decode", "D_decode",
    "H_shift", "D_shift", "spectral",
)
INPUT_VIEWS = ("clean", "earlier", "receiver", "added")
VIEWS = ("clean", "same_three", "earlier", "receiver", "added")
POSITIONS = np.array([2, 12, 22])


def _array(value, shape, label):
    """Validate a real finite array without changing caller-owned storage."""
    x = np.asarray(value)
    if x.shape != shape or x.dtype.kind not in "fiu":
        raise ValueError(f"Invalid shape or numeric dtype: {label}")
    x = x.astype(np.float64, copy=False)
    if not np.isfinite(x).all():
        raise ValueError(f"Nonfinite projection: {label}")
    return x


def _auc(x, target):
    with np.errstate(over="raise", invalid="raise"):
        steps = np.sum(np.diff(x, axis=1) ** 2, axis=2)
    if not np.isfinite(steps).all():
        raise ValueError("Nonfinite squared step sizes")
    value = float(roc_auc_score(target.ravel(), steps.ravel()))
    if not np.isfinite(value):
        raise ValueError("Nonfinite AUC")
    return value


def evaluate(projected, truth):
    """Return JSON-safe prespecified diagnostics for all 16 held-out triplets.

    ``projected[method][family, index, view]`` must contain all four input views.
    Clean arrays have shape (25, 40, d); other views have shape (3, 40, d).
    Time/permutation projections have d=2, all others d=4. ``truth[index]``
    contains integer octants of shape (25, 40). Missing, extra, malformed, or
    nonfinite inputs fail; a target with only one class also fails. Undefined
    curvature S/R and abstaining predictions retain the reference scorer's None.
    """
    if set(projected) != set(METHODS) or set(truth) != set(range(16)):
        raise ValueError("Incomplete or unexpected methods/truth records")
    targets = {}
    for i in range(16):
        marks = np.asarray(truth[i])
        if (marks.shape != (25, 40) or marks.dtype.kind not in "iu"
                or np.any(marks < 0) or np.any(marks > 7)):
            raise ValueError(f"Invalid octant truth: {i}")
        changes = marks[:, 1:] != marks[:, :-1]
        for view in VIEWS:
            target = changes if view == "clean" else changes[POSITIONS]
            if np.unique(target).size != 2:
                raise ValueError(f"Undefined AUC target: {i}/{view}")
            targets[i, view] = target

    expected = {(f, i, v) for f in range(3) for i in range(16)
                for v in INPUT_VIEWS}
    result = {}
    for method in METHODS:
        records = projected[method]
        if set(records) != expected:
            raise ValueError(f"Incomplete or unexpected projection records: {method}")
        dimensions = 2 if method.endswith(("_time", "_perm")) else 4
        confusion = [[0] * 4 for _ in range(3)]
        rows = []
        triplets = 0
        for i in range(16):
            row = dict(i=i, pred=[], S=[], R=[], auc={v: [] for v in VIEWS})
            for f in range(3):
                arrays = {
                    view: _array(records[f, i, view],
                                 (25 if view == "clean" else 3, 40, dimensions),
                                 f"{method}/{f}/{i}/{view}")
                    for view in INPUT_VIEWS
                }
                with np.errstate(over="raise", invalid="raise", divide="raise"):
                    diagnostic = score(arrays["clean"])
                for key in ("V", "S", "R"):
                    value = diagnostic[key]
                    if value is not None and not np.isfinite(value).all():
                        raise ValueError(f"Nonfinite curvature diagnostic: {method}/{f}/{i}")
                pred = diagnostic["pred"]
                if pred not in (0, 1, 2, None):
                    raise ValueError("Unexpected curvature prediction")
                row["pred"].append(None if pred is None else int(pred))
                for key in ("S", "R"):
                    value = diagnostic[key]
                    row[key].append(None if value is None else float(value))
                confusion[f][3 if pred is None else pred] += 1
                arrays["same_three"] = arrays["clean"][POSITIONS]
                for view in VIEWS:
                    row["auc"][view].append(_auc(arrays[view], targets[i, view]))
            triplets += int(row["pred"] == [0, 1, 2])
            rows.append(row)

        change = {}
        for view in VIEWS:
            values = np.asarray([row["auc"][view] for row in rows])
            wins = ((values[:, 0] > .5) & (values[:, 0] > values[:, 1])
                    & (values[:, 0] > values[:, 2]))
            change[view] = dict(
                auc=np.median(values, axis=0).tolist(),
                delta=float(np.median(values[:, 0] - values[:, 1])),
                wins=int(wins.sum()),
            )
        result[method] = dict(
            summary=dict(confusion=confusion, triplets=triplets, change=change),
            rows=rows,
        )
    return result
