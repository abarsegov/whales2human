"""DI-01 to 03. Run weights, diagnosis and checks separately."""
import os
from pathlib import Path
import sys

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
import depth_now as D

ORDER = ("DD", "DF", "FD", "FF")


def panels():
    a, b = D.panels()
    assert [len(p["own"]) for p in (a, b)] == [652, 633]
    return a, b


def response(z, mode):
    if mode == "earlier":
        return z["earlier"] - z["own"]
    y = z["future"] - z["own"]
    if mode == "plant":
        y = y + .2*(z["current"] - z["own"])
    return y


def decompose(values, label):
    dd, df, fd, ff = [values[k] for k in ORDER]
    training = ((fd-dd)+(ff-df))/2
    scoring = ((df-dd)+(ff-fd))/2
    assert abs((training+scoring)-(ff-dd)) < 1e-9
    print(label, "train_at_D_F", f"{fd-dd:+.6f} {ff-df:+.6f}",
          "score_at_D_F", f"{df-dd:+.6f} {ff-fd:+.6f}")
    print(label, "total training scoring interaction",
          f"{ff-dd:+.6f} {training:+.6f} {scoring:+.6f} {ff-df-fd+dd:+.6f}")


def raw(a, b, mode, show=False):
    out = {}
    for fit_weight in "DF":
        _, _, solve = D.problem(a, b, mode=mode, files=fit_weight == "F")
        original, losses = solve(check=True)
        for score_weight in "DF":
            code = fit_weight + score_weight
            scores = losses @ D.block(b, score_weight == "F")[2]
            if fit_weight == score_weight:
                np.testing.assert_allclose(original, scores, atol=1e-8, rtol=0)
            out[code] = D.gain(scores)
            if show:
                print(mode, code, *(f"{v:.7f}" for v in scores), f"{out[code]:+.6f}")
    return out


def weights():
    a, b = panels()
    print("outcome fit/score H_MSE N_MSE saving_pct")
    for mode in ("real", "earlier"):
        d = raw(a, b, mode, True)
        if mode == "real":
            np.testing.assert_allclose([d["DD"], d["FF"]], [1.642742, 11.90311], atol=1e-5, rtol=0)
        else:
            assert abs(d["DD"]-7.61155) < 1e-5
        decompose(d, mode)
    print("DN-02 matched choices and DN-03 earlier example reproduced")


if __name__ == "__main__" and sys.argv[1] == "weights":
    weights()


def matrix(z):
    return D.forward(z, D.H), z["current"]-z["own"]


def update(train, test, y, w, check=False):
    x, c = train
    v, other = test
    mu = w @ x
    scale = np.sqrt(w @ (x-mu)**2)
    scale[scale < 1.e-10] = 1.
    x0, v0 = (x-mu)/scale, (v-mu)/scale
    t = np.column_stack((np.ones(len(x)), x0))
    p = np.column_stack((np.ones(len(v)), v0))
    root = np.sqrt(w)
    coef, _, rank, _ = np.linalg.lstsq(t*root[:, None], c*root, rcond=None)
    new = c - t @ coef
    fresh = other - p @ coef
    proj = np.max(abs(t.T @ (w * new)))
    assert proj < 1.e-7
    sd = np.sqrt(w @ new**2)
    cvar = w @ (c-w@c)**2
    fraction = sd**2/cvar if cvar > 1.e-20 else np.nan
    h = D.fit(x, y, v, w, check)
    slope = 0. if sd < 1.e-10 else ((w*new) @ (y-w@y))/(1.01*sd**2)
    pred = h + fresh*slope
    if check and sd >= 1.e-10:
        joint = D.fit(np.column_stack((x, new)), y, np.column_stack((v, fresh)), w, True)
        np.testing.assert_allclose(joint, pred, rtol=0, atol=1.e-7)
    return np.stack((h, pred)), int(rank), fraction, slope


def unpenalized(x, y, test, w):
    design = np.c_[np.ones(len(x)), x]
    beta = np.linalg.lstsq(design*np.sqrt(w[:, None]), y*np.sqrt(w), rcond=None)[0]
    return np.c_[np.ones(len(test)), test] @ beta


def diagnostics():
    a, b = panels()
    (x, c), (v, g) = matrix(a), matrix(b)
    for style in "DF":
        w, q = [D.block(z, style == "F")[2] for z in (a, b)]
        print("weights", style, "outcome method RMSE_H RMSE_full")
        for mode in ("earlier", "real"):
            y, target = [response(z, mode) for z in (a, b)]
            pred, rank, fraction, slope = update((x, c), (v, g), y, w, True)
            shifted = update((x, c+2*x[:, -1]+30), (v, g+2*v[:, -1]+30), y, w, True)[0]
            np.testing.assert_allclose(shifted, pred, atol=1.e-7, rtol=0)
            for method in ("original", "ordinary_least_squares", "orthogonal"):
                if method == "orthogonal":
                    guesses = pred
                else:
                    rule = unpenalized if method == "ordinary_least_squares" else (
                        lambda u, f, z, w: D.fit(u, f, z, w, True))
                    guesses = np.array([rule(t, y, z, w) for t, z in
                                        ((x, v), (np.c_[x, c], np.c_[v, g]))])
                rms = np.sqrt(((guesses-target)**2) @ q)
                print(mode, method, *(f"{r:.10f}" for r in rms))
                if mode == "earlier" and method == "ordinary_least_squares":
                    assert max(rms) < 1.e-7
            print("rank residual_variance_fraction slope", rank, f"{fraction:.7f} {slope:+.8f}")
        differences = []
        for col in x.T:
            old, new = update((x, c), (v, g), col, w, True)[0]
            differences.append(np.max(abs(old-new)))
        assert max(differences) < 1.e-7
        print("max H-column intervention difference", f"{max(differences):.3e}")
    print("joint fit and invariance under adding 2*earlier + 30 passed")


if __name__ == "__main__" and sys.argv[1] == "diagnosis":
    diagnostics()


def run_checks():
    from di_reference import reference

    a, b = panels()
    xt, xv = matrix(a), matrix(b)
    actual, target = [response(z, "real") for z in (a, b)]
    u, i, _ = D.block(a)
    v, j, _ = D.block(b)
    w = np.array([D.block(a, t)[2] for t in (False, True)])
    q = np.array([D.block(b, t)[2] for t in (False, True)])
    ref = reference(a, b)
    original = raw(a, b, "real")
    gains = {}
    passed = []
    wins = []
    for f, tag in enumerate("DF"):
        pred, rank, fraction, _ = update(xt, xv, actual, w[f], True)
        err = (pred-target)**2
        print("train", tag, "rank", rank, "fraction", f"{fraction:.6f}")
        for sw, score in enumerate("DF"):
            code = tag+score
            losses = err @ q[sw]
            gains[code] = D.gain(losses)
            print(code, "MSE", *(f"{l:.6f}" for l in losses), f"saving {gains[code]:+.6f}")
            for method, values in (("raw", original), ("orth", gains)):
                np.testing.assert_allclose(ref[method][code], values[code], atol=1.e-7, rtol=0)
        own = D.fit(D.forward(a, D.OWN), actual, D.forward(b, D.OWN), w[f], True)
        e = (own-target)**2 @ q[f]
        versus = 100*(1-(err[1]@q[f])/e)
        plant = update(xt, xv, response(a, "plant"), w[f], True)[0]
        test_plant = response(b, "plant")
        injection = D.gain((plant-test_plant)**2 @ q[f])
        print(tag*2, f"own MSE {e:.5f} saving vs own {versus:+.6f} planted {injection:+.6f}")
        passed.append(bool(versus > 0 and injection >= 5))
        print("group weight H_loss new_loss contribution_pp")
        scale = err[0]@q[f]
        contributions = []
        for d, name in enumerate(v):
            k = j == d
            mass = q[f, k].sum()
            r = err[:, k] @ q[f, k]
            contributions.append(100*(r[0]-r[1])/scale)
            print(name, f"{mass:.6f}", *(f"{s:.5f}" for s in r/mass), f"{contributions[-1]:+.6f}")
        assert np.isclose(sum(contributions), gains[tag*2])
        wins.append(int((np.array(contributions) > 0).sum()))
    print("independent calculations compared, all eight gains agree within 1e-7 points")
    decompose(gains, "orthogonal")

    def refit(tr, te):
        wt, qt = w*tr[i], q*te[j]
        wt /= wt.sum(1, keepdims=True)
        qt /= qt.sum(1, keepdims=True)
        values, ranks = [], []
        for h in range(2):
            z, r, _, _ = update(xt, xv, actual, wt[h])
            values.append(D.gain((z-target)**2 @ qt[h]))
            ranks.append(r)
        return values, ranks

    ones = [np.ones(len(names)) for names in (u, v)]
    assert np.allclose(refit(*ones)[0], [gains["DD"], gains["FF"]])
    omit = []
    for panel, names in enumerate((u, v)):
        for k, name in enumerate(names):
            args = list(ones)
            args[panel] = (np.arange(len(names)) != k).astype(float)
            item, rank = refit(*args)
            print(("omit_train", "omit_test")[panel], name, *(f"{p:+.5f}" for p in item), "rank", *rank)
            omit.append(item)
    rng = np.random.default_rng(23312097)
    draws, ranks = np.empty((4000, 2)), np.empty((4000, 2), dtype=int)
    for n in range(4000):
        left, right = [np.bincount(rng.integers(len(g), size=len(g)), minlength=len(g)) for g in (u, v)]
        draws[n], ranks[n] = refit(left, right)
    print("rank <6 in 4000 draws D F", *(ranks < 6).sum(0), "minimum", *ranks.min(0))
    for label, vals in zip(("DD", "FF", "FF-DD"), (draws[:, 0], draws[:, 1], draws[:, 1]-draws[:, 0])):
        print(label, "95pct", *(f"{v:+.6f}" for v in np.percentile(vals, [2.5, 97.5])))
    print("dates ahead DD FF total", *wins, len(v))
    print("gates DD>=5 lower>0 majority omissions FF>0 DD_own_and_plant FF_own_and_plant",
          bool(gains["DD"] >= 5), bool(np.percentile(draws[:, 0], 2.5) > 0),
          wins[0] > len(v)/2, bool(np.min(np.array(omit)[:, 0]) > 0), bool(gains["FF"] > 0), *passed)


if __name__ == "__main__" and sys.argv[1] == "checks":
    run_checks()
