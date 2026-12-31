"""Accounting for clock sensitivity of a fixed forecast."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relative as r


def gain(train, test):
    b, c = [r.fit(train, test, True, w)[0] for w in (15, 16)]
    y = r.arr(test, "y")
    return abs(y-b)-abs(y-c)


def index(rows):
    keyed = {(t["b"], t["i"]):t for t in rows}
    assert len(keyed) == len(rows)
    return keyed


def shifts(path):
    assert __debug__
    tags = r.read(path)
    panels = {}
    for sec in (0, -10, 10):
        panels[sec] = [t for t in r.select(tags, sec, False) if t["z"] is not None]
        for t in panels[sec]:
            assert t["y"] == tags[t["b"]][t["i"]+1]["log"]
    for d in range(2):
        train = {s:[t for t in rows if t["date"] != d] for s, rows in panels.items()}
        tests = {s:index([t for t in rows if t["date"] == d]) for s, rows in panels.items()}
        keys = sorted(set.intersection(*(set(z) for z in tests.values())))
        common = {s:[z[k] for k in keys] for s, z in tests.items()}
        base = common[0]
        n = r.counts(base, d)
        print("date", d, "B issues", len(keys), "A per direction", *n)
        if min(n) < 10 or sum(n) < 30:
            print("unsupported")
            continue
        aa = gain(train[0], base)
        nom = gain(train[0], list(tests[0].values())).mean()
        for s in (-10, 10):
            test = common[s]
            np.testing.assert_array_equal(r.arr(base, "y"), r.arr(test, "y"))
            switch = np.array([a["key"] != b["key"] for a,b in zip(base, test)])
            cue = [dict(t, z=t["z"][:-1]+[q["z"][-1]]) for t,q in zip(base, test)]
            ab = gain(train[0], test)
            ba = gain(train[s], base)
            bb = gain(train[s], test)
            only = gain(train[0], cue)
            np.testing.assert_allclose(only[~switch], aa[~switch], atol=1e-12, rtol=0)
            end = gain(train[s], list(tests[s].values())).mean()
            assert nom > 0 > end
            inputs = .5*((ab-aa)+(bb-ba)).mean()
            fit = .5*((ba-aa)+(bb-ab)).mean()
            coverage = end-nom-(bb-aa).mean()
            np.testing.assert_allclose(inputs+fit+coverage, end-nom, atol=1e-10, rtol=0)
            parts = [(ab-aa)[take].sum()/len(keys) for take in (switch, ~switch)]
            np.testing.assert_allclose(sum(parts), ab.mean()-aa.mean(), atol=1e-10, rtol=0)
            print("seconds", s, "switched", int(sum(switch)), "full", r.fmt([nom,end]))
            print("common base test fit both cue-only", r.fmt([x.mean() for x in (aa,ab,ba,bb,only)]))
            print("change inputs fit panel sum", r.fmt([inputs,fit,coverage,end-nom]))
            print("test-only contributions changed unchanged", r.fmt(parts))
            print("flip at fixed fit, cue flip, largest absolute fit component",
                  bool(aa.mean() > 0 > ab.mean()), bool(aa.mean() > 0 > only.mean()),
                  bool(abs(fit) > max(abs(inputs),abs(coverage))))


if __name__ == "__main__":
    shifts(*sys.argv[1:])
