"""Exploratory four-second specificity checks on the paired wearer alert."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wearer_alert as a
import wearer_check as independent

S = 10**9
DEV, LATE = a.DEV, a.LATE


def recount(path, original):
    streams = independent.load(path)
    check = independent.issues(streams)
    roster = {(q['tag'], q['rec'], q['line']) for q in check}
    assert len(check) == len(roster) == len(original)
    assert roster == {q.key for q, *_ in original}
    base = {q.key: w for q, _, w, *_ in original}
    for tags in (DEV, LATE):
        n = [[], []]
        equal = [0, 0]
        for q in check:
            if q['tag'] not in tags:
                continue
            seq = streams[q['tag'], q['rec']]
            t = next(z['t'] for z in seq if z['line'] == q['line'])
            after = [(z['t']-t, z['line']) for z in seq
                     if z['role'] == 1 and z['focal'] == '1.0' and z['t'] > t]
            wait, mark = min(after+[(9*S, -1)])
            assert wait == base[q['tag'], q['rec'], q['line']]
            for k in (0, 1):
                end = (3+k)*S
                if wait <= end:
                    n[k].append(mark)
                equal[k] += int(wait == end)
        print("check", tags[0], "marked distinct exact at 3,4",
              [(len(ids), len(set(ids)), e) for ids, e in zip(n, equal)])


def predictors(pool):
    by = defaultdict(list)
    x, new, fake, own = [], [], [], []
    for i, (q, movement, *_) in enumerate(pool):
        by[q.key[:2]].append(i)
        g, u, rival = q.predict(4*S)
        v, lag = np.log(q.bp/S), q.lag/S
        x.append([v, v*v, lag, abs(lag), g/1000, (g/1000)**2, *movement[q.last, 2]])
        new.append((g-u)/1000)
        fake.append((g-rival)/1000)
        own.append(max(0, g-4000)/2000)
    shift = [np.zeros(len(pool)), np.zeros(len(pool))]
    for group in by.values():
        group.sort(key=lambda i: (pool[i][0].t, pool[i][0].last))
        for k, i in enumerate(group):
            q = pool[i][0]
            for delta, target in zip((1, -1), shift):
                peer = pool[group[(k+delta) % len(group)]][0]
                g, _, s = q.predict(peer.ap)
                target[i] = (g-s)/1000
    print("no other issue in REC", sum(len(z) == 1 for z in by.values()))
    return [np.array(x)]+[np.column_stack([x, v]) for v in [new, *shift, fake, own]]+[
        np.column_stack([x, fake, own]), np.column_stack([x, fake, own, new])]


def f(v):
    return " ".join("%.8f" % x for x in v)


def run(label, pool, full=False):
    print(label)
    X = predictors(pool)
    tags = np.array([q.b.tag for q, *_ in pool])
    y = np.array([int(row[2] <= 4*S) for row in pool])
    inds = list(range(8)) if full else [0, 1, 6, 7]
    probs = np.full((len(y), len(inds)), np.nan)
    for tag in [*DEV, None]:
        test = tags == tag if tag else np.isin(tags, LATE)
        if not np.any(test):
            continue
        train = np.isin(tags, DEV) & ~test
        for j, i in enumerate(inds):
            probs[test, j] = a.fit(X[i], y, tags, train, test)[0]
    assert np.isfinite(probs).all()
    loss = (probs-y[:, None])**2
    influential = []
    for panel, dates in (("dev", DEV), ("later", LATE)):
        ds = [t for t in dates if np.any(tags == t)]
        select = np.isin(tags, dates)
        delta = loss[:, 0]-loss[:, 1]
        daily = np.array([loss[tags == t].mean(axis=0) for t in ds])
        avg = daily.mean(axis=0)
        gain = daily[:, 0]-daily[:, 1]
        cond = daily[:, -2]-daily[:, -1]
        deletes = (sum(cond)-cond)/(len(ds)-1)
        top = ds[np.argmax(gain)]
        influential.append(top)
        print(panel, sum(select), sum(y[select]), "base-gain date/issue wins top",
              f([gain.mean(), delta[select].mean()]), sum(gain > 0), top)
        print("vs both hinges", f([cond.mean(), min(deletes), max(deletes)]), "wins", sum(cond > 0))
        if full:
            ref = .04620248 if panel == "dev" else .00302771
            assert abs(gain.mean()-ref) < 1e-7
            print("Briers base actual future past fixedA fixedB both plus", f(avg))
            print("vs rivals", f(avg[2:6]-avg[1]))
            print("specificity", all(avg[1] < avg[2:6]) and cond.mean()>0 and
                  sum(cond > 0) >= 4 and min(deletes)>0)
            for t, v, c in zip(ds, gain, cond):
                print(t, sum(tags == t), sum(y[tags == t]), f([v, c]))
            contributions = []
            for outcome in (1, 0):
                mask = (y == outcome)
                part = np.mean([np.mean((delta*mask)[tags == t]) for t in ds])
                print("group, issue mean, weighted contribution", outcome,
                      f([delta[select & mask].mean(), part]))
                contributions.append(part)
            assert abs(sum(contributions)-gain.mean()) < 1e-10
    return influential


def main(paths):
    rows = a.prepare(paths[0], paths[1], paths[2:], False)
    recount(paths[0], rows)
    top = run("all", rows, True)
    for drop in top:
        run("delete "+drop, [z for z in rows if z[0].b.tag != drop])
    run("unshared and later marker", [z for z in rows if z[3] and z[4] > 4*S])


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))
