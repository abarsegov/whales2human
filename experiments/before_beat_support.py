"""Align support and weights for the before-beat model comparison."""
from collections import defaultdict
import importlib.util
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("context", Path(__file__).with_name("before_beat_context.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
f = c.f


def audit(rows, keys, expected):
    d, _, y, x = f.arrays(rows)
    e = x[:,8].astype(bool)
    p, k = x[:,0], x[:,1]
    age = p-k-.8
    a = p-k-2
    assert a.min() >= -1e-12
    expanded = np.column_stack([x[:,:8], np.log1p(a), a*a, *[k==i for i in range(1,7)]])
    bins = defaultdict(list)
    for i, key in enumerate(keys):
        bins[key].append(i)
    w = np.zeros(len(e))
    for ix in bins.values():
        ix = np.array(ix)
        yes = ix[e[ix]]
        no = ix[~e[ix]]
        if len(yes) and len(no)>=2:
            w[yes] = 1.
            w[no] = len(yes)/len(no)
    assert abs(w[e].sum()-w[~e].sum()) < 1e-9

    def rates(z, weights):
        return np.array([np.average(z[use], weights=weights[use]) for use in (e, ~e)])

    def contrast(z, weights):
        left, right = rates(z, weights)
        return left-right

    one = np.ones(len(y))
    before, after = rates(y, one), rates(y, w)
    assert abs(contrast(y,w)-expected)<1e-6
    shift_e = after[0]-before[0]
    shift_c = before[1]-after[1]
    assert abs(contrast(y,one) + shift_e + shift_c - contrast(y,w)) < 1e-10
    print(f"Matched exposed {int(w[e].sum())}, distinct controls {sum((~e)&(w>0))}")
    print(f"Matched rates {after[0]:.6f} vs {after[1]:.6f}, change from",
          f"exposed selection {shift_e:+.6f}, control selection/weight {shift_c:+.6f}")
    for name, weights in [("all",one),("matched",w)]:
        print(f"{name} observed {contrast(y,weights):+.6f}, schedule differences",
              *(f"{key} {contrast(v,weights):+.6f}" for key,v in zip(["p","k","age"],[p,k,age])))
        assert abs(contrast(p,weights)-contrast(k,weights)-contrast(age,weights))<1e-10
    answers = []
    for model, features in [("H",x[:,:8]),("H-controls",x[:,:8]),("nonlinear-controls",expanded)]:
        pred = np.full(len(y),np.nan)
        for day in sorted(set(d)):
            train = d != day
            if model != "H":
                train &= ~e
            test = d == day
            pred[test], _ = f.predict(features[train], y[train], features[test], list(range(features.shape[1])))
        assert np.isfinite(pred).all()
        brier = (pred[~e]-y[~e])**2
        equal = np.mean([np.mean(brier[d[~e]==day]) for day in sorted(set(d[~e]))])
        print(f"{model} unexposed Brier {brier.mean():.8f}, equal date {equal:.8f}")
        for name, weights in [("all",one), ("matched",w)]:
            ra, rb = rates(pred,weights)
            delta = contrast(y-pred,weights)
            print(f"  {name} predicted {ra:.6f} vs {rb:.6f}, residual {delta:+.6f}")
        answers.append(delta)
    return answers


def main(root):
    panel = f.build(root)
    keys = c.strata(root,panel)
    out = []
    for label, target in [("all",.070593),("without sw061b",.096383)]:
        print(label)
        use = [i for i,r in enumerate(panel) if label=="all" or r[1]!="sw061b"]
        out.append(audit([panel[i] for i in use],[keys[i] for i in use],target))
    if np.max(out)<0:
        print("Negative adjusted differences survive matched support throughout")
    elif np.min(np.array(out)[:,0])>0:
        print("Restriction and weighting suffice to change the H residual sign")
    else:
        print("Mixed sensitivity")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
