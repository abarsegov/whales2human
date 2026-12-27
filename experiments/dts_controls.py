"""DTS-03. Refit both levels under circular shifts and challenge local sensitivity."""
import sys

import deadline_transfer as base
import dts_online as online
import numpy as np


def evaluate(d):
    retrospective = [base.split(d, key)[2] for key in base.strata(d).values()]
    loss, _ = online.replay(d)
    return np.array(retrospective+[online.gain(d.w@loss)]), online.gates(d, loss)[0]


def move(d, parts, rng):
    labels = d.b.copy()
    for ix in parts:
        step = rng.integers(1, len(ix)) if len(ix) > 1 else 0
        labels[ix] = np.roll(d.b[ix], step)
        assert labels[ix].sum() == d.b[ix].sum()
    return d._replace(b=labels)


def report(d):
    flat, _ = online.replay(d._replace(y=d.p.copy()), check=True)
    assert np.max(flat) == 0.
    parts = [np.flatnonzero(d.tag == tag) for tag in np.unique(d.tag)]
    rng = np.random.Generator(np.random.PCG64(271227))
    direction = np.random.Generator(np.random.PCG64(271228))
    observed, passed = evaluate(d)
    null = []
    trials = {a: [] for a in (0., .08, .4)}
    for j in range(199):
        shifted = move(d, parts, rng)
        scores, joint = evaluate(shifted)
        null.append(scores)
        if j >= 100:
            continue
        sign = np.zeros(len(d.y))
        for ix in parts:
            sign[ix] = 2*direction.integers(0, 2)-1
        assert np.all(abs(sign) == 1)
        for a in trials:
            injected = shifted._replace(y=np.maximum(0, d.y+a*sign*(2*shifted.b-1)))
            losses, _ = online.replay(injected)
            saved = online.gain(d.w@losses)
            passed_injection = online.gates(injected, losses)[0]
            if a == 0.:
                assert saved == scores[-1] and passed_injection == joint
            trials[a].append((saved, passed_injection))
    simulated = np.array(null)
    assert simulated.shape == (199, 4) and np.isfinite(simulated).all()
    threshold = np.sort(simulated, axis=0)[189]
    print("gain_pct observed shifted_median rank190 maximum ge_of_199")
    for j, name in enumerate(["pooled", "date", "tag", "forward"]):
        values = simulated[:, j]
        print(name, *(f"{v:+.6f}" for v in
                      (observed[j], np.median(values), threshold[j], max(values))),
              (values >= observed[j]).sum())
    above = observed > threshold
    print("DTS02 tag_rank forward_rank all", passed, above[2], above[3],
          passed and above[2] and above[3])
    print("amplitude median_forward_gain_pct DTS02_passes_of_100")
    for a, runs in trials.items():
        print(f"{a:.2f}", f"{np.median([g for g, ok in runs]):+.6f}", sum(ok for g, ok in runs))
    print("PASS zero residuals, per-tag label counts and amplitude-zero identity")


if __name__ == "__main__":
    assert __debug__
    report(base.panel(*sys.argv[1:]))
