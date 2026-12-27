"""Expected squared loss over every earlier pace track. See earlier-risk-plan.md."""
import sys
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "forecast")]
import erh_verify as direct
import forecast as F

DEV, TEST = (F.FILES[s][1] for s in ("development", "test"))
CACHE = ROOT.parent / ".earlier-cache"
H = "a whale of the hour"


def candidate_lists(name):
    v, b, _, rec, site = F.table("pace", name)
    hour = F.stamp(rec)
    s = np.rint(hour * 3600).astype(np.int64)
    assert abs(s - hour*3600).max() < 1e-5
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        z = np.clip(v - F.usual(v, hour, rec, site)[:, None], -F.CUT, F.CUT)
        whole = np.nanmean(z, 1)
        mid = np.nanmedian(b, 1)
    earlier = {}
    for i in range(len(rec)):
        lag = s[i] - s
        eligible = (site == site[i]) & (lag >= 1200) & (lag <= 5400)
        eligible &= np.isfinite(whole) & (abs(F.turn(mid - mid[i])) >= F.APART)
        earlier[i] = whole[eligible]
    return earlier


def audit():
    assert not F.PLAIN and F.HOUR == (20/60, 1.5)
    direct._test()
    print("one draw, held rows and gain_pp")
    for rule, target in [((20/60, 1.5), (19194, 3.99470)), ((1199.5/3600, 5400.5/3600), (19438, 3.00834))]:
        F.HOUR = rule
        train, held = (F.cases("pace", names) for names in (DEV, TEST))
        beta = F.fit(train, H, F.weights(train))
        gain, _, n, _ = F.skill(held, F.design(held, H) @ beta, F.weights(held))
        print(n, f"{100*gain:.6f}")
        assert n == target[0] and abs(100*gain-target[1]) < 1e-5
    print("set links minutes recordings days expanded_links single_option_minutes")
    CACHE.mkdir(exist_ok=True)
    for label, sample, names in [("dev", train, DEV), ("test", held, TEST)]:
        by_name = {name: candidate_lists(name) for name in names}
        pools = [by_name[s][i] for s, i in zip(sample["name"], sample["whale"])]
        eligible = np.array([len(pool) > 0 for pool in pools])
        assert np.array_equal(eligible, np.isfinite(sample["hour_mate"]))
        pools = [p for p in pools if len(p)]
        assert all(np.any(p == value) for p, value in zip(pools, sample["hour_mate"][eligible], strict=True))
        d = {key: v[eligible] for key, v in sample.items()}
        d["w"] = F.weights(sample)[eligible]
        lengths = np.array([len(p) for p in pools])
        d["mean"] = np.array([p.mean() for p in pools])
        d["var"] = np.array([p.var() for p in pools])
        for name in names:
            ix = d["name"] == name
            minute = set(zip(d["whale"][ix], d["minute"][ix]))
            single = ix & (lengths == 1)
            files = len(set(d["rec"][ix]))
            print(name, int(ix.sum()), len(minute), files, len(set(d["day"][ix])),
                  int(lengths[ix].sum()), len(set(zip(d["whale"][single], d["minute"][single]))))
            assert name in DEV or files >= 10
        np.savez_compressed(CACHE / (label + ".npz"), **d, lengths=lengths, values=np.concatenate(pools))


def read(label):
    with np.load(CACHE / (label + ".npz"), allow_pickle=False) as f:
        return dict(f)


MODELS = {"zero": [], "O": [1], "E": [3], "OC": [1, 2], "OE": [1, 3], "OCE": [1, 2, 3]}
CONTRASTS = [("O", "zero"), ("E", "zero"), ("OE", "O"), ("OC", "O"), ("OCE", "OE")]


def design(d):
    return np.column_stack([d[k] for k in ("y", "own", "another", "mean")])


def moments(d, pooled=False):
    x = design(d)
    z = x[:, :, None] * x[:, None, :]
    if not pooled:
        z[:, 3, 3] += d["var"]
    return d["w"][:, None, None] * z


def coefficients(q, tag):
    # Row vector for computing residuals as y minus the fitted value.
    residual = np.zeros(q.shape[:-1])
    residual[..., 0] = 1.
    cols = MODELS[tag]
    if cols:
        block = q[..., cols, :][..., :, cols]
        b = q[..., cols, 0]
        residual[..., cols] = -np.linalg.solve(block, b[..., None])[..., 0]
    return residual


def score(train, test, new="OCE", base="OE"):
    def risk(tag):
        x = coefficients(train, tag)
        return np.einsum("...i,...ij,...j->...", x, test, x)
    return 100 * (risk(base) - risk(new)) / test[..., 0, 0]


def split_days(d, z, names):
    out = {}
    for name in names:
        sel = d["name"] == name
        day, ix = np.unique(d["day"][sel], return_inverse=True)
        total = np.zeros((len(day), 4, 4))
        np.add.at(total, ix, z[sel])
        out[name] = total
    return out


def resample(blocks, rng):
    q = np.zeros((4000, 4, 4))
    for data in blocks.values():
        n = len(data)
        idx = rng.integers(n, size=(4000, n))
        q += data[idx].sum(1)
    return q


def validate(train, held, pooled):
    X, Z = design(train), design(held)
    q = moments(train, pooled).sum(0)
    row = moments(held, pooled)
    def pools(d):
        if pooled:
            return d["mean"][:, None]
        return np.split(d["values"], np.cumsum(d["lengths"])[:-1])
    a, b = pools(train), pools(held)
    for name, ix in MODELS.items():
        r = coefficients(q, name)
        if 3 in ix:
            beta = direct.solve(train["y"], train["w"], X[:, ix[:-1]], a)
            loss = direct.loss(beta, held["y"], Z[:, ix[:-1]], b)
        else:
            scale = np.sqrt(train["w"])
            beta = np.linalg.lstsq(X[:, ix]*scale[:, None], train["y"]*scale, rcond=None)[0]
            loss = (held["y"] - Z[:, ix] @ beta)**2
        assert np.allclose(-r[ix], beta, rtol=0, atol=1e-10)
        assert np.allclose(np.einsum("i,nij,j->n", r, row, r), held["w"]*loss, rtol=0, atol=1e-10)


def estimates():
    train, test = read("dev"), read("test")
    for pooled in (False, True):
        validate(train, test, pooled)
        rng = np.random.default_rng(2331)
        t = split_days(train, moments(train, pooled), DEV)
        u = split_days(test, moments(test, pooled), TEST)
        tr, te = np.concatenate(list(t.values())), np.concatenate(list(u.values()))
        a, b = tr.sum(0), te.sum(0)
        boot_a, boot_b = resample(t, rng), resample(u, rng)
        print("pooled" if pooled else "expected", "direct checks passed. pp and refitted 95%")
        for new, base in CONTRASTS:
            ci = np.percentile(score(boot_a, boot_b, new, base), [2.5, 97.5])
            print(new, base, *(f"{v:+.6f}" for v in (score(a, b, new, base), *ci)))
        gains = [score(a, series.sum(0)) for series in u.values()]
        print("OCE vs OE by test set", *(f"{x:+.6f}" for x in gains))
        omit_train, omit_test = score(a-tr, b), score(a, b-te)
        print("delete one train day, one test day",
              *(f"{x:+.6f}" for x in (min(omit_train), max(omit_train), min(omit_test), max(omit_test))))
        if not pooled:
            passed = score(a, b) >= 2 and ci[0] > 0 and sum(x > 0 for x in gains) >= 4
            passed &= min(omit_train) > 0 and min(omit_test) > 0
        else:
            passed &= score(a, b) >= 0
    print("primary gate", bool(passed))


def perturb(d, how):
    if how == "null":
        return dict(d, y=.75*d["own"])
    if how == "plant":
        return dict(d, y=d["y"] + .2*(d["group"]-d["own"]))
    if how == "day":
        recs, r = np.unique(d["rec"], return_inverse=True)
        day, i = np.unique(d["day"], return_inverse=True)
        w = d["w"] / np.bincount(r, d["w"])[r]
        w = w / np.bincount(i, w)[i]
        assert np.allclose(np.bincount(i, w), 1)
        return dict(d, w=w)
    if how == "first":
        target = list(zip(d["name"], d["whale"]))
        start = {}
        for k, m in zip(target, d["minute"]):
            start[k] = min(m, start.get(k, m))
        mask = np.array([m == start[k] for k, m in zip(target, d["minute"])])
        first = {k: v[mask] for k, v in d.items() if k not in ("lengths", "values")}
        assert np.isclose(first["share"].sum(), len(start))
        first["w"] = F.weights(first)
        return first
    assert how == "field"
    return d


def stress():
    dev, test = read("dev"), read("test")
    results = {}
    print("sample train_links held_links OCE_over_OE pp 95_refit OCE_over_OE_pooled")
    for label in ("field", "day", "first", "null", "plant"):
        train, held = (perturb(d, label) for d in (dev, test))
        raw, pooled = (score(moments(train, p).sum(0), moments(held, p).sum(0)) for p in (False, True))
        rng = np.random.default_rng(2331)
        a = resample(split_days(train, moments(train), DEV), rng)
        b = resample(split_days(held, moments(held), TEST), rng)
        lo, hi = np.percentile(score(a, b), [2.5, 97.5])
        print(label, len(train["y"]), len(held["y"]), *(f"{v:+.6f}" for v in (raw, lo, hi, pooled)))
        results[label] = raw
    lift = results["plant"] - results["field"]
    print("plant minus field", f"{lift:+.6f}", "controls pass", bool(lift >= 2 and abs(results["null"]) < 1e-7))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode == "support":
        audit()
    elif mode == "estimates":
        estimates()
    elif mode == "stress":
        stress()
    else:
        raise SystemExit("expected support, estimates or stress")
