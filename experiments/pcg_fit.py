"""Independent centered-ellipsoid calibration gate check; reads derived loud tables only."""
import argparse
import csv
import gzip
from pathlib import Path

import numpy as np


def fit(points):
    x, y, z = points.T
    design = np.column_stack((x*x, y*y, z*z, 2*x*y, 2*x*z, 2*y*z))
    weights = np.ones(len(points))
    for _ in range(60):
        weighted = design * weights[:, None]
        gram = weighted.T @ weighted
        if not np.isfinite(gram).all() or np.linalg.cond(gram) > 1e10:
            raise ValueError("ill-conditioned weighted normal equations")
        coefficients = np.linalg.solve(gram, weighted.T @ weights)
        weights = 1 / (1 + ((design @ coefficients - 1) / 0.04)**2)
    c = coefficients
    matrix = np.array([[c[0], c[3], c[4]], [c[3], c[1], c[5]], [c[4], c[5], c[2]]])
    eigenvalues = np.linalg.eigvalsh(matrix)
    miss = np.abs(np.sqrt(np.maximum(design @ c, 0)) - 1)
    axes = 1 / np.sqrt(np.maximum(eigenvalues, 1e-9))[::-1]
    return miss, axes


def self_test():
    rng = np.random.default_rng(924)
    unit = rng.normal(size=(1000, 3))
    unit /= np.linalg.norm(unit, axis=1)[:, None]
    miss, axes = fit(unit * np.array([0.8, 1.1, 1.4]))
    if not np.allclose(axes, [0.8, 1.1, 1.4], atol=1e-10) or np.max(miss) > 1e-10:
        raise AssertionError("synthetic ellipsoid reconstruction failed")
    try:
        fit(np.ones((20, 3)))
    except ValueError:
        pass
    else:
        raise AssertionError("ill-conditioned input accepted")
    print("synthetic self-test passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, help="path to pacific-boxes directory")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.path is None:
        parser.error("PATH_TO_PACIFIC_BOXES is required")
    files = sorted((args.path / "gate").glob("loud-*.csv.gz"))
    if not files:
        parser.error("no gate/loud-PLACE.csv.gz files found")
    for path in files:
        with gzip.open(path, "rt", newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        if not rows:
            raise ValueError(f"empty table: {path.name}")
        points = np.array([[float(row[k]) for k in ("x", "y", "z")] for row in rows])
        if not np.isfinite(points).all():
            raise ValueError(f"non-finite coordinates: {path.name}")
        miss, axes = fit(points)
        count = int(np.count_nonzero(miss < 0.08))
        share = count / len(rows)
        place = path.name[len("loud-"):-len(".csv.gz")]
        print(f"{place}: clicks={len(rows)} stretches={len({r['stretch'] for r in rows})} "
              f"within_8pct={count}/{len(rows)} ({share:.8%}) pass_95pct={share >= 0.95} "
              f"median_abs_miss={np.median(miss):.10g} axes={axes.tolist()} "
              f"nearest_cutoff_distance={np.min(np.abs(miss - 0.08)):.10g}")


if __name__ == "__main__":
    main()
