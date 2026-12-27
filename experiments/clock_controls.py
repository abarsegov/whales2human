"""Audit the two control draws in T-2331. See clock-controls-plan.md."""
import contextlib
import hashlib
import io
import sys
import warnings
from pathlib import Path

import numpy as np
import sklearn

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "forecast")]
import forecast as F
import learn as L
import crg_verify as V

OLD = (20/60, 1.5)
PAD = (1199.5/3600, 5400.5/3600)
KINDS = ("side", "depth", "rate", "pace")
HOUR, FAR = F.WHO[-2:]


def verify():
    assert not F.PLAIN and F.HOUR == OLD and F.REPS == 4000 and L.SEEDS == 10
    for path, sha in [
        ("forecast.py", "920a181ca5e71ea3e962fe062148ec69d2afbe3e3f6cdf0ddae30a7db00e91a3"),
        ("learn.py", "48af8b54f1d02cc6074fdc1e1b233dd69378773e8f0dae9879c4fc929dbb4298"),
    ]:
        raw = (F.HERE / path).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == sha
    V._test()
    for dt in [1199, 1200, 1201, 5399, 5400, 5401]:
        for base in [0, 23801.173, 67999.34]:
            f = (base + dt/3600) - base
            assert (PAD[0] <= f <= PAD[1]) == (1200 <= dt <= 5400)
    def toy(k):
        rng = np.random.default_rng(2)
        rng.choice(k)
        return rng.choice(1000)
    assert toy(1) != toy(2)
    print("numpy", np.__version__, "sklearn", sklearn.__version__)


def sets(kind):
    return tuple(F.FILES[phase][kind == "pace"] for phase in ("development", "test"))


def same(a, b):
    if a.dtype.kind == "f":
        assert np.array_equal(a, b, equal_nan=True)
    else:
        assert np.array_equal(a, b)


def unequal(a, b):
    return int(np.sum(~((a == b) | (np.isnan(a) & np.isnan(b)))))


def grid(hours):
    # Integer recording stamps are <1e5 hours from the epoch.
    # Even the worst subtraction error is tiny compared with a half second.
    assert abs(hours).max() < 100000
    sec = np.rint(hours*3600).astype(np.int64)
    assert abs(sec - hours*3600).max() < 1e-5
    return sec


def linear(kind):
    dev, test = sets(kind)
    for name in dev + test:
        grid(F.stamp(F.table(kind, name)[3]))
    def build(bounds):
        F.HOUR = bounds
        try:
            return F.cases(kind, dev), F.cases(kind, test)
        finally:
            F.HOUR = OLD
    native, exact = build(OLD), build(PAD)
    for before, after in zip(native, exact):
        for key in before.keys() - {"stranger", "hour_mate"}:
            same(before[key], after[key])
    def score(data):
        train, held = data
        return {w: F.design(held, w) @ F.fit(train, w, F.weights(train)) for w in F.WHO}
    fixed = tuple(dict(x, stranger=z["stranger"]) for x, z in zip(exact, native))
    f, a, b = map(score, [native, exact, fixed])
    for key in F.WHO:
        same(f[key], b[key]) if key != HOUR else same(a[key], b[key])
        if key not in (HOUR, FAR):
            same(f[key], a[key])
    c = native[1]
    weight = F.weights(c)
    ref = (F.HERE/"corrected/test.txt").read_text(encoding="utf-8").splitlines()
    start = [i+1 for i, line in enumerate(ref) if "every recording alike" in line][KINDS.index(kind)]
    def lines(model):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for key in F.WHO:
                F.say(key, F.skill(c, model[key], weight))
            F.say("what another whale adds to its own",
                  F.skill(c, model[F.BOTH], weight, other=model["its own"]))
        return buf.getvalue().splitlines()
    src = lines(f)
    assert len(src) == 7
    for line, other in zip(src, ref[start:start+7]):
        assert line.split() == other.split(), (line, other)
    assert lines(b)[-1] == src[-1]
    print(kind, "7 source rows verified, unchanged contemporary predictions. Held ordered rows", len(weight))
    for key, field in [(HOUR, "hour_mate"), (FAR, "stranger")]:
        x, y = (F.skill(c, model[key], weight) for model in (f, a))
        change = (y[0]-x[0])*100
        mark = abs(change) >= .5 or ((x[1][0] <= 0 <= x[1][1]) != (y[1][0] <= 0 <= y[1][1]))
        print(" ", field, "changed_values", unequal(c[field], exact[1][field]),
              "pp", *(f"{100*p:+.5f}" for p in [x[0], y[0], *y[1]]),
              "n_before_after", x[2], y[2], "flag", bool(mark))


def chosen(rec, site, hour, mid):
    sec = grid(hour)
    draws = [{} for _ in range(2)]
    rng = [np.random.default_rng(2) for _ in range(2)]
    for s in np.unique(site):
        here = np.flatnonzero(site == s)
        for i in here:
            angle = abs(F.turn(mid[i] - mid[here]))
            if not ((rec[i] == rec[here]) & (angle >= 15)).any():
                continue
            lag = hour[i] - hour[here]
            elapsed = sec[i] - sec[here]
            far = np.unique(rec[here[abs(lag) >= 72]])
            exact = (elapsed >= 1200) & (elapsed <= 5400)
            assert np.array_equal(exact, (lag >= PAD[0]) & (lag <= PAD[1]))
            for j, use in enumerate([(lag >= OLD[0]) & (lag <= OLD[1]), exact]):
                early = np.unique(rec[here[use]])
                def pick(a):
                    return a[rng[j].integers(len(a))] if len(a) else ""
                draws[j][i] = pick(far), pick(early)
    for j, result in enumerate(draws):
        assert result == V.picks(rec, site, hour, mid, bool(j))
    return draws


def prepare(kind, name):
    tables = [F.table(k, name) for k in L.KINDS[kind]]
    _, b, _, rec, site = tables[0]
    hour = F.stamp(rec)
    values = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for field, (v, *rest) in zip(L.KINDS[kind], tables):
            if field in ("pace", "depth"):
                v = v - F.usual(v, hour, rec, site)[:, None]
            if field == "pace":
                v = np.clip(v, -F.CUT, F.CUT)
            values.append(v)
        mid = np.nanmedian(b, axis=1)
    prev, nxt = F.window(values[0], -2, -1), F.window(values[0], 1, 2)
    histories = {m: np.column_stack([L.past(v, m) for v in values]) for m in range(1, 28)}
    draws = chosen(rec, site, hour, mid)
    indexes = {r: np.flatnonzero(rec == r) for r in np.unique(rec)}
    assert all(len(set(site[x])) == 1 for x in indexes.values())
    blank = np.full(histories[1].shape[1]*3 + 2, np.nan)
    for i in draws[0]:
        k = indexes[rec[i]]
        k = k[abs(F.turn(mid[k] - mid[i])) >= F.APART]
        a, old = draws[0][i]
        b, early = draws[1][i]
        for m, h in histories.items():
            if not np.isfinite(prev[i, m] + nxt[i, m]):
                continue

            def features(ix):
                ix = ix[np.isfinite(prev[ix, m])]
                if not len(ix):
                    return None
                angles = mid[ix] - mid[i]
                p = h[ix].copy()
                if kind == "side":
                    p[:, :4] *= np.cos(np.radians(angles))[:, None]
                distance = abs(F.turn(angles))
                near = p[distance.argmin()]
                count = np.isfinite(p).sum(axis=0)
                pooled = np.where(count, np.nansum(p, axis=0)/np.maximum(count, 1), np.nan)
                return np.r_[near, pooled, near - h[i], distance.min(), len(ix)]

            real = features(k)
            if real is None:
                continue
            objects = {r: features(indexes[r]) for r in {a, b, old, early} if r}
            base = (name, rec[i], site[i]+rec[i].split(".")[1][:8], hour[i],
                    nxt[i, m], prev[i, m], np.r_[h[i], m], real)
            for version, (other, earlier) in enumerate([(a, old), (b, early), (a, early)]):
                if objects.get(other) is None:
                    continue
                lag = objects.get(earlier)
                yield version, base + (objects[other], blank if lag is None else lag, 1.,
                                       i, m, other, earlier)


def subset(c, mask):
    return {key: x[mask] for key, x in c.items()}


def common(x, z):
    def key(c):
        result = {i: j for j, i in enumerate(zip(c["name"], c["track"], c["minute"]))}
        assert len(result) == len(c["y"])
        return result
    left, right = key(x), key(z)
    keys = [k for k in left if k in right]
    return np.array([left[k] for k in keys]), np.array([right[k] for k in keys])


def store(tag, rows):
    cache = ROOT.parent / ".clock-cache"
    cache.mkdir(exist_ok=True)
    np.savez_compressed(cache / (tag + ".npz"), **rows)


def read(tag):
    with np.load(ROOT.parent / ".clock-cache" / (tag + ".npz"), allow_pickle=False) as f:
        return dict(f)


def inputs(kind):
    dev, test = sets(kind)
    data = [[], [], []]
    for name in dev+test:
        for version, row in prepare(kind, name):
            data[version].append(row)
    keys = "name rec day hour y last own true strange earlier share track minute far old".split()
    tables = [{k: np.asarray(x) for k, x in zip(keys, zip(*rows), strict=True)} for rows in data]
    for d, bounds in zip(tables, (OLD, PAD)):
        F.HOUR = bounds
        try:
            official = L.cases(kind, dev+test)
        finally:
            F.HOUR = OLD
        for k in official:
            same(d[k], official[k])
    native, exact, fixed = tables
    for k in native.keys() - {"earlier", "old"}:
        same(native[k], fixed[k])
    left, right = common(fixed, exact)
    for k in fixed.keys() - {"strange", "far"}:
        same(fixed[k][left], exact[k][right])
    for label, names in [("development", dev), ("held", test)]:
        a, b = (subset(c, np.isin(c["name"], names)) for c in (native, exact))
        u, v = common(a, b)
        print(kind, label, "native", len(a["y"]), "exact", len(b["y"]), "kept", len(u),
              "lost", len(a["y"])-len(u), "added", len(b["y"])-len(u),
              "changed other_day", (a["far"][u] != b["far"][v]).sum(),
              "earlier", (a["old"][u] != b["old"][v]).sum())
    for suffix, d in zip(["original", "exact", "fixed"], tables):
        store(kind + suffix, d)
    print("direct feature checks, draws and fixed stranger panel agree")


PANELS = ["original", "exact", "fixed"]
PAIRS = [("true", "strange"), ("earlier", "strange"), ("true", "earlier")]


def forecast_models(kind, source, original=None):
    result = {}
    for what in ("true", "strange", "earlier"):
        if original is not None and what != "earlier":
            result[what] = original[what]
            continue
        pred = np.full(len(source["y"]), np.nan)
        for name in sets(kind)[1]:
            mask = source["name"] == name
            pred[mask] = L.learn(subset(source, ~mask), subset(source, mask), what)
        result[what] = pred
    return result


def contrast(c, pred, keys):
    a, b = keys
    ok = np.ones(len(c["y"]), bool) if "earlier" not in keys else np.isfinite(c["earlier"]).any(axis=1)
    report = L.more(c, pred[a], pred[b], ok)
    d = subset(c, ok)
    y, w = d["y"], F.weights(d)
    pieces = w * ((y - pred[b][ok])**2 - (y - pred[a][ok])**2)
    days, g = np.unique(d["day"], return_inverse=True)
    gains, norm = np.bincount(g, pieces), np.bincount(g, w*y**2)
    draw = np.random.default_rng(0).integers(len(days), size=(4000, len(days)))
    v = 100*gains[draw].sum(1)/norm[draw].sum(1)
    p = 100*gains.sum()/norm.sum()
    lo, hi, left, right = np.percentile(v, [2.5, 97.5, .5, 99.5])
    assert report.split() == (f"{p:+.1f}% ({lo:+.1f} to {hi:+.1f}, 99%: {left:+.1f} to {right:+.1f}), "
                              f"{len(y)} forecasts, {len(days)} days").split()
    return report, (p, lo, hi)


def model(kind):
    c, values = {}, {}
    for name in PANELS:
        source = read(kind + name)
        if name == "fixed":
            for key in source.keys() - {"earlier", "old"}:
                same(source[key], c["original"][key])
        c[name] = source
        values[name] = forecast_models(kind, source, values["original"] if name == "fixed" else None)
    ref = (F.HERE/"corrected/learn-test.txt").read_text(encoding="utf-8").splitlines()
    start = next(i for i, row in enumerate(ref) if row.startswith(kind.upper()+":"))
    for name in PANELS:
        k = np.isin(c[name]["name"], sets(kind)[1])
        held = subset(c[name], k)
        preds = subset(values[name], k)
        store(kind + name + "_pred", dict(held, **{"pred_"+key: a for key, a in preds.items()}))
        scores = [contrast(held, preds, pair) for pair in PAIRS]
        if name == "original":
            for (report, _), offset in zip(scores, (3, 5, 6)):
                assert " ".join(ref[start+offset].split()).endswith(" ".join(report.split())), (report, ref[start+offset])
            base = scores
        if name == "fixed":
            assert scores[0] == base[0]
        for keys, (report, (pt, lo, hi)), (_, (q, l, h)) in zip(PAIRS, scores, base):
            flag = abs(pt-q) >= .5 or ((lo <= 0 <= hi) != (l <= 0 <= h))
            print(kind, name, "/".join(keys), report.strip(), "gain_pp", f"{pt:+.5f}", "flag", bool(flag))


def stress(kind):
    def load(panel):
        return read(kind + panel + "_pred")
    a, b = load("original"), load("exact")
    x, y = common(a, b)
    for name, valid in [("targets", np.ones(len(x), bool)), ("matched_control", a["far"][x] == b["far"][y])]:
        c, d = subset(a, x[valid]), subset(b, y[valid])
        for k in ["rec", "name", "day", "y", "track", "minute", "true", "own"]:
            same(c[k], d[k])
        if name == "matched_control":
            same(c["strange"], d["strange"])
        w = F.weights(c)
        days, g = np.unique(c["day"], return_inverse=True)
        den = np.bincount(g, w*c["y"]**2)
        def pieces(t):
            return np.bincount(g, w*((t["y"]-t["pred_strange"])**2 - (t["y"]-t["pred_true"])**2))
        f, h = pieces(c), pieces(d)
        delta = h-f
        boots = np.random.default_rng(0).integers(len(days), size=(4000, len(days)))
        omit = 100*(delta.sum()-delta) / (den.sum()-den)
        ci = np.percentile(100*delta[boots].sum(1)/den[boots].sum(1), [2.5, 97.5])
        print(kind, name, len(w), len(days),
              *(f"{v:+.5f}" for v in (100*f.sum()/den.sum(), 100*h.sum()/den.sum(),
                                      100*delta.sum()/den.sum(), *ci, min(omit), max(omit))))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    verify()
    if mode == "linear":
        for kind in KINDS:
            linear(kind)
    elif mode == "inputs":
        for kind in KINDS:
            inputs(kind)
    elif mode in KINDS:
        model(mode)
    elif mode == "stress":
        print("outcome subset n days native integer change paired95_lo hi delete_min max")
        for kind in KINDS:
            stress(kind)
    else:
        raise SystemExit("expected linear, inputs, side, depth, rate, pace or stress")
