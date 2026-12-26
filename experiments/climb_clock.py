"""Exploratory accounting for T-3357. Use the pinned reader and scoring module."""
import argparse
import hashlib
import io
import os
import sys
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
from gc_ridge import fit, weights

PIN = {"records.py": "cf031e34574a71f127b076b752ad512b1766b8521c9371a8e5f3d36c0c094356",
       "score.py": "4dd903460ac084c9d72c2edb0cb8080bb10ca9b25588786272bc63de63a2372a"}
PUBLISHED = {0: (225, 73, 4305.5720, 4339.8583, 4255.5404),
             -3: (236, 76, 3980.9221, 3839.3758, 3862.4179),
             3: (224, 74, 4105.6159, 4298.2770, 4264.0034)}


def key(row):
    return row.b, row.t


def close(a, b, tol=1e-6):
    np.testing.assert_allclose(a, b, atol=tol, rtol=0)


def collect(days, shift):
    data, _ = scan(days, shift=shift, audit=True)
    panel = score.panel(data)
    panel.data = data
    panel.idx = {key(r): i for i, r in enumerate(panel.rows)}
    assert len(panel.idx) == len(data)
    return panel


def verify(panels):
    print("A offset, forecasts, B bouts, blocks, MSE(B, context, step), max abs prediction check (m)")
    for h, p in panels.items():
        n, bouts, *loss = PUBLISHED[h]
        assert len(p.rows) == p.n == n and p.bouts == bouts and len(p.groups) == 7
        expected = [p.b, p.context, p.bet]
        close(expected, loss, .00005001)
        w = weights(p.data)
        close(w, p.w, 1e-12)
        b = fit(p.data, p.data, both=False)
        c = fit(p.data, p.data)
        close(b, p.p)
        close(c, p.c)
        close([w @ (p.y-x)**2 for x in (b, c, c+10*p.s)], expected)
        diff = max(max(abs(b-p.p)), max(abs(c-p.c)))
        print(f"{h:+} {n} {bouts} 7", *(f"{x:.4f}" for x in expected), f"{diff:.1e}")


def match(p, q):
    a, b = set(p.idx), set(q.idx)
    common = sorted(a & b)
    i = np.array([p.idx[k] for k in common])
    j = np.array([q.idx[k] for k in common])
    assert np.array_equal(p.y[i], q.y[j])
    for u, v in zip(i, j):
        x, y = p.rows[u], q.rows[v]
        assert (x.own, x.group) == (y.own, y.group)
    same = np.array([p.rows[u].a == q.rows[v].a for u, v in zip(i, j)])
    return (sorted(a-b), sorted(b-a), i[~same], j[~same], i[same], j[same])


def signed(p, signs):
    return p.w @ ((p.y-p.c)**2 - (p.y-(p.c+10*signs))**2)


def swap(panels):
    p = panels[0]
    for h in (-3, 3):
        q = panels[h]
        lost, new, x, _, i, j = match(p, q)
        flips = p.s[i] != q.s[j]
        s, r = p.s.copy(), q.s.copy()
        s[i], r[j] = q.s[j], p.s[i]
        print(f"offset {h:+} exits {len(lost)} entries {len(new)} replacements {len(x)} "
              f"same signs {sum(~flips)} changed signs {sum(flips)}")
        print("nominal, change signs only, shifted, restore signs only (m^2)")
        print(*(f"{signed(a, b):+.6f}" for a, b in ((p,p.s), (p,s), (q,q.s), (q,r))))

def loss_gap(p):
    return (p.y-p.c)**2 - (p.y-(p.c+10*p.s))**2


def reasons(p, keys, shift, tags):
    counts = Counter()
    for k in keys:
        r = p.rows[p.idx[k]]
        why = issue(tags[r.a], tags[r.b], r.t, shift=shift)
        assert isinstance(why, str)
        counts[why] += 1
    return " ".join(f"{name}={n}" for name, n in sorted(counts.items()))


def account(panels, days):
    tags = {t.name: t for group in days for t in group}
    p = panels[0]
    for h in (-3, 3):
        q = panels[h]
        lost, new, x, y, i, j = match(p, q)
        print(f"offset {h:+} exit reasons at {h:+}", reasons(p, lost, h, tags))
        print("entry reasons at 0", reasons(q, new, 0, tags))
        a, b = [p.idx[k] for k in lost], [q.idx[k] for k in new]
        vp, vq = loss_gap(p), loss_gap(q)
        wp, wq = p.w[i], q.w[j]
        # First subscript = training panel, second = test covariates, same B time.
        pp, qq = p.c[i], q.c[j]
        pq = fit(p.data, [q.data[t] for t in j])
        qp = fit(q.data, [p.data[t] for t in i])
        dx = ((pq-pp)+(qq-qp))/2
        df = ((qp-pp)+(qq-pq))/2
        close(dx+df, qq-pp)
        ds = q.s[j]-p.s[i]
        sign = 20*ds*(p.y[i]-(pp+qq)/2)
        multiplier = -10*(p.s[i]+q.s[j])
        close(sign + multiplier*(dx+df), vq[j]-vp[i])
        terms = np.vstack(((wq-wp)*(vq[j]+vp[i])/2, (wp+wq)*sign/2,
                           (wp+wq)*multiplier*dx/2, (wp+wq)*multiplier*df/2))
        close(terms.sum(axis=0), wq*vq[j]-wp*vp[i])
        u, v = p.w*vp, q.w*vq
        assert np.array_equal(p.g[x], q.g[y])
        print("block   exit    entry    donor   weight   sign   inputs   refit   total (m^2)")
        block_rows = []
        for k in sorted(set(p.g) | set(q.g)):
            row = np.array([-u[a][p.g[a] == k].sum(), v[b][q.g[b] == k].sum(),
                            (v[y]-u[x])[p.g[x] == k].sum(),
                            *terms[:, p.g[i] == k].sum(axis=1)])
            close(row.sum(), v[q.g == k].sum()-u[p.g == k].sum())
            block_rows.append(row)
            print(k, *(f"{z:+.4f}" for z in (*row, row.sum())))
        total = np.sum(block_rows, axis=0)
        close(total.sum(), (q.context-q.bet)-(p.context-p.bet))
        print("all", *(f"{z:+.4f}" for z in (*total, total.sum())))

def describe(label, h, data, w, p, c, y, s):
    by = Counter((r.group, r.sign) for r, _ in data)
    groups = {r.group for r, _ in data}
    double = sum(min(by[k, 1], by[k, -1]) >= 2 for k in groups)
    used = {r.group for (r, _), v in zip(data, w) if v > 0}
    bouts = len({(r.b, r.b_start) for (r, _), v in zip(data, w) if v > 0})
    n = int(sum(w > 0))
    support = int(n >= 50 and bouts >= 20 and double >= 5)
    lb, lc, ls = [w @ (y-z)**2 for z in (p, c, c+10*s)]
    print(f"{label} {h:+} {len(data)} {n} {len(used)} {bouts} {double} {support}",
          *(f"{v:.4f}" for v in (lb, lc, ls, lb-ls, lc-ls)))


def grid(panels):
    p = panels[0]
    print("set offset n eval blocks bouts double support B context step B-step context-step (m^2)")
    for h, q in panels.items():
        describe("full", h, q.data, q.w, q.p, q.c, q.y, q.s)
    pairs = [k for k, u in p.idx.items()
             if all(k in q.idx and p.rows[u].a == q.rows[q.idx[k]].a
                    for q in panels.values())]
    stable = [k for k in pairs if len({q.s[q.idx[k]] for q in panels.values()}) == 1]
    for label, keys in (("pairs", pairs), ("stable", stable), ("refit", stable)):
        ref = [p.data[p.idx[k]] for k in keys]
        signs = {(r.group, r.sign) for r, _ in ref}
        scored = {g for g, s in signs if (g, -s) in signs}
        print(label, "nominal count", len(ref), "blocks absent or one-sided",
              sorted(set(map(int, p.groups))-scored))
        if len(scored) < 2:
            continue
        w = weights(ref)
        close(w, score.weights(np.array([r.group for r, _ in ref]),
                               np.array([r.sign for r, _ in ref])), 1e-12)
        for h, q in panels.items():
            idx = [q.idx[k] for k in keys]
            data = [q.data[i] for i in idx]
            assert [(r.key, y, r.own) for r, y in data] == [(r.key, y, r.own) for r, y in ref]
            b, c = q.p[idx], q.c[idx]
            if label == "refit":
                b, c = fit(data, data, both=False), fit(data, data)
                check = score.panel(data)
                close(check.c, c)
                close(check.p, b)
                close(check.w, w)
            describe(label, h, ref, w, b, c, q.y[idx], q.s[idx])

def delete(panels):
    from dataclasses import replace

    base = panels[0]
    keep = [k for k, i in base.idx.items()
            if all(k in q.idx and q.rows[q.idx[k]].a == base.rows[i].a
                   and q.s[q.idx[k]] == base.s[i] for q in panels.values())]
    print("Fixed-pair rows, held-out ridge refitted after each exclusion.")
    print("Columns: -3 -2 -1 0 +1 +2 +3 seconds. Positive = step reduces MSE in m^2.")
    for omit in [*base.groups, "merged"]:
        gains = []
        for h, q in panels.items():
            data = [q.data[q.idx[k]] for k in keep]
            if omit == "merged":
                data = [(replace(r, group=r.merged), y) for r, y in data]
            else:
                data = [(r, y) for r, y in data if r.group != omit]
            check = score.panel(data)
            w = weights(data)
            b, c = fit(data, data, both=False), fit(data, data)
            close(check.p, b)
            close(check.c, c)
            close(check.w, w)
            step = (check.y-c-10*check.s)**2
            gains.append([w @ ((check.y-pred)**2 - step) for pred in (b, c)])
            close(gains[-1], [check.b-check.bet, check.context-check.bet])
            if h == 0:
                by = Counter((r.group, r.sign) for r, _ in data)
                print("omit", omit, "n", len(data), "blocks", len(check.groups),
                      "support", int(check.support), "block:early/late",
                      *(f"{g}:{by[g,-1]}/{by[g,1]}" for g in check.groups))
        for name, results in zip(("B", "context"), np.transpose(gains)):
            print(name, *(f"{x:+.4f}" for x in results))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["verify", "swap", "account", "grid", "delete"])
    parser.add_argument("inputs", type=Path)
    parser.add_argument("source", type=Path, help="pinned gaps-before-climb directory")
    args = parser.parse_args()
    for f, want in PIN.items():
        raw = (args.source / f).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != want:
            raise ValueError(f"check pinned source and line endings for {f}")
    sys.path.insert(0, str(args.source.resolve()))
    from records import read, scan, issue
    import score
    with redirect_stdout(io.StringIO()):
        days = read(args.inputs)
    shifts = range(-3, 4) if args.stage in ("grid", "delete") else PUBLISHED
    panels = {h: collect(days, h) for h in shifts}
    if args.stage == "verify":
        verify(panels)
    elif args.stage == "swap":
        swap(panels)
    elif args.stage == "account":
        account(panels, days)
    elif args.stage == "delete":
        delete(panels)
    else:
        grid(panels)
