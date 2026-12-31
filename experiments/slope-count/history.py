"""FL220. Earlier same-role, same-count substitution at fixed coefficients."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import counts
import increment


def pairs(rows):
    data, copies = counts.read()
    out = {}
    for i, (p, o, t) in enumerate(rows):
        candidates = [a for a in data[p.rec] if a.role == o.role and a.n == o.n
                      and 0 < p.start-a.end <= 30]
        if candidates:
            h = max(candidates, key=lambda a: (a.end, a.line))
            if h.line not in copies and h.line not in (52, 129, 3514):
                assert h.slope is not None and h.rec == p.rec == o.rec == t.rec
                out[i] = (h, p, o, t)
    return out


def disjoint(quad):
    chosen = np.zeros(len(quad), bool)
    used = set()
    for i in sorted(range(len(quad)), key=lambda j: (quad[j][-1].rec, quad[j][-1].start,
                                                     quad[j][-1].line)):
        ids = {r.line for r in quad[i]}
        assert len(ids) == 4
        if not ids & used:
            chosen[i] = True
            used.update(ids)
    assert len(used) == 4*int(sum(chosen))
    return chosen


def report(name, target, groups, pred, which):
    if not which.any():
        print(name, "empty")
        return -np.inf
    y = target[which]
    g = groups[which]
    base, new, old = pred[which].T
    mse = [np.mean((y-p)**2) for p in [base, new, old]]
    loss = np.column_stack([(y-old)**2, (y-new)**2])
    _, _, pooled, equal, signs = increment.compare(loss, g)
    print(name, len(y), len(set(g)), *(f"{x:.7f}" for x in mse),
          f"{100*(1-mse[1]/mse[0]):+.4f}", f"{pooled:+.4f}", f"{equal:+.4f}", signs)
    return pooled


def panel(label, rows):
    groups, y, design, o = increment.inputs(rows)
    located = pairs(rows)
    quad = list(located.values())
    if not quad:
        print(label, "empty")
        return False, -np.inf
    loc = list(located)
    target, g = y[loc], groups[loc]
    current = o[loc]
    old = np.array([h.slope for h, p, a, t in quad])
    baseline, _ = counts.fits(design["parent"], y, groups)
    original, slopes = counts.fits(np.column_stack([design["parent"], o]), y, groups)
    coefs = dict(zip(sorted(set(groups)), slopes))
    replacement = np.array([coefs[d] @ np.array([1., x, h.slope])
                            for d, x, (h, _, _, _) in zip(g, design["parent"][loc, 1], quad)])
    pred = np.column_stack([baseline[loc], original[loc], replacement])
    delta = (target-replacement)**2-(target-original[loc])**2
    beta = np.array([coefs[d][2] for d in g])
    direct = beta*(current-old)*(2*target-original[loc]-replacement)
    assert np.allclose(delta, direct, atol=1e-11, rtol=0.)
    roles = np.array([t.role == 1 for _, _, _, t in quad])
    all_rows = np.ones(len(quad), bool)
    pooled = report(label, target, g, pred, all_rows)
    tests = [report(name, target, g, pred, mask)
             for name, mask in [("role1", roles), ("other", ~roles),
                               ("disjoint", disjoint(quad))]]
    if len(set(g)) < 2:
        return False, pooled
    omitted = [100*delta[g != d].sum()/((target[g != d]-replacement[g != d])**2).sum()
               for d in set(g)]
    print("delete frozen test date", f"{min(omitted):+.5f}", f"{max(omitted):+.5f}")
    checks = []
    for i in (0, 2):
        _, _, gain, balanced, _ = increment.compare((target[:, None]-pred[:, [i, 1]])**2, g)
        checks.append(gain >= 1 and balanced > 0)
    timing = [[np.log(h.end-h.start), np.log1p(p.start-h.end)] for h, p, a, t in quad]
    matched = np.column_stack([design["pace"][loc], timing])
    changes = []
    for name, prior, cue in [("new after old", old, current), ("old after new", current, old)]:
        e, _ = increment.errors(np.column_stack([matched, prior]), cue, target, g)
        a, b, gain, balanced, signs = increment.compare(e, g)
        print(name, f"{a:.7f}", f"{b:.7f}", f"{gain:+.5f}", f"{balanced:+.5f}", signs)
        changes.append((gain, balanced, b))
    new, reverse = changes
    assert abs(new[2]-reverse[2]) < 1e-10
    passed = (len(quad) >= 60 and len(set(g)) >= 6 and all(checks)
              and min(omitted+tests) > 0 and new[0] >= 1 and new[0] > reverse[0]
              and new[1] > 0)
    return passed, pooled


def main():
    print("sample N dates mse-P mse-O mse-H vs-P-% vs-H-% equal-vs-H-% positive")
    panels = counts.panels()
    verdict, _ = panel("screen", panels["screen"])
    _, strict = panel("strict", panels["strict"])
    print("local lead gate", verdict and strict > 0)


if __name__ == "__main__":
    main()
