"""Check the earlier-A forecast against B timing and pre-pair movement."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wearer_projection as p

S = 10**9
RELEASE = {"sw114b": 23390, "sw078a": 35600, "sw085a": 34260}
DEV, LATE = p.views.DEV, p.views.LATE


def cuts(t, rate, guard):
    def ix(h):
        return -(-int(2*rate)*(t-S*h)//(2*S))
    a, b = ix(guard+10), ix(guard)
    assert b-a == int(10*rate)
    return a, b


def features(z, rate):
    depth, pitch, roll = z[:, :3].T
    x = np.arange(len(z))/rate
    x -= x.mean()
    slope = (x @ (depth-depth.mean())) / (x @ x)
    acc = np.diff(z[:, 3:], axis=0)*rate
    turn = np.angle(np.exp(1j*np.diff(z[:, 1:3], axis=0)))*rate
    return np.array([depth.mean(), slope, abs(slope), np.sin(pitch).mean(),
                     np.cos(roll).mean(), np.log1p(np.sqrt((acc**2).sum(axis=1).mean())),
                     *np.log1p(np.sqrt((turn**2).mean(axis=0)))])


def tests():
    for fs in [10., 12.5]:
        a, b = cuts(22*S, fs, 2)
        assert (a, b) == (10*fs, 20*fs)
        assert cuts(22*S+1, fs, 2) == (a+1, b+1)
        z = np.zeros((int(fs*10), 6))
        z[:, 0] = np.arange(len(z))*2/fs
        assert np.allclose(features(z, fs)[1:], [2, 2, 0, 1, 0, 0, 0])


def sensors(dirs, roster):
    manifest = Path(__file__).with_name("wearer-alert.sha256")
    views = []
    maximum_layout_error = 0.
    movement = {}
    for line in manifest.read_text(encoding="utf8").splitlines():
        digest, name = line.split()
        path = next(d/name for d in dirs if (d/name).is_file())
        assert sha256(path.read_bytes()).hexdigest() == digest
        tag = "sw"+name[5:9]
        assert tag not in movement and tag in DEV+LATE
        day = date(2000+int(name[2:4]), 1, 1)+timedelta(days=int(tag[2:5])-1)
        fields = ["p", "pitch", "roll", "A"]
        mat = loadmat(path, variable_names=fields+["fs"], squeeze_me=True)
        fs = float(mat["fs"])
        z = np.column_stack([mat[k] for k in fields])
        assert z.shape[1] == 6 and fs in (10., 12.5)
        stop = min(len(z)-int(60*fs), int((RELEASE.get(tag, 10**7)-30)*fs))
        movement[tag] = {}
        rows = [q for q in roster if q.b.tag == tag]
        for q in rows:
            t = min(q.a.t, q.b.t)
            for guard in [2, 5]:
                a, b = cuts(t, fs, guard)
                if not (0 <= a < b <= stop and np.isfinite(z[a:b]).all()):
                    continue
                assert (b-1)*2*S < int(2*fs)*(t-guard*S) <= b*2*S
                vec = features(z[a:b], fs)
                # Destroy the next samples. A fresh slice must be invariant.
                w = z[a:b+int(fs*6)].copy()
                w[b-a:] = np.nan
                layout_error = float(np.max(np.abs(vec-features(w[:b-a], fs))))
                maximum_layout_error = max(maximum_layout_error, layout_error)
                assert layout_error <= 1e-10, layout_error
                past = z[a:b+int(fs*6)].copy(order="K")
                past[b-a:] = np.inf
                assert np.allclose(vec, features(past[:b-a], fs), rtol=0, atol=1e-10)
                movement[tag][q.last, guard] = vec
        n = [sum((q.last, g) in movement[tag] for q in rows) for g in [2, 5]]
        views.append(["S06", "v2", name, digest, day, tag, "dev" if tag in DEV else "later",
                      fs, 0, len(z)/fs, stop/fs, len(rows), *n, "S19A same tag, reused"])
        print("sensor", day, tag, fs, len(rows), *n)
    assert set(movement) == set(DEV+LATE)
    with Path("wearer-sensors.private.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f)
        out.writerow("source version name digest date tag split rate start end stop_before issues guard2 guard5 use".split())
        out.writerows(views)
    print("max absolute feature difference across array layouts", maximum_layout_error)
    return movement


def prepare(roles, parent, dirs, audit):
    tests()
    p.views.audit(roles)
    m = p.load(parent)
    data = []
    for tags, known in [(DEV, 435), (LATE, 109)]:
        streams, _, shared = m.read(roles, tags)
        issues = []
        for seq in streams.values():
            seq.sort(key=lambda z: (z.t, z.line))
            issues.extend(p.enroll(seq, Counter()))
        assert len(issues) == known
        data.append((issues, streams, shared))
    moves = sensors(dirs, data[0][0]+data[1][0])
    print("input audit passed", flush=True)
    if audit:
        return
    rows = []
    for issues, streams, shared in data:
        for q in issues:
            tag, rec, _ = q.key
            seq = streams[tag, rec]
            h = [z for z in p.enroll(p.hide_future(seq, q.t), Counter()) if z.t == q.t]
            assert len(h) == 1 and h[0].stamps == q.stamps and h[0].ids == q.ids
            assert h[0].predict(0) == q.predict(0)
            wait = min([z.t-q.t for z in seq if z.wearer and z.t > q.t]+[9*S])
            rows.append((q, moves[tag], wait, not q.ids & shared, seq[-1].t-q.t))
    return rows

def fit(x, y, days, train, test):
    assert not set(days[train]) & set(days[test])
    assert set(days[train]) <= set(DEV)
    n = int(sum(train))
    a, b = x[train], y[train]
    c = Counter(days[train])
    w = np.array([n/len(c)/c[t] for t in days[train]])
    mu = np.average(a, axis=0, weights=w)
    sd = np.sqrt(np.average((a-mu)**2, axis=0, weights=w))
    sd[np.ptp(a, axis=0) == 0] = 1
    z = np.column_stack([np.ones(len(x)), (x-mu)/sd])
    h = z[train]
    pen = np.full(h.shape[1], 4.)
    pen[0] = 0.
    def fun(coef):
        v = h @ coef
        loss = w @ (np.logaddexp(0, v)-b*v)+.5*(pen*coef) @ coef
        grad = h.T @ (w*(expit(v)-b))+pen*coef
        return loss, grad
    beta = np.zeros(len(pen))
    for _ in range(80):
        val, grad = fun(beta)
        if np.linalg.norm(grad, ord=np.inf) < 1e-8:
            break
        pr = expit(h @ beta)
        step = np.linalg.solve((h.T*(w*pr*(1-pr))) @ h+np.diag(pen), grad)
        for k in range(30):
            candidate = beta-step*(.5**k)
            if fun(candidate)[0] <= val+1e-11:
                beta = candidate
                break
    assert max(abs(fun(beta)[1])) < 1e-7
    check = minimize(fun, np.zeros(len(beta)), method="BFGS", jac=True,
                     options={"gtol": 1e-9, "maxiter": 500})
    estimate = expit(z[test] @ beta)
    disagreement = np.max(abs(estimate-expit(z[test] @ check.x)))
    assert disagreement < 2e-6, disagreement
    return estimate, beta[-1], disagreement


def compare(label, rows, guard=2, horizon=3, movement=True, clear=False, edge=False, full=False):
    pool = [(q, moves[q.last, guard], wait, remaining)
            for q, moves, wait, ok, remaining in rows
            if (q.last, guard) in moves and (not clear or ok) and (not edge or remaining > horizon*S)]
    days = np.array([q.b.tag for q, *_ in pool])
    time = np.array([w for _, _, w, _ in pool])
    y = (time <= horizon*S).astype(float)
    groups = defaultdict(list)
    baseline, cue, order = [], [], []
    for i, (q, v, wait, remaining) in enumerate(pool):
        g, update, _ = q.predict(0)
        logbp, lag, prior = np.log(q.bp/S), q.lag/S, g/1000
        row = [logbp, logbp**2, lag, abs(lag), prior, prior**2]
        baseline.append(row+list(v) if movement else row)
        cue.append((g-update)/1000)
        groups[q.key[:2]].append(i)
        order.append((q.t, q.last))
    shifts = [np.empty(len(pool)) for _ in range(2)]
    for idx in groups.values():
        idx.sort(key=order.__getitem__)
        for arr, off in zip(shifts, [-1, 1]):
            for i, j in zip(idx, np.roll(idx, off)):
                q, donor = pool[i][0], pool[j][0]
                g, _, rival = q.predict(donor.ap)
                arr[i] = (g-rival)/1000
    cue = np.asarray(cue)
    models = [np.asarray(baseline), np.column_stack([baseline, cue])]
    if full:
        models.extend(np.column_stack([baseline, v]) for v in shifts)
        print("moved cues", [int(sum(abs(v-cue) > 1e-10)) for v in shifts])
    estimates = np.full((len(pool), len(models)), np.nan)
    coefs, errors = [], []
    for tag in DEV+[None]:
        test = (days == tag) if tag else np.isin(days, LATE)
        if not np.any(test):
            continue
        train = np.isin(days, DEV) & ~test
        for j, x in enumerate(models):
            pred, slope, diff = fit(x, y, days, train, test)
            estimates[test, j] = pred
            if j == 1:
                coefs.append(slope)
            errors.append(diff)
    assert np.isfinite(estimates).all()
    losses = (estimates-y[:, None])**2
    print(label, "all-dev slope", round(coefs[-1], 7), "max optimizer diff", "%.2e" % max(errors))
    for name, panel, minimum in [("DEV", DEV, 300), ("LATE", LATE, 75)]:
        idx = np.isin(days, panel)
        tags = [t for t in panel if t in days]
        daily = np.array([losses[days == t].mean(axis=0) for t in tags])
        scores = daily.mean(axis=0)
        gain = daily[:, [0]]-daily[:, 1:]
        deletes = (gain[:, 0].sum()-gain[:, 0])/(len(tags)-1)
        active = len(set(days[idx & (cue > 0)]))
        print(name, int(sum(idx)), int(sum(y[idx])), len(tags), active,
              "savings", np.round(gain.mean(axis=0), 8), "wins", int(sum(gain[:, 0]>0)),
              "delete min/max", round(min(deletes), 7), round(max(deletes), 7))
        if not full:
            continue
        ok = (sum(idx) >= minimum and active >= 5 and gain[:, 0].mean() >= .001
              and sum(gain[:, 0]>0) >= 4 and min(deletes)>0 and coefs[-1]>0
              and all(scores[1] < scores[2:]))
        print("scores", np.round(scores, 8), "passes", bool(ok))
        for t, g in zip(tags, gain):
            print("date", t, sum(days == t), int(sum(y[days == t])), "%.8f" % g[0])
        for flag in [False, True]:
            sel = idx & ((cue > 0) == flag)
            m = np.array([v for _, v, _, _ in pool])[sel]
            edge_n = sum(remaining <= horizon*S for keep, (_, _, _, remaining)
                         in zip(sel, pool) if keep)
            print("advance", flag, int(sum(sel)), int(sum(y[sel])), "edge", edge_n,
                  "motion", np.round(m.mean(axis=0), 5))
        worst = np.flatnonzero(idx)[np.argmax(losses[idx, 1]-losses[idx, 0])]
        print("worst", pool[worst][0].key, y[worst], np.round(estimates[worst, :2], 6))


def run(args):
    only = args[0] == "--audit"
    if only:
        args = args[1:]
    rows = prepare(Path(args[0]), Path(args[1]), list(map(Path, args[2:])), only)
    if only:
        return
    for q, *_ in rows:
        if q.b.tag == "sw091a":
            assert q.t+4*S < (6432-12)*S or min(q.stamps)-15*S > (6432+12)*S
        if q.b.tag in ("sw061b", "sw119a"):
            stop = 26830 if q.b.tag == "sw061b" else 33470
            assert q.t+4*S < (stop-30)*S
    compare("primary", rows, full=True)
    compare("no motion", rows, movement=False)
    compare("guard five", rows, guard=5)
    compare("unshared", rows, clear=True)
    compare("later mark", rows, edge=True)
    compare("two seconds", rows, horizon=2)
    compare("four seconds", rows, horizon=4)


if __name__ == "__main__":
    run(sys.argv[1:])
