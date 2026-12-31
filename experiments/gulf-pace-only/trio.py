"""FL278. Use one offset per Gulf tag while keeping a fixed panel of pairs."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds as b


def key(r):
    return b.key(r)+(r.run_a,)


def shifted_tables(m, tags, train, nominal):
    # Keep m.select intact for checks at three previously scored offsets.
    src = b.check(b.subprocess.check_output(["git", "cat-file", "blob", b.PACE]), b.PACE)
    src = src[src.index("def select("):src.index("def fit(")]
    token = '(60 if prefix == "sw02_254" else 3)'
    assert src.count(token) == 1
    scope = dict(vars(m), CLOCK={b.GULF:m.CLOCK[b.GULF]})
    exec(compile(src.replace(token, "1"), "gulf_seconds.py", "exec"), scope)
    table = {}
    reference = None
    full = {key(r) for r in nominal}
    assert len(full) == 239
    for delta in range(-60, 61):
        with redirect_stdout(io.StringIO()):
            picks = scope["select"](tags, delta)
        assert all(r.block == b.GULF for r in picks)
        if delta in (-60, 0, 60):
            with redirect_stdout(io.StringIO()):
                old = [r for r in m.select(tags, delta//60) if r.block == b.GULF]
            assert old == picks
        kept = [r for r in picks if key(r) in full]
        prob, slopes = b.predict(m, train, kept)
        if reference is None:
            reference = slopes
        np.testing.assert_allclose(reference, slopes, rtol=0, atol=1e-11)
        if delta in (-60, 0, 60):
            chk = b.predict(m, train, old)[0]
            idx = [key(r) in full for r in old]
            np.testing.assert_allclose(prob, chk[idx], rtol=0, atol=1e-11)
        panel = {key(r):p[[0, 4, 5, 6]] for r, p in zip(kept, prob)}
        assert len(panel) == len(kept)
        table[delta] = panel
        full &= panel.keys()
    for d, panel in table.items():
        for k in full:
            np.testing.assert_allclose(panel[k][[0, 3]], table[0][k][[0, 3]], rtol=0, atol=1e-11)
    return sorted(full), table


def evaluate(kept, table, labels):
    counts = Counter(k[:3] for k in kept)
    n = len(counts)
    rises = sum(labels[i] for i in counts)
    tags = {k[0][-1] for k in kept}
    print("pairs, issues, rises, B tags", len(kept), n, rises, len(tags))
    if min(rises, n-rises) < 10 or n < 80 or tags != set("abc"):
        print("unsupported clock comparison")
        return
    by_pair = defaultdict(lambda:np.zeros((121, 4)))
    for k in kept:
        i = k[:3]
        recipient, sender = k[0][-1], k[3][-1]
        pred = np.array([table[d][k] for d in range(-60, 61)])
        by_pair[recipient, sender] += (pred-labels[i])**2/(n*counts[i])

    def direct(offset):
        agg = defaultdict(list)
        for k in kept:
            d = offset[k[3][-1]]-offset[k[0][-1]]
            agg[k[:3]].append((table[d][k]-labels[k[:3]])**2)
        return np.mean([np.mean(g, axis=0) for g in agg.values()], axis=0)

    shifts = []
    totals = []
    for second in range(-60, 61):
        for third in range(-60, 61):
            off = dict(a=0, b=second, c=third)
            spread = max(off.values())-min(off.values())
            if spread <= 60:
                shifts.append((spread, second, third))
                totals.append(sum(loss[60+off[a]-off[r]] for (r, a), loss in by_pair.items()))
    assert len(totals) == 1+3*60*61
    total = np.stack(totals)
    assert max(np.ptp(total[:, [0, 3]], axis=0)) < 1e-11
    span = np.array([s[0] for s in shifts])
    own, now, old, zero = total.T
    gain = 100*(1-now/own)
    print("loss order own recent earlier zero")
    def check(label, j):
        _, second, third = shifts[j]
        row = direct(dict(a=0, b=second, c=third))
        np.testing.assert_allclose(row, total[j], atol=1e-12, rtol=0)
        print(label, shifts[j], *(f"{v:.9f}" for v in row), f"{gain[j]:.6f}%")
    check("nominal", shifts.index((0, 0, 0)))
    check("worst", int(np.argmin(gain)))
    check("best", int(np.argmax(gain)))
    for name, ix in (("nonpositive", gain <= 0), ("three_percent", gain >= 3),
                     ("worse_than_zero", now >= zero)):
        if np.any(ix):
            j = min(np.flatnonzero(ix), key=lambda j:shifts[j])
            check("first-"+name, j)
        else:
            print("no", name)
    print("max spread, settings, min/max gain %, wins vs own zero earlier, reach 3%, pass all")
    for limit in (3, 15, 30, 60):
        keep = span <= limit
        assert int(sum(keep)) == 1+3*limit*(limit+1)
        gates = [now < own, now < zero, now < old, gain >= 3,
                 (gain >= 3) & (now < old) & (now < zero)]
        print(limit, sum(keep), f"{gain[keep].min():.6f}", f"{gain[keep].max():.6f}",
              *(int(sum(keep & test)) for test in gates))
    print("robust sign vs own and zero, useful", bool(np.all((now < own) & (now < zero))),
          bool(np.all((gain >= 3) & (now < old) & (now < zero))))


def main(listing, summary):
    assert __debug__
    m = b.reader()
    with redirect_stdout(io.StringIO()):
        tags = m.read(listing)
        pool = m.select(tags)
    train = [r for r in pool if r.block != b.GULF]
    nominal = [r for r in pool if r.block == b.GULF]
    pred, _ = b.predict(m, train, nominal)
    group, ends = b.cells(nominal, pred)
    options, labels = b.admissible(group, ends, b.table(summary))
    if any(len(v) != 1 for v in options.values()):
        print("unresolved assignments")
        return
    kept, table = shifted_tables(m, tags, train, nominal)
    evaluate(kept, table, labels)


if __name__ == "__main__":
    main(*sys.argv[1:])
