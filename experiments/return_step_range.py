"""Hindsight bounds on a clipped heading forecast, in square degrees."""
from bisect import bisect_right
import math
from pathlib import Path
import random
import runpy
import sys

verify = runpy.run_path(str(Path(__file__).with_name("rts_verify.py")))
EPS = 1e-7


class Curve:
    """One exact clipping partition, with a polynomial on each piece."""

    def __init__(self, rows):
        self.rows = list(rows)
        if not self.rows:
            raise ValueError("empty curve")
        events = {}
        for y, a, r, w in self.rows:
            if not (0 <= y <= 180 and 0 <= a <= 180 and abs(r) <= 1
                    and 0 < w < math.inf):
                raise ValueError("invalid angles, residual or weight")
            end = 180 if r > 0 else 0 if r < 0 else a
            h = (end - a) / r if r else 0.0
            if not math.isfinite(h) or (r and not w * r * r):
                raise ArithmeticError("rescale the problem")
            events.setdefault(h, []).append(
                (w*r*r, 2*w*r*(a-y), w*(a-y)**2, w*(end-y)**2))
        events.setdefault(0., [])
        self.knots = sorted(events)
        # Prefix of frozen losses plus suffix of live rows. Avoid subtracting
        # large, almost identical quadratic terms near the last threshold.
        frozen = {}
        total = 0.0
        for h in self.knots:
            total += math.fsum(t[3] for t in events[h])
            frozen[h] = total
        self.poly = {}
        A = B = C = 0.
        for h in reversed(self.knots):
            self.poly[h] = A, B, C + frozen[h]
            A += math.fsum(t[0] for t in events[h])
            B += math.fsum(t[1] for t in events[h])
            C += math.fsum(t[2] for t in events[h])

    def direct(self, d):
        return math.fsum(w * (min(180, max(0, a+d*r))-y)**2
                         for y, a, r, w in self.rows)

    def loss(self, d):
        assert d >= 0
        A, B, C = self.poly[self.knots[bisect_right(self.knots, d)-1]]
        return (A*d+B)*d+C

    def pieces(self):
        for l, u in zip(self.knots, self.knots[1:] + [math.inf]):
            yield l, u, *self.poly[l]

    def best(self, upper=math.inf, independent=False):
        points = {0.0}
        if math.isfinite(upper):
            points.add(upper)
        for l, u, A, B, _ in self.pieces():
            if l > upper:
                break
            points.add(l)
            if A and l < -B/(2*A) < min(u, upper):
                points.add(-B/(2*A))
        v, d = min((self.loss(t), t) for t in points)
        assert abs(self.direct(d)-v) < EPS
        if independent:
            assert math.isinf(upper)
            v2, d2 = verify["minimum"](self.rows)
            assert abs(v-v2) <= 1e-6 and abs(v2-self.direct(d2)) <= 1e-6
        return self.direct(d), d

    def split(self, threshold):
        yield from self.knots
        for l, u, A, B, C in self.pieces():
            if not A:
                continue
            disc = B*B-4*A*(C-threshold)
            if disc < 0:
                continue
            q = -0.5 * (B + math.copysign(math.sqrt(disc), B))
            for t in (q/A, (C-threshold)/q if q else 0.):
                if l <= t <= u:
                    yield t


def joint(pool, groups, benchmarks, deletions=()):
    """Check all root boundaries, their interiors and the constant tail.

    A relaxed screen includes any gate within a numerical tolerance.
    Report a pass only with a direct witness clear of floating uncertainty.
    """
    threshold = .995 * pool.direct(0)
    curves = list(groups) + list(deletions)
    base = [g.direct(0) for g in curves]
    levels = [(pool, threshold)] + [(pool, x) for x in benchmarks]
    levels += list(zip(curves, base))
    knots = sorted({d for g, b in levels for d in g.split(b)})
    points = knots + [(l+u)/2 for l, u in zip(knots, knots[1:])]
    uncertain = False
    for d in points:
        v = pool.loss(d)
        if v > threshold + EPS or any(v > x + EPS for x in benchmarks):
            continue
        gain = [b-g.loss(d) for g, b in zip(curves, base)]
        n = len(groups)
        if sum(x >= -EPS for x in gain[:n]) < 4 or any(
                x < -EPS for x in gain[n:]):
            continue
        v = pool.direct(d)
        gain = [b-g.direct(d) for g, b in zip(curves, base)]
        if (v < threshold-EPS and all(v < x-EPS for x in benchmarks)
                and sum(x > EPS for x in gain[:n]) >= 4
                and all(x > EPS for x in gain[n:])):
            return "yes", d
        uncertain = True
    return ("boundary", None) if uncertain else ("no", None)


def combine(groups):
    return Curve((y, a, r, w / len(groups))
                 for g in groups for y, a, r, w in g.rows)


def synthetic():
    verify["_test"]()
    for rows, step in [
        ([(55, 40, .5, 1)], 30),
        ([(0, 30, -.5, 1)], 60),
        ([(180, 0, 1, .5), (0, 180, -1, .5)], 180),
        ([(100, 30, 0, 1)], 0),
        ([(0, 0, 1, .25), (180, 0, .1, .75)], 1800)]:
        c = Curve(rows)
        assert abs(c.best(independent=True)[1]-step) < EPS
        assert c.best(180)[0] >= c.best()[0]-EPS
    # Last curve first locally minimizes below 180, then wins in the tail.
    assert c.best(180)[1] < 180 and c.best(180)[0] > c.best()[0]
    up = Curve([(60, 40, .5, 1)])
    down = Curve([(20, 40, .5, 1)])
    g = [up]*5+[down]
    p = combine(g)
    assert joint(p, g, [410, 415], [up]*6)[0] == "yes"
    assert joint(p, g, [410, 415], [up]*5+[down])[0] == "no"
    assert joint(p, g, [1, 410])[0] == "no"
    split = [up]*3+[Curve([(39, 40, .5, 1)])]*3
    assert joint(combine(split), split, [410, 415])[0] == "no"
    rng = random.Random(4059)
    for _ in range(128):
        c = Curve([(rng.uniform(0, 180), rng.uniform(0, 180),
                    rng.uniform(-1, 1), rng.uniform(.002, .1))
                   for i in range(rng.randint(1, 32))])
        v, d = c.best(independent=True)
        for t in c.split((c.direct(0)+v)/2):
            assert abs(c.loss(t)-c.direct(t)) < EPS
    print("PASS planted minima, tied clips, later well, zero signal, gates")
    print("PASS independent scalar check on planted cases and 128 random curves")


PARENT = {
    "read_inputs.py": "65460b492e070438f8c11ebf666298993a399bf013fb41d1d2f87191b6d6f8bd",
    "cases.py": "88ad035a3de5e2bd3bb753180ba95dab1b87f4fc628cdd29576856d1cdaa4503",
    "score.py": "8b0c427ef46813aa82cd56f44db8bfbb550e7d63c9c013a5fb3a3eb8a63df31b",
    "results.txt": "ce863c77c9a4355ba3577b1c250dba277047c425a754db6adba1297e25784fc6",
}


def support(path, rdata, clicks):
    import hashlib
    path = Path(path).resolve()
    for file, sha in PARENT.items():
        if hashlib.sha256((path/file).read_bytes()).hexdigest() != sha:
            raise ValueError("use the pinned LF archive for " + file)
    sys.path.insert(0, str(path))
    import score
    cases, _, _ = score.enumerate_cases(score.read(rdata, clicks))
    core = [v for v in cases if v.issue.group != "241"]
    expected = {}
    for line in (path/"results.txt").read_text(encoding="utf8").splitlines():
        fields = line.replace("/", " ").split()
        if not fields:
            continue
        offset = int(fields[0] == "omit")
        key = " ".join(fields[:1+offset])
        if key in ("primary", "182", "186", "199", "244", "255", "259") or offset:
            assert key not in expected
            expected[key] = fields[1+offset:9+offset]
    assert len(expected) == 13
    return score, core, expected


def fitted(score, cases, expected, omit=None, show=False):
    import numpy as np
    sub = [v for v in cases if v.issue.group != omit]
    fit = score.forecast(sub)
    g, cue, y, preds = fit
    x = np.array([v.issue.x for v in sub])
    groups = sorted(set(g))
    if omit is None:
        assert groups == ["182", "186", "199", "244", "255", "259"]
    assert len(groups) == (6 if omit is None else 5)
    curves = {}
    floor = 0

    def match(key, mask):
        n = int(mask.sum())
        early = int(cue[mask].sum())
        losses = score.losses(fit, mask)
        check = [str(len(set(g[mask]))), str(early), str(n)]
        check += ["%.3f" % val for val in losses[:5]]
        assert check == expected[key], (key, check, expected[key])
        if show:
            print("%-9s %4d %4d %11.5f %11.5f %11.5f %11.5f" %
                  (key, early, n-early, *losses[[0, 2, 3, 4]]))
        return losses

    if show:
        print("group     early late    trainmean           B      shared          10")
    for k in groups:
        mask = g == k
        n = int(mask.sum())
        if omit is None:
            match(k, mask)
        floor += 5 <= int(cue[mask].sum()) <= n-5
        # Recover p before clipping the adjusted angle, including clipped rows.
        a, p = score.ridge(x[~mask], x[mask],
                           np.column_stack((y, cue))[~mask]).T
        a, p = a.clip(0, 180), p.clip(0, 1)
        r = cue[mask]-p
        assert np.max(abs(a-preds[mask, 3])) < 1e-9
        assert np.max(abs((a+10*r).clip(0, 180)-preds[mask, 4])) < 1e-9
        curves[k] = Curve((float(z), float(b), float(t), 1/n)
                          for z, b, t in zip(y[mask], a, r))
    totals = match("primary" if omit is None else "omit "+omit,
                   np.ones(len(g), dtype=bool))
    pool = combine(list(curves.values()))
    assert abs(pool.direct(0)-totals[3]) < EPS
    assert abs(pool.direct(10)-totals[4]) < EPS
    enough = len(groups) == 6 and floor >= 4 and 100 <= cue.sum() <= len(g)-100
    if show:
        print("parent rounded losses/counts matched, groups with both >=5", floor)
        print("support floor", bool(enough))
    return curves, pool, totals[[0, 2]].tolist(), bool(enough)


def describe(label, curve):
    base = curve.direct(0)
    val, d = curve.best(independent=True)
    small, ds = curve.best(180)
    assert val <= small + EPS and small <= base + EPS
    # Right derivative in square degrees per degree of correction.
    derivative = curve.poly[0.0][1]
    print(f"{label:9} {base:12.6f} {curve.direct(10):12.6f} {derivative:+10.6f}"
          f" {small:12.6f} {ds:10.5f} {val:12.6f} {d:10.5f}"
          f" {100*(base-val)/base:10.6f}")
    return val


def bounds(data, model, stress):
    curves, pool, benchmarks, enough = model
    groups = list(curves.values())
    print("label             MSE0        MSE10     slope0   min[0,180]      d_lim"
          "      minimum          d      gain%")
    deletions = []
    if stress:
        for omit in curves:
            _, refit, _, _ = fitted(*data, omit=omit)
            describe("omit "+omit, refit)
            deletions.append(refit)
        print("six full refits matched the parent control losses to 0.001")
    else:
        ideal = math.fsum(describe(k, c) for k, c in curves.items()) / len(curves)
        best = describe("all", pool)
        assert ideal <= best+EPS
        print("threshold %.6f / mean %.6f / B %.6f" %
              (.995*pool.direct(0), *benchmarks))
        print("group-specific hindsight minimum %.6f gain %.6f%%" %
              (ideal, 100*(pool.direct(0)-ideal)/pool.direct(0)))
    print("support passed" if enough else "descriptive only")
    print("feasible", "including deletions" if stress else "main",
          *joint(pool, groups, benchmarks, deletions))
    print("independent minima within 1e-6 square degrees")


if __name__ == "__main__":
    mode = sys.argv[-1]
    if mode == "synthetic":
        synthetic()
    elif mode in {"support", "primary", "stress"}:
        data = support(*sys.argv[1:-1])
        model = fitted(*data, show=(mode == "support"))
        if mode in {"primary", "stress"}:
            bounds(data, model, mode == "stress")
    else:
        raise ValueError("select synthetic, support, primary or stress")
