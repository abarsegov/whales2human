"""Sign frequencies at A3, plan d0f68b21. Arguments as for shared_sign.py."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_sign as first


def assess(p, data, records, labels):
    turns = list(data)
    tag = np.array([t.a.tag for t in turns])
    y = np.array([t.y for t in turns])
    _, own, prior, d = np.asarray(list(data.values())).T
    q = .9*own+.1*d
    sign = np.array([t.target.sign for t in turns])
    n = []
    for i, t in enumerate(turns):
        last = [c.sign for c in records[t.a.rec] if c.role == 1 and not c.disputed
                and c.ok and c.sign and c.third < t.a.t][-10:]
        n.append(len(last))
        if sign[i]:
            up = (1+last.count(1))/(2+len(last))
            amended = .9*up+.1*(t.a.sign == 1)
            assert abs((up-(sign[i]>0))**2 - (y[i]-own[i])**2) < 1e-12
            assert abs((amended-(sign[i]>0))**2 - (y[i]-q[i])**2) < 1e-12
    alt = p.rotations(turns)
    r = np.asarray([alt.get(t, t.d) for t in turns])
    displaced = (1-r)*(.9*own-y)**2 + r*(.9*own+.1-y)**2
    columns = [own, q, .9*own, .9*own+.1*prior, .9*own+.1*r]
    loss = np.vstack([(x-y)**2 for x in columns]+[displaced])
    flags = p.screens(turns, records, labels)
    print("counts", len(turns), "ties", int(sum(sign == 0)), "one prior", n.count(1))
    print("columns own updated repeat previousA meanShift lossShift")

    def show(label, keep, pooled=False):
        tags = Counter(tag[keep])
        if not tags:
            print(label, "no rows")
            return
        w = np.array([1/(len(tags)*tags[k]) if ok else 0. for k, ok in zip(tag, keep)])
        if pooled:
            w = keep/keep.sum()
        scores = loss @ w
        print(label, keep.sum(), len(tags), " ".join("%.8f" % v for v in scores),
              "gain %+.8f contribution %+.8f" % (scores[0]-scores[1], weights @ ((loss[0]-loss[1])*keep)))
        return scores

    dates = Counter(tag)
    weights = np.asarray([1/(len(dates)*dates[k]) for k in tag])
    full = np.ones(len(turns), bool)
    base = show("all", full)
    show("pooled", full, True)
    for key, mask in [("nonzero", sign != 0), ("agreement", d == 0), ("disagreement", d == 1),
                      ("one", np.array(n) == 1), ("multiple", np.array(n) > 1)]:
        show(key, mask)
    for key in ("disjoint", "no_dual", "pulses"):
        show(key, np.array([key in flags[t] for t in turns]))
    slope = 2*(y-own)*(d-own)
    penalty = (d-own)**2
    per_day = np.array([[v[tag == k].mean() for v in [slope, penalty]] for k in sorted(dates)])
    linear, quad = per_day.mean(axis=0)
    optimum = np.clip(linear/(2*quad), 0, 1)
    assert abs(.1*linear-.01*quad-(base[0]-base[1])) < 1e-12
    omit = (per_day.sum(0)-per_day)/(len(dates)-1)
    gain = .1*omit[:, 0]-.01*omit[:, 1]
    print("slope %.8f penalty %.8f bestWeight %.8f maximum %.8f" %
          (linear, quad, optimum, optimum*(linear-optimum*quad)))
    print("deletion gain range %+.8f to %+.8f" % (gain.min(), gain.max()))
    print("passes", bool(base[0]-base[1] >= .005 and gain.min() > 0 and base[1] < min(base[2:])))
    discriminant = linear**2-4*quad*.005
    if linear <= 0 or discriminant < 0:
        return np.inf, 0.
    root = np.sqrt(discriminant)
    return (linear-root)/(2*quad), min((linear+root)/(2*quad), (omit[:, 0]/omit[:, 1]).min(), 1.)


def main(args):
    p, root, records, labels = first.inputs(*args)
    ranges = []
    for panel in (p.DEV, p.LATER):
        selected = first.cohort(p, root, records, panel)
        ranges.append(assess(p, selected, records, labels))
    lo, hi = max(a for a, b in ranges), min(b for a, b in ranges)
    if lo == hi:
        raise ValueError("check strict boundary")
    print("common weights:", "none" if lo > hi else "%.8f to %.8f (check open upper bound)" % (lo, hi))


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))
