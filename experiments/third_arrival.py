"""TAT. Forecast occupied seconds after a scheduled third acoustic arrival."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import tat_fit_check
import tat_frame
import tat_verify

YEARS = (2022, 2023, 2024)
TABLES = {
    2022: "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    2023: "fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d",
    2024: "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
}
MARKS = {
    2022: "cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc",
    2023: "ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03",
    2024: "24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625",
}


def inventory():
    rows, occupied, stamps = [], set(), set()
    for year in YEARS:
        raw = (ROOT/"slow-listeners"/f"{year}-recordings.csv").read_bytes().replace(b"\r\n", b"\n")
        assert sha256(raw).hexdigest() == TABLES[year]
        for row in csv.DictReader(raw.decode().splitlines()):
            name, length = row["recording"].split(".")[1], int(row["seconds"])
            dt = datetime.strptime(name, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            start = int(dt.timestamp())
            assert name not in stamps
            stamps.add(name)
            rows.append((start, year, name, length))
            if year != 2023:
                occupied.add(start//604800)
    keep = {y: {} for y in YEARS}
    stop, excluded = 0, Counter()
    for start, year, name, length in sorted(rows):
        assert start >= stop and length > 0
        stop = start+length
        if start//86400 != (stop-1)//86400:
            excluded[year, "midnight"] += 1
        elif year == 2023 and start//604800 in occupied:
            excluded[year, "week"] += 1
        else:
            keep[year][name] = (start//86400, length)
    return keep, excluded


def records(cache, year, names):
    import duckdb
    path = cache / f"{year}.parquet"
    assert sha256(path.read_bytes()).hexdigest() == MARKS[year]
    with duckdb.connect(config={"threads": 1, "memory_limit": "550MB"}) as db:
        raw = db.execute("""
            select recording, second, x, y, up, loud, low from read_parquet(?,file_row_number=true)
            where round(loud::double,1)>11.8 and round(alike::double,2)>0.4
            order by recording, second, file_row_number
        """, [str(path)]).fetchnumpy()
    rec = raw["recording"]
    edges = np.r_[0, np.flatnonzero(rec[1:] != rec[:-1])+1, len(rec)]
    borders = {rec[l]: (l, r) for l, r in zip(edges, edges[1:])}
    for name in names:
        l, r = borders.get(name, (0, 0))
        if r == l:
            yield name, (np.empty(0),)*4
            continue
        xyz = np.column_stack([raw[k][l:r] for k in ("x", "y", "up")]).astype(float)
        norm, az = tat_frame.project(year, xyz)
        good = abs(norm-1) < .12
        yield name, (raw["second"][l:r][good].astype(float), az[good],
                     np.round(raw["loud"][l:r][good].astype(float), 1),
                     np.round(raw["low"][l:r][good].astype(float), 2))


def distance(x, y):
    return abs((x-y+180) % 360-180)


def sectors(az):
    # Every mark belongs to at most three 4-degree grid neighborhoods.
    k = np.rint(az/4).astype(int)
    idx = np.tile(np.arange(len(az)), 3)
    center = (4*np.concatenate([k-1, k, k+1])+180) % 360-180
    ok = distance(az[idx], center) < 6
    groups = center[ok]
    # The three copies of the input must be merged back in timestamp order.
    order = np.lexsort((idx[ok], groups))
    ix, g = idx[ok][order], groups[order]
    edges = np.r_[0, np.flatnonzero(g[1:] != g[:-1])+1, len(g)]
    return {int(g[l]): ix[l:r] for l, r in zip(edges, edges[1:]) if l < r}


def events(t, az, loud, low, g, ix):
    ts = t[ix]
    starts = np.r_[0, np.flatnonzero(np.diff(ts) > .7)+1]
    stop = np.r_[starts[1:], len(ts)]
    gap = np.r_[True, ts[starts[1:]]-ts[stop[:-1]-1] > 2.5, True]
    eligible = np.flatnonzero(gap[1:] & gap[:-1] & (ts[stop-1]-ts[starts] < .6))
    if len(eligible) < 2:
        return np.empty(0)
    first = starts[eligible]
    peak = first.copy()
    for j in np.flatnonzero(stop[eligible] > first+1):
        peak[j] += np.argmax(loud[ix[first[j]:stop[eligible[j]]]])
    keep = (low[ix[peak]] > .55) & (distance(az[ix[peak]], g) < 4)
    return ts[first[keep]]


def schedule(data, length, stats=None):
    t, az, loud, low = data
    if stats is None:
        stats = Counter()
    indices = sectors(az)
    candidates = []
    for g, ix in indices.items():
        if len(ix) < 2:
            continue
        es = events(t, az, loud, low, g, ix)
        gap = np.diff(es)
        for j in np.flatnonzero((gap >= 4.3) & (gap <= 8)):
            a, b, p = es[j], es[j+1], es[j+1]+gap[j]
            stats["grid_pairs"] += 1
            if b < 60 or p+24 > length:
                stats["edges"] += 1
                continue
            candidates.append((b, g, a, p, es))
    last = -np.inf
    result = []
    for b, g, a, p, es in sorted(candidates, key=lambda v: v[:2]):
        if b-last < 45:
            stats["cooldown"] += 1
            continue
        lock = b+3.2
        best = None
        for k, ix in indices.items():
            if len(ix) < 12 or distance(k, g) < 30:
                continue
            ts = t[ix]
            i, j, h = np.searchsorted(ts, [lock-40, lock-10, lock])
            if h-i < 12 or h-j < 3:
                continue
            delta = np.diff(ts[i:h])
            count = int(np.count_nonzero((delta > .25) & (delta < 1.6)))
            if count >= 8:
                rank = (count, h-i, -k)
                if best is None or rank > best:
                    best = rank
        if best is None:
            stats["no_target"] += 1
            continue
        last = b
        hit = int(np.any((es >= p-.8) & (es <= p+.8)))
        result.append((float(b), g, float(a), -best[2], hit))
    return result


def occupied(t, start, seconds):
    return np.unique(np.floor(t[(t >= start) & (t < start+seconds)]-start)).size


def features(data, row):
    t, az, loud, _ = data
    b, g, a, k, hit = row
    p = b+(b-a)
    c = p+4
    dk, dg = distance(az, k), distance(az, g)
    target = t[dk < 6]
    background = t[(dg >= 12) & (dk >= 12)]
    X = [occupied(v, c-left, left-right) for v in (target, background)
         for left, right in [(5, 0), (10, 5), (20, 10), (40, 20)]]
    X.extend([occupied(target, a-20, 20), b-a, distance(g, k),
              loud[(dg < 6) & (t >= b) & (t < b+.6)].max(),
              occupied(t[dg < 6], b-20, 20)])
    any_mark = int(np.any((dg < 6) & (t >= p-.8) & (t <= p+.8)))
    assert any_mark >= hit
    return (*X, any_mark, hit)


def audit(data, length, chosen):
    by_angle = sectors(data[1])
    for k in range(-180, 180, 4):
        expected = np.flatnonzero(distance(data[1], k) < 6)
        assert np.array_equal(expected, by_angle.get(k, []))
    assert tat_verify.decisions(*data, length) == chosen
    for row in chosen:
        b, g, a, k, _ = row
        c = b+(b-a)+4
        before = tuple(v[data[0] < b+3.2] for v in data)
        assert [r[:4] for r in schedule(before, length) if r[0] <= b] == [
            r[:4] for r in chosen if r[0] <= b]
        prefix = tuple(v[data[0] < c] for v in data)
        added = ([c, c+.5, c+1, c+3], [k, g, k, g], [30.]*4, [.95]*4)
        changed = tuple(np.r_[v, tail] for v, tail in zip(prefix, added))
        for d in [prefix, changed]:
            assert [r for r in schedule(d, length) if r[0] <= b] == [r for r in chosen if r[0] <= b]
            assert features(d, row) == features(data, row)


def panel(cache, file):
    names, excluded = inventory()
    collect = []
    for year in YEARS:
        stats = Counter()
        chosen_files, verified, mutations, nhits, cases = 0, 0, 0, 0, []
        for i, (name, data) in enumerate(records(cache, year, names[year])):
            day, length = names[year][name]
            if len(data[0]) == 0:
                stats["empty"] += 1
            rows = schedule(data, length, stats)
            if i % 17 == 0 or (rows and nhits < 25):
                audit(data, length, rows)
                verified += 1
                mutations += len(rows)
            chosen_files += int(bool(rows))
            nhits += sum(r[-1] for r in rows)
            for row in rows:
                b, g, a, k, hit = row
                c = b+(b-a)+4
                X = features(data, row)
                # Outcome stored locally for a different mode, never used for scheduling.
                target = data[0][distance(data[1], k) < 6]
                y = occupied(target, c, 20)
                cases.append((day, hit))
                collect.append([year, day, *X, y])
        assert len(cases) == stats["grid_pairs"]-sum(stats[k] for k in ["edges", "cooldown", "no_target"])
        print(year, f"midnight={excluded[year,'midnight']} shared_week={excluded[year,'week']}",
              f"files={len(names[year])} empty={stats['empty']} selected={chosen_files}")
        print(" ", *(f"{k}={stats[k]}" for k in ("grid_pairs", "edges", "cooldown", "no_target")))
        print("  opportunities", len(cases), "days", len(set(d for d, _ in cases)),
              "weeks", len(set(d//7 for d, _ in cases)))
        for flag in [1, 0]:
            days = [d for d, h in cases if h == flag]
            print("  hit" if flag else "  miss", len(days), "days", len(set(days)))
        print("  independently checked files", verified, "schedules with cutoff tests", mutations)
    matrix = np.asarray(collect, dtype="<f8")
    assert matrix.shape[1] == 18 and np.isfinite(matrix).all()
    print("Input digests and dual projections passed. Local panel SHA256", sha256(matrix.tobytes()).hexdigest())
    np.save(file, matrix, allow_pickle=False)


def grouped(day):
    days, which, n = np.unique(day, return_inverse=True, return_counts=True)
    return days, which, 1.0/n[which]


class Forecast:
    def __init__(self, file):
        m = np.load(file, allow_pickle=False)
        assert m.shape[1] == 18 and np.isfinite(m).all()
        print("Local panel SHA256", sha256(m.tobytes()).hexdigest())
        self.year, self.day = m[:, :2].astype(int).T
        self.X, self.any, self.hit, self.y = m[:, 2:-3], m[:, -3], m[:, -2], m[:, -1]
        self.train = self.year == 2023
        te = ~self.train
        self.weight = grouped(self.day[self.train])[2]
        days, self.ix, self.w = grouped(self.day[te])
        self.weeks, self.wix = np.unique(days//7, return_inverse=True)
        self.test_y = np.zeros(len(days), dtype=int)
        self.test_y[self.ix] = self.year[te]
        self.seasons = [self.test_y == y for y in (2022, 2024)]
        self.support = True
        for y in YEARS:
            idx = self.year == y
            self.support &= len(set(self.day[idx]//7)) >= 10
            for h in (0, 1):
                group = idx & (self.hit == h)
                self.support &= group.sum() >= 30 and len(set(self.day[group])) >= 10
        assert not set(self.day[te]//7) & set(self.day[~te]//7)
        assert all(x.any() for x in self.seasons) and self.train.any()

    def fit(self, X, y, check=False):
        tr, w = self.train, self.weight
        xt, yt = X[tr], y[tr]
        center = w @ xt / w.sum()
        sd = np.sqrt(w @ ((xt-center)**2) / w.sum())
        sd[sd < 1e-10] = 1.
        z = (xt-center)/sd
        slopes = np.linalg.solve((z.T*w) @ z + np.eye(z.shape[1]), (z.T*w) @ yt)/sd
        intercept = w @ yt/w.sum()-center @ slopes
        prediction = np.clip(X[~tr] @ slopes+intercept, 0, 20)
        err = (prediction-y[~tr])**2
        daily = np.bincount(self.ix, weights=self.w*err)
        if check:
            beta, pred, loss = tat_fit_check.check_fit(
                xt, yt, self.day[tr], X[~tr], y[~tr], self.day[~tr])
            np.testing.assert_allclose(beta, np.r_[intercept, slopes], atol=1e-8, rtol=0)
            np.testing.assert_allclose(pred, prediction, atol=1e-8, rtol=0)
            assert abs(loss-daily.mean()) < 1e-8
        return daily, slopes[-1], prediction

    def compare(self, y, hit, check=False):
        out = []
        for x in (self.X, np.column_stack((self.X, self.any))):
            ref, _, base = self.fit(x, y, check)
            full, beta, pred = self.fit(np.column_stack((x, hit)), y, check)
            out.append((np.column_stack((ref, full)), beta, base, pred))
        return out


def gain(loss):
    assert np.all(loss[..., 0] > 0)
    return 100*(1-loss[..., 1]/loss[..., 0])


def forecast(cache, file):
    model = Forecast(file)
    pairs = model.compare(model.y, model.hit, True)
    print("Support", bool(model.support), "test days", len(model.test_y), "weeks", len(model.weeks))
    for yr in YEARS:
        sel = model.year == yr
        print(yr, "no mark / other mark / hit", int(sum(sel & (model.any == 0))),
              int(sum(sel & (model.any == 1) & (model.hit == 0))), int(sum(sel & (model.hit == 1))))
    for label, (loss, beta, base, pred) in zip(("main", "any mark adjusted"), pairs):
        print(label, "hit slope %+.6f s" % beta)
        for season, mask in zip(("2022", "2024", "pooled"), [*model.seasons, np.ones(len(loss), bool)]):
            means = loss[mask].mean(axis=0)
            print(" ", season, "days", int(mask.sum()), "MSE %.6f %.6f gain %+.6f%%" %
                  (means[0], means[1], gain(means)))
        y = model.y[~model.train]
        i = np.argmax((pred-y)**2-(base-y)**2)
        print("  largest added loss: year %d H=%d actual=%d base=%.4f full=%.4f" %
              (model.year[~model.train][i], model.hit[~model.train][i], y[i], base[i], pred[i]))
    print("All four fits, clipped predictions and daily MSE matched independent least squares.")


def draws(m):
    rng = np.random.default_rng(39462874)
    # Number of copies of each week in each bootstrap replicate.
    counts = np.zeros((4999, len(m.weeks)), dtype=float)
    for days in m.seasons:
        cols = np.unique(m.wix[days])
        sample = rng.choice(cols, size=(4999, len(cols)))
        np.add.at(counts, (np.arange(4999)[:, None], sample), 1)
        assert np.all(counts[:, cols].sum(axis=1) == len(cols))
    return counts


def decide(m, pairs, boot, show=False):
    candidate = bool(m.support)
    for j, (loss, beta, _, _) in enumerate(pairs):
        pooled = gain(loss.sum(axis=0))
        if j == 0:
            season = [gain(loss[mask].sum(axis=0)) for mask in m.seasons]
            candidate &= bool(beta <= -1 and pooled >= 1 and min(season) > 0)
        else:
            candidate &= bool(beta < 0 and pooled > 0)
        if j == 0 or show:
            weekly = np.column_stack([np.bincount(m.wix, weights=x) for x in loss.T])
            deleted = gain(weekly.sum(axis=0)-weekly)
            lower, upper = np.percentile(gain(boot @ weekly), [2.5, 97.5])
            if j == 0:
                candidate &= bool(lower > 0 and deleted.min() > 0)
            if show:
                print("any-adjusted" if j else "main", "gain %+.6f%%" % pooled,
                      "week interval [%+.6f,%+.6f]" % (lower, upper),
                      "deletions [%+.6f,%+.6f]" % (deleted.min(), deleted.max()))
    return candidate


def challenge(cache, file):
    model = Forecast(file)
    boot = draws(model)
    real = model.compare(model.y, model.hit)
    print("Full candidate rule", decide(model, real, boot, True), "support", bool(model.support))
    rng = np.random.default_rng(39462875)
    groups = [np.flatnonzero((model.year == y) & (model.any == flag))
              for y in YEARS for flag in (0, 1)]
    passed = Counter()
    for r in range(200):
        h = model.hit.copy()
        for idx in groups:
            h[idx] = rng.permutation(model.hit[idx])
        for strength in (0, 2, 5):
            planted = np.maximum(0, model.y-strength*h)
            trials = model.compare(planted, h)
            passed[strength] += int(decide(model, trials, boot))
    for strength in (0, 2, 5):
        print("conditional shuffled-label plant", strength, "seconds passed", passed[strength], "/ 200")
    print("Conditional score sensitivity only. No biological power or causal estimate.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("panel", "forecast", "challenge"))
    p.add_argument("--cache", type=Path, default=Path("clicks"))
    p.add_argument("--rows", type=Path, default=Path("local-rows.npy"))
    opts = p.parse_args()
    globals()[opts.mode](opts.cache, opts.rows)
