"""A range-respecting lower bound and checkable adverse scenarios."""
from collections import defaultdict
import importlib.util
from pathlib import Path
import tempfile
import math

import numpy as np


spec = importlib.util.spec_from_file_location("visibility", Path(__file__).with_name("visibility.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def audit(p, obs, missing, t):
    cases = obs+missing
    k = len(obs)
    ref = np.array([r["base"] for r in cases])
    alt = np.array([r["joint"] for r in cases])
    truth = np.array([r["y"] for r in obs])
    w = np.array(p.weights(cases))
    b = ref[k:]
    a = alt[k:]-b
    q = w[k:]/w[k:].sum()
    observed = w[:k] @ ((1-t)*(truth-ref[:k])**2 - (truth-alt[:k])**2)/w[k:].sum()
    c = observed-q @ (a*a)

    def direct(y):
        # Independent file totals, with no residual or margin expansion.
        groups = defaultdict(list)
        for r, z in zip(cases, [*truth, *y], strict=True):
            groups[p.recording(r)].append(((r["base"]-z)**2, (r["joint"]-z)**2))
        totals = [math.fsum(math.fsum(col)/len(col) for col in zip(*g))/len(groups)
                  for g in groups.values()]
        assert abs(math.fsum(totals) - w @ ((np.r_[truth, y]-ref)**2+(np.r_[truth, y]-alt)**2)) < 1e-6
        old, new = [math.fsum(math.fsum(row[i] for row in g)/len(g)
                               for g in groups.values())/len(groups) for i in range(2)]
        return 100*(1-new/old), ((1-t)*old-new)/w[k:].sum()

    def point(s):
        return np.clip(b-s*a, 0., 1500.)

    def margin(s):
        e = point(s)-b
        return c+q @ (2*a*e-t*e**2)

    s = 0.
    if margin(0.) > 0:
        s = 1.
        for _ in range(60):
            if margin(s) <= 0:
                break
            s *= 2
        if margin(s) > 0:
            print("no supported root", t)
            return
        left = 0.
        for _ in range(80):
            mid = (left+s)/2
            if margin(mid) > 0:
                left = mid
            else:
                s = mid
    y = point(s)
    lam = s/(1+t*s)
    # The constrained optimum is bounded below by inf of MSE + lambda*margin.
    # Complete the square, taking the infimum over each permitted interval.
    h = 1-lam*t
    assert h > 0 and lam >= 0
    z = -lam*a/h
    dist = np.maximum.reduce([np.zeros_like(z), -b-z, z-(1500-b)])
    lower = lam*c+h*(q @ (dist**2-z**2))
    mse = q @ (y-b)**2
    gain, check = direct(y)
    assert -1e-6 < mse-lower < 1e-5 and check < 1e-6 and abs(check-margin(s)) < 1e-6
    assert min(y) >= 0 and max(y) <= 1500
    integer = np.where(a >= 0, np.floor(y), np.ceil(y))
    assert min(integer) >= 0 and max(integer) <= 1500
    achieved, gap = direct(integer)
    print(len(missing), f"{t:.2f}", *(f"{x:.7f}" for x in (s, np.sqrt(mse), gain)),
          int(sum(y == 0)), int(sum(y == 1500)), f"{abs(mse-lower):.8f}",
          f"{np.sqrt(q @ (integer-b)**2):.7f} {achieved:.7f}", "ok" if gap < 1e-6 else "fails")


def main():
    with tempfile.TemporaryDirectory() as d:
        _, p, tr, issues = v.n.rebuild(Path(d))
        v.ac.history(p, tr+issues)
        v.cover(p, issues)
    obs = p.observed(issues)
    missing = [r for r in issues if r["y"] is None]
    print("missing t s rms saved_pct at0 at1500 dual_gap int_rms int_saved_pct int_check")
    for reveal in (False, True):
        print("revealed" if reveal else "hidden")
        v.predict(p, tr, issues, reveal)
        for subset in ([r for r in missing if r["support"] == "candidate"], missing):
            for t in (0., .05):
                audit(p, obs, subset, t)


if __name__ == "__main__":
    main()
