"""EREF-02. Common 60-second displacements without sensitivity to a constant offset."""
from math import dist, hypot, isclose
from statistics import median
import sys

from echo_reference import read, sub


def middle(values):
    ordered = sorted(values)
    n = len(values)
    m = (ordered[(n-1)//2]+ordered[n//2])/2
    assert isclose(median(values), m, abs_tol=1e-10)
    return m


def evaluate(name, starts, tracks, reference, residual):
    if not starts:
        raise RuntimeError("No common endpoints")
    a, b, stationary = [], [], []
    moved = {t: (x-31.25, y+49.75) for t, (x, y) in reference.items()}
    for t in starts:
        u = t+60
        truth = sub(reference[u], reference[t])
        stationary.append(hypot(*truth))
        for key, values in (("echo", a), ("corrected", b)):
            estimate = sub(tracks[key][u], tracks[key][t])
            err = dist(estimate, truth)
            check = dist(residual[key][u], residual[key][t])
            again = dist(estimate, sub(moved[u], moved[t]))
            assert abs(err-check) < 1e-9 and abs(err-again) < 1e-9
            values.append(err)
    before, after, still = map(middle, (a, b, stationary))
    wins = sum(y < x-1e-9 for x, y in zip(a, b))
    ties = sum(abs(x-y) <= 1e-9 for x, y in zip(a, b))
    def verdict(tol):
        return (after+tol <= 2*(before-tol)/3 and after+tol < still-tol,
                after+tol < before-tol and after+tol < still-tol)
    print(name, len(starts), wins, ties, len(a)-wins-ties,
          *(f"{x:.6f}" for x in (before, after, still, 100*(1-after/before))),
          *map(int, (*verdict(0.), *verdict(1.6))))
    return (len(starts) >= 5, *verdict(0.), *verdict(1.6))


def main(path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tracks, reference, residual = read(path, False)
    joint = set(tracks['echo']) & set(tracks['corrected'])
    starts = sorted(t for t in joint if t+60 in joint)
    flagged = {895, 1195}
    panels = {"all": starts, "no-flagged-endpoints": [t for t in starts if not {t, t+60} & flagged]}
    phases = {f"phase-{s}": [t for t in starts if (t-s) % 60 == 0] for s in (615, 635, 655)}
    assert sorted(sum(phases.values(), [])) == starts
    panels.update(phases)
    print("panel n wins ties losses median echo/corrected/stationary (m), reduction (%),",
          "two-thirds and better (printed then robust to rounding)")
    verdicts = [evaluate(name, panel, tracks, reference, residual) for name, panel in panels.items()]
    tests = [all(col) for col in zip(*verdicts)]
    print("coverage, two-thirds, better, robust two-thirds, robust better", *tests)
    print("Matched times, shifted reference, residual differences and medians checked.")


if __name__ == "__main__":
    main(sys.argv[1])
