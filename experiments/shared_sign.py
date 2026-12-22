"""Check what #1089's local forecast gains from the current A order."""
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


DIGESTS = {
    "reversal.py": "d1c94a97ef350aabe4a2b5dac90a77c721fe5d0e060d5ff6b34ada1ac4882605",
    "frame-qc/files.tsv": "6fbcdbfe1206de33110a96be663a8aa88d1ad541a325c8f7a4bfd9b9216c5a42",
    "lead-runs/inputs.tsv": "3d992d1c477052c1b1548223c45b76db4cfd07b827480d3f69cd32fdf466183a",
}


class Files:
    """Path adapter for the two CSVs and one or more S06 directories."""

    def __init__(self, s19a, s01, *sensor_dirs):
        self.tables = {"S19A/sw103a.csv": s19a, "S01/sperm-whale-dialogues.csv": s01}
        self.dirs = sensor_dirs

    def __truediv__(self, name):
        if name == "S06":
            return self
        if name in self.tables:
            return self.tables[name]
        return next(d/name for d in self.dirs if (d/name).is_file())


def inputs(source, *args):
    for name, digest in DIGESTS.items():
        if sha256((source/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    sys.path.insert(0, str(source.resolve()))
    import reversal as p

    root = Files(*args)
    records, labels, ids, units = p.read(root, p.DEV + p.LATER)
    return p, root, records, labels


def votes(block, i):
    b, a = block[i-1:i+1]
    previous = [c for c in block[:i] if c.ok and c.sign and not c.disputed and c.third < a.t]

    def history(role):
        return [c.sign for c in previous if c.role == role][-10:]

    def rate(signs):
        return (1+signs.count(-b.sign))/(2+len(signs))

    own, other = history(1), history(a.role)
    assert own and own[-1] == b.sign
    base = (1+sum(x != y for x, y in zip(own, own[1:])))/(1+len(own))
    return base, rate(own), rate(other), int(a.sign != b.sign)


def issued(p, root, records, tags):
    for tag in tags:
        sensors = p.sensor(root, tag)
        for rec, block in records.items():
            if rec[2:6] != tag:
                continue
            for i, a in enumerate(block):
                if a.role == 1:
                    continue
                x = p.issue(block, i, sensors)
                if isinstance(x, str):
                    continue
                prefix = [replace(c, gaps=c.gaps[:2] if c.third <= a.third else (), pulse=())
                          for c in block[:i+1]]
                assert p.issue(prefix, i, sensors) == x
                v = votes(block, i)
                assert v == votes(prefix, i)
                prefix[-1] = replace(prefix[-1], gaps=prefix[-1].gaps[::-1])
                assert p.issue(prefix, i, sensors) == x
                assert votes(prefix, i) == (*v[:3], 1-v[-1])
                target = p.follow(block, i, sensors[2])
                yield block[i-1], a, target, v, x


def cohort(p, root, records, tags):
    counts, selected = Counter(), {}
    for b, a, target, v, x in issued(p, root, records, tags):
        code = "scored" if isinstance(target, p.Call) else target
        counts[v[-1], code] += 1
        if code == "scored":
            turn = p.Turn(b, a, target, x)
            assert p.local_rate(turn, records) == v[0] and turn.d == v[-1]
            selected[turn] = v
    print("issued", sum(counts.values()), sorted(counts.items()))
    return dict(sorted(selected.items(), key=lambda kv: (kv[0].a.tag, kv[0].a.t, kv[0].a.line)))


def summarize(p, selected, records, labels, panel):
    rows = list(selected)
    tags = np.array([t.a.tag for t in rows])
    y = np.array([t.y for t in rows])
    b = np.array([t.b.sign for t in rows])
    a = np.array([t.a.sign for t in rows])
    base, own, earlier, d = np.asarray(list(selected.values())).T
    current = .9*base+.1*d
    alt = p.rotations(rows)
    r = np.array([alt.get(t, t.d) for t in rows])
    groups = defaultdict(set)
    for t in rows:
        groups[t.a.rec, t.a.role].add(t.a.sign)
    variable = np.array([len(groups[t.a.rec, t.a.role]) > 1 for t in rows])
    assert np.array_equal(variable, r != d)
    flags = p.screens(rows, records, labels)
    pred = np.stack([base, current, .9*base+.1*own, .9*base+.1*earlier, .9*base+.05,
                     own, .9*base+.1*(b > 0), .9*base+.1*(b < 0), .9*base+.1*r])
    loss = (pred-y)**2
    displaced = (1-r)*(.9*base-y)**2+r*(.9*base+.1-y)**2
    assert np.allclose(displaced-loss[-1], .01*r*(1-r), atol=1e-13, rtol=0)
    loss = np.vstack([loss, displaced])

    def report(label, keep, pooled=False):
        cnt = Counter(tags[keep])
        w = np.array([1/(len(cnt)*cnt[k]) if ok else 0. for k, ok in zip(tags, keep)])
        if pooled:
            w = keep/keep.sum()
        scores = loss @ w
        diff = scores - scores[1]
        print(label, "n", keep.sum(), "days", len(cnt), "A+ C+ D Y", int((a[keep]>0).sum()),
              sum(t.target.sign > 0 for t, use in zip(rows, keep) if use),
              int(d[keep].sum()), y[keep].sum(), "vs history Bvote previousA meanShift",
              " ".join("%+.7f" % diff[j] for j in (0, 2, 3, 8)))
        return scores

    all_rows = np.ones(len(rows), bool)
    print(panel, "forecast losses history current Bvote priorA half Bonly Aminus Aplus meanShift lossShift")
    full = report("full", all_rows)
    print("scores", " ".join("%.9f" % n for n in full))
    expected = [.210072, .201301, .206125] if panel == "early" else [.245419, .236504, .242802]
    assert np.max(abs(full[[0, 1, -1]]-expected)) < 6e-7
    report("pooled", all_rows, True)
    for label, keep in [("Bminus", b < 0), ("Bplus", b > 0), ("variable", variable),
                        ("fixed", ~variable), ("pulses", np.array(["pulses" in flags[t] for t in rows])),
                        ("disjoint", np.array(["disjoint" in flags[t] for t in rows]))]:
        report(label, keep)
    by_date = np.stack([loss[:, tags == k].mean(axis=1) for k in sorted(set(tags))])
    without = (by_date.sum(axis=0)-by_date)/(len(by_date)-1)
    diff = without - without[:, 1:2]
    for j in (0, 2, 3, 4):
        print("omit date vs column", j, "%+.8f to %+.8f" % (diff[:, j].min(), diff[:, j].max()))
    passed = (min(full[0], full[2])-full[1] >= .005 and diff[:, [0, 2]].min() > 0
              and full[1] < min(full[3:5]))
    print("passes", bool(passed))
    return passed


def main(args):
    p, root, records, labels = inputs(*args)
    for key, tags, n in [("early", p.DEV, 158), ("later", p.LATER, 48)]:
        selected = cohort(p, root, records, tags)
        assert len(selected) == n
        summarize(p, selected, records, labels, key)


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))
