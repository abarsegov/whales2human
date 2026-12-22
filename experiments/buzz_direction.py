"""Partition #1088 savings by signed motion and final distance in depth."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buzz_rate_controls as audit


def event(gap, v, rule):
    if rule == "toward":
        return v*gap > 0
    reduction = abs(gap)-abs(gap-v)
    return reduction > 0 if rule == "closer" else reduction >= 10


def classify(gap, true, base, cue, rule):
    y, a, b = [event(gap, v, rule) for v in (true, base, cue)]
    # These three points attain both extrema for signed direction
    # and for the piecewise linear change in distance to the layer.
    opposite = np.logical_or.reduce([event(gap, v, rule) != a for v in
                                     (base-5, base+5, np.clip(gap, base-5, base+5))])
    assert np.all(opposite | (a == b))
    states = np.stack(((a == y) & (b == y), (a != y) & (b != y),
                       (a != y) & (b == y), (a == y) & (b != y)))
    assert (states.sum(axis=0) == 1).all()
    summary = [y.sum(), (a == y).sum(), (b == y).sum(), (a != b).sum(),
               states[2].sum(), states[3].sum(), opposite.sum(), (opposite & (a != y)).sum()]
    return list(map(int, summary)), states


def report(key, part, detail=False):
    if part.empty:
        print(key, "empty")
        return
    n = len(part)
    gap = np.stack(part.x)[:, 10]
    assert (np.sign(gap) == part.sign.to_numpy()).all() and min(abs(gap)) >= 20
    y, base, cue = (part[k].to_numpy() for k in ("y", "context", "cue"))
    assert np.max(abs(cue-base)) <= 5.00000001
    gain = (y-base)**2-(y-cue)**2
    assert np.allclose(gain, part.gain)
    print(key, n, "MSE gain MAE base cue", audit.rnd(gain.mean(), np.mean(abs(y-base)), np.mean(abs(y-cue))))
    for rule in ("toward", "closer", "10m"):
        summary, masks = classify(gap, y, base, cue, rule)
        signed = [gain[v].sum()/n for v in masks]
        assert abs(sum(signed)-gain.mean()) < 1e-7
        print(key, rule, summary)
        if rule == "toward":
            print(key, "classes", masks.sum(axis=1).tolist(), "savings", audit.rnd(*signed),
                  "without common errors", round(float(sum(signed)-signed[1]), 5))
            if detail:
                for sign in [True, False]:
                    sub = (part.u.to_numpy() > 0) == sign
                    print(key, "fast", sign, "counts", masks[:, sub].sum(axis=1).tolist(),
                          "contributions", audit.rnd(*(gain[m & sub].sum()/n for m in masks)))


if __name__ == "__main__":
    src, mtab, archive = map(Path, sys.argv[1:])
    p = audit.load(src)
    data = audit.views(p, mtab, archive)
    train = p.build("199", *data)
    predict = p.fit(train)
    assert len(train) == 117
    for shift in (0, -15, 15):
        test = pd.concat([p.build(d, *data, shift) for d in ("182", "186")], ignore_index=True)
        scored = predict(test)
        changed = predict(test.assign(y=-test.y+123))
        assert np.array_equal(scored[["context", "cue"]], changed[["context", "cue"]])
        assert len(test) == len(scored)
        if not shift:
            assert len(scored) == 169
        print("offset", shift)
        for tag, part in scored.groupby("B"):
            key = tag[-4:]
            if not shift:
                n, base, cue, _ = audit.EXPECTED[key]
                assert len(part) == n
                assert abs(part.gain.mean()-(base-cue)) < .011
            report(key, part, True)
            report("prior-"+key, part[(part.sign*part.pre <= 0) & (part.sign*part["repeat"] <= 0)])
            if key == "186b":
                report("omit23699", part[part.row != 23699])
