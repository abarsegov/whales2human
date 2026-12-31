"""Keep file weights when attributing gains, then change support explicitly."""
from collections import Counter
from pathlib import Path
import importlib.util
import tempfile

import numpy as np


spec = importlib.util.spec_from_file_location("access", Path(__file__).with_name("access.py"))
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)
n = ac.n
STATUS = ["no_row", "lt8", "no_dir", "candidate"]


def cover(p, issues):
    need = {(r["rec"], r["file"], r["B"], r["m"]+1): r for r in issues}
    assert len(need) == len(issues)
    for r in issues:
        r["support"] = "no_row"
        r["group"] = "now" if r["current"] is not None else ("never" if r["cold"] else "stale")
    for rec in sorted({r["rec"] for r in issues}):
        for v in p.table("minutes", rec):
            key = rec, v["recording"], int(v["whale"]), int(v["minute"])
            if key not in need:
                continue
            r = need[key]
            assert p.depth(v) == r["y"] and r["support"] == "no_row"
            r["support"] = ("lt8" if int(v["clicks"]) < 8 else
                            "candidate" if v["height"] and v["bearing"] else "no_dir")
    print("availability total", *STATUS)
    for name in ("now", "stale", "never"):
        for state in (True, False):
            c = Counter(r["support"] for r in issues if r["group"] == name and (r["y"] is None) == state)
            print(name, "missing" if state else "seen", sum(c.values()), *(c[k] for k in STATUS))


def predict(p, tr, issues, reveal):
    parts = [("now", p.E+("current", "diff", "no_prev")),
             ("absent", p.E+("stale", "age", "no_fix"))] if reveal else [(None, p.H)]
    for route, cols in parts:
        train, test = [[r for r in sample if route is None or r["route"] == route]
                       for sample in (tr, issues)]
        for key, ext in (("base", ("L",)), ("joint", ("L", "delta"))):
            values, _ = n.fit(p, train, test, cols+ext)
            for r, v in zip(test, values):
                r[key] = v


def contribution(p, obs, expected):
    w = np.array(p.weights(obs))
    e = np.array([r["y"]-r["base"] for r in obs])
    a = np.array([r["joint"]-r["base"] for r in obs])
    mse = w @ (e**2)
    pp = w*(2*e*a - a*a)*100/mse
    assert abs(pp.sum() - expected) < .0001
    print("base_RMSE gain observed_cos", *(f"{v:.6f}" for v in (
        np.sqrt(mse), pp.sum(), (w @ (e*a))/np.sqrt(mse*(w @ (a*a))))))
    print("contribution n file_mass_pct prior_error_share_pct saving_pp")
    def output(group, value):
        mask = np.array([r[group] == value for r in obs])
        print(group, value, int(sum(mask)), *(f"{v:.6f}" for v in (
            100*w[mask].sum(), 100*(w[mask] @ e[mask]**2)/mse, pp[mask].sum())))
    for value in ("now", "stale", "never"):
        output("group", value)
    for value in sorted({r["block"] for r in obs}):
        output("block", value)
    return np.sqrt(mse)


def sensitivity(p, obs, missing, ref):
    rows = obs + missing
    k = len(obs)
    w = np.array(p.weights(rows))
    b = np.array([r["base"] for r in rows])
    j = np.array([r["joint"] for r in rows])
    y = np.array([r["y"] for r in obs])
    W = w[k:].sum()
    D = np.sqrt(w[k:] @ ((j[k:]-b[k:])**2)/W)
    print("extension n files mass_pct rms_adjustment", len(missing), len(set(map(p.recording, rows))),
          f"{100*W:.5f}", f"{D:.5f}")
    for t in (0., .05):
        def margin(truth, base, joint):
            return (1-t)*(truth-base)**2 - (truth-joint)**2

        observed = w[:k] @ margin(y, b[:k], j[:k])
        const = observed/W - D*D
        required = (t*ref*ref-const)/(2*D*ref)
        R = max(0., const)/(D+np.sqrt(D*D+t*max(0., const)))
        u, v = b[k:], j[k:]
        scenario = u-R*(v-u)/D
        direct = w @ margin(np.concatenate([y, scenario]), b, j)
        assert abs(direct-(observed-W*(D*D+2*R*D+t*R**2))) < 1e-6
        assert direct < 1e-6 and (R == 0 or abs(direct) < 1e-6)
        out = int(np.sum((scenario < 0) | (scenario > 1500)))
        lo, hi = margin(0, u, v), margin(1500, u, v)
        minimum = observed + w[k:] @ np.minimum(lo, hi)
        best = np.maximum(lo, hi)
        if t:
            apex = np.clip(u+(v-u)/t, 0., 1500.)
            peak = margin(apex, u, v)
            assert np.min(peak-best) > -1e-6
            best = peak
        maximum = observed + w[k:] @ best
        print("t observed_margin required_cos critical_R out_of_box min_margin max_margin",
              f"{t:.2f} {observed:.5f} {required:.6f} {R:.5f}", out, f"{minimum:.5f} {maximum:.5f}")


def main():
    with tempfile.TemporaryDirectory() as root:
        _, p, tr, issues = n.rebuild(Path(root))
        ac.history(p, tr+issues)
        cover(p, issues)
    obs = p.observed(issues)
    missing = [r for r in issues if r["y"] is None]
    assert len(obs) == 2050 and len(missing) == 1429
    for reveal, target in ((False, 13.5618), (True, 8.7965)):
        print("revealed" if reveal else "hidden")
        predict(p, tr, issues, reveal)
        ref = contribution(p, obs, target)
        sensitivity(p, obs, [r for r in missing if r["support"] == "candidate"], ref)
        sensitivity(p, obs, missing, ref)


if __name__ == "__main__":
    main()
