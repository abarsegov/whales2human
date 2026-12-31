"""FL221. Compare all identifiers and predictions in memory, print only aggregates."""

from pathlib import Path
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import counts
import history
import independent
import increment


def index(rows):
    return {tuple(a.line for a in seq) for seq in rows}


def compare(rows, external=None):
    groups, target, model, cue = increment.inputs(rows)
    matches = history.pairs(rows)
    if external is not None:
        assert len(external) == len(matches)
    base, _ = counts.fits(model["parent"], target, groups)
    current, params = counts.fits(np.column_stack([model["parent"], cue]), target, groups)
    slopes = dict(zip(sorted(set(groups)), params[:, -1]))
    errors, differences = [], []
    for i, seq in matches.items():
        h, p, o, t = seq
        old = current[i]+slopes[groups[i]]*(h.slope-o.slope)
        forecast = np.array([base[i], current[i], old])
        if external is not None:
            other = external[tuple(a.line for a in seq)]
            differences.append(max(abs(forecast-other)))
        errors.append((target[i]-forecast)**2)
    if external is not None:
        assert max(differences) < 1e-9
        print("triple sets, quadruples and three predictions verified", len(rows), len(errors))
    return np.array(errors)


def gains(e):
    a, b, c = e.sum(axis=0)
    return 100*(1-b/a), 100*(1-b/c)


def main():
    links = subprocess.check_output(["git", "cat-file", "blob", counts.LINKS])
    panels = counts.panels()
    for label in ("screen", "strict"):
        rows = panels[label]
        triples, predicted = independent.rebuild(Path(sys.argv[1]), links, strict=label == "strict")
        assert triples == index(rows) and len(rows) == len(triples)
        errors = compare(rows, predicted)
        base, current, old = errors.T
        delta = old-current
        pos = sorted(delta[delta > 0], reverse=True)
        neg = delta[delta < 0]
        net = delta.sum()
        erase = 0
        remaining = net
        for d in pos:
            if remaining <= 0:
                break
            remaining -= d
            erase += 1
        assert abs(sum(pos)+sum(neg)-net) < 1e-10
        assert remaining <= 0
        print(label, "positive negative tied", len(pos), len(neg), int(sum(delta == 0)))
        print("gross saves, costs, net, largest save, erasure count",
              *(f"{x:.8f}" for x in (sum(pos), -sum(neg), net, pos[0])), erase)
        print("full vs P, vs H (%)", *(f"{x:+.6f}" for x in gains(errors)))
        drops = np.array([gains(compare([r for r in rows if counts.group(r) != day]))
                          for day in sorted(set(map(counts.group, rows)))])
        for name, column in zip(("vs-P", "vs-H"), drops.T):
            print("refit omit", name, "min, max, positive",
                  f"{min(column):+.6f}", f"{max(column):+.6f}", int(sum(column > 0)))


if __name__ == "__main__":
    main()
