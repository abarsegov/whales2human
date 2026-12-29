"""Independent parent reader, outcome calculation and truncation checks."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import read_inputs, cases_at, key, cases, audit, arrays


def clean_key(panel):
    return {key(v.issue): v for v in panel}


def changed(a, b):
    # audit.decode supplies raw angles in radians, indexed by minute END.
    return [b[0]-a[0], np.degrees(b[1]-a[1]), np.log(b[3])-np.log(a[3]),
            abs(np.degrees(np.angle(np.exp(1j*(b[2]-a[2])))))]


def compare(db, raw, delay):
    core, issued, _ = cases_at(db, delay)
    observed = clean_key(core)
    other = {r[0]: r for r in audit.reconstruct(raw, lag=delay) if r[0][0] != "241b"}
    assert set(observed) == set(other) and len(observed) == len(core)
    print("delay", delay, "independently matched cases", len(core))
    if delay == 15000:
        audit.test_prefix(db, issued, cases)
    for pre in [False, True]:
        panel, missing = arrays(db, core, pre)
        assert not missing
        x, y, cue, _, senders, times, copies = panel
        for i, v in enumerate(core):
            q = v.issue
            record = other[key(q)]
            assert (senders[i], times[i], cue[i], copies[i]) == (q.a, q.t, q.early, record[-1][-1])
            np.testing.assert_allclose(x[i], record[3 if pre else 1], atol=1e-8, rtol=0)
            t = q.t - 180000*int(pre)
            independent = changed(raw[0][q.b][t], raw[0][q.b][t+60000])
            np.testing.assert_allclose(y[i], independent, atol=1e-8, rtol=0)
        print("past" if pre else "next", "all features, copy flags and four movements agree")
    return { (q.a, q.b, q.t): (q.e, q.r, q.early) for q in issued }


if __name__ == "__main__":
    db = read_inputs.read(*sys.argv[1:])
    raw = audit.decode(*sys.argv[1:])
    nominal = compare(db, raw, 15000)
    later = compare(db, raw, 30000)
    common = nominal.keys() & later.keys()
    print("30s vs 15s common issue times", len(common), "left", len(nominal)-len(common),
          "entered", len(later)-len(common), "changed cue records", sum(nominal[k]!=later[k] for k in common))
