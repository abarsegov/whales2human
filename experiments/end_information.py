"""Hold the 250 ms wait, histories and estimated weights fixed. Change access to end labels."""
from pathlib import Path
import runpy
import sys

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name("prefix_origin.py")))
Model = p["Model"]


def audit(sample, bf, bn, be):
    x, at, days = sample
    raw = x[:, :5]
    labeled = raw.copy()
    labeled[:, 0] = x[:, 7]
    changed = raw[:, 0] > labeled[:, 0]
    assert np.all(raw[:, 0] >= labeled[:, 0])
    assert np.all((x[changed, 8] + x[changed, 9]) > 0)
    ref = Model(raw[:, 1:], at).logp(bn)
    pred = Model(raw, at).logp(bf)
    known = Model(labeled, at)
    audit_lp = known.logp(bf)
    refit_lp = known.logp(be)
    # Exact change in log probability by multiplying only affected alternatives.
    mass = np.exp(raw @ bf)
    share = np.add.reduceat(mass * changed, at) / np.add.reduceat(mass, at)
    obs = -bf[0] * changed[at]
    norm = -np.log1p(share * np.expm1(-bf[0]))
    np.testing.assert_allclose(obs + norm, audit_lp - pred, rtol=0, atol=1e-11)
    for day in np.unique(days):
        keep = days == day
        events = at[keep]
        m = events[changed[events]]
        print(day, "n", len(events), "Q", int(raw[events, 0].sum()),
              "changed", len(m), "ties", int(x[m, 8].sum()), "strict later", int(x[m, 9].sum()))
        print("gains per start prefix, end, refit", *[round(float((v-ref)[keep].mean()), 9)
                                                      for v in (pred, audit_lp, refit_lp)])
        print("delta nats numerator, normalization, total",
              *[round(float(v[keep].sum()), 8) for v in (obs, norm, obs + norm)])


if __name__ == "__main__":
    args = list(map(Path, sys.argv[1:]))
    train = p["design"](p["origin"]["input465"](*args[:3]))
    full, base, days = p["models"](train)
    use = np.ones(len(days), bool)
    b = full.fit(use)
    n = base.fit(use)
    x, at, _ = train
    end = Model(x[:, [7, 1, 2, 3, 4]], at).fit(use)
    print("S19A HR: prefix, end", np.exp(b[0]), np.exp(end[0]))
    m, api, iv, calls, own = p["may"]["may"](*args[3:])
    for name, exclude in [("all", ()), ("uncertain excluded", m["UNCERTAIN"]),
                          ("sw140b excluded", ("sw140b",))]:
        print(name)
        sub = [v for v in iv if v["stem"] not in exclude and v["tag"] not in exclude]
        audit(p["design"]((api, sub, calls, own)), b, n, end)
