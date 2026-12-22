"""Frozen count substitutions for #1092. Same inputs as restart_cutoff.py."""
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restart_history as older
import restart_cutoff as cut


def past(a, j):
    assert j >= 5 and a.base[j-5:j+1].all()
    k = int(a.mark[j-5:j-1].sum())
    if j < 35 or not a.base[j-35:j+1].all() or not np.isfinite(a.mark[j-35:j-1]).all():
        return k, None, None
    return k, 4*a.mark[j-35:j-5].mean(), a.mark[j-10:j-6].sum()


def readings(df, tags):
    for r in df.itertuples():
        a, b = tags[r.a], tags[r.b]
        j = int(np.flatnonzero(a.row == r.ar)[0])+1
        i = int(np.flatnonzero(b.row == r.br)[0])
        assert 900 <= b.t[i]-a.t[j] < 1500
        assert a.t[j]-a.t[j-5] == 3000
        changed = a.mark.copy()
        changed[j-1:] = np.nan
        values = past(a, j)
        assert values == past(replace(a, mark=changed), j)
        assert values[0] == sum(r.both[19:23])
        yield (*values, b.z[i]-b.z[i-1], b.z[i-4]-b.z[i-5], b.t[i])


def score(source, train, df):
    n = len(df)
    zeros = [older.changed(v, [0]*4) for v in df.both]
    ones = [older.changed(v, [1, 0, 0, 0]) for v in df.both]
    fit = older.forecast(source, train, list(df.both)+zeros+ones, "count")
    df["intercept"] = fit[n:2*n]
    w = fit[2*n:]-df.intercept
    beta = w.mean()
    assert np.max(np.abs(w-beta)) < 1e-10
    assert np.max(np.abs(df.intercept+beta*df.k4-fit[:n])) < 1e-10
    trainmean = np.mean([sum(v[19:23]) for v in train.both])
    print("count coefficient and training mean", cut.fmt([beta, trainmean]))
    print("count rows repeats mean B depth changes last, first")
    for k, sub in df.groupby("k4"):
        print(k, len(sub), int(sub.y.sum()), cut.fmt([sub.dz_last.mean(), sub.dz_first.mean()]))
    df["none"] = source.loss(df.y, older.forecast(source, train, df.both, "LP"))
    by_direction = df.groupby(["a", "b"]).k4.transform("mean")
    for label, value in [("observed", df.k4), ("trainmean", trainmean), ("direction", by_direction),
                         ("rate", df.rate30), ("shift", df.shift5)]:
        logit = df.intercept+beta*value
        keep = np.isfinite(logit)
        if label in ("rate", "shift"):
            assert np.array_equal(keep, df.rate30.notna()) and keep.sum() == 155
        else:
            assert keep.all()
        df.loc[keep, label] = source.loss(df.y[keep], logit[keep])
        assert np.isfinite(df[label][keep]).all()
    # Test-score controls. Preserve B outcome, every other covariate and coefficients.
    rng = np.random.default_rng(72266)
    null = np.zeros(1999)
    df["mixture"] = np.nan
    df["avg_loss"] = np.nan
    sizes = df.group.value_counts()
    mixed = movable = 0
    for _, block in df.groupby(["a", "b", "hour"]):
        z = block.sort_values("utc")
        count = z.k4.to_numpy()
        m = len(z)
        mixed += m * (len(set(count)) > 1)
        movable += m * (m > 1)
        # Each row sees each count once across all shifts, including zero.
        logit = z.intercept.to_numpy()[:, None]+beta*count[None, :]
        losses = source.loss(z.y.to_numpy()[:, None], logit)
        assert np.allclose(losses.diagonal(), z.observed)
        probs = source.logistic(logit).mean(axis=1)
        df.loc[z.index, "mixture"] = -np.log(np.where(z.y == 1, probs, 1-probs))
        df.loc[z.index, "avg_loss"] = losses.mean(axis=1)
        idx = (np.arange(m)-rng.integers(m, size=(1999, 1))) % m
        null += (z.none.to_numpy()-losses[np.arange(m), idx]).sum(axis=1)/(4*sizes[z.group.iloc[0]])
    cols = ["none", "observed", "trainmean", "direction", "mixture", "avg_loss"]
    losses = df.groupby("group")[cols].mean()
    print("model order", *cols)
    for key, row in losses.iterrows():
        print(key, cut.fmt(row))
    mean = losses.mean()
    assert abs(mean.observed-.664711558) < 1e-7 and abs(mean.none-.681634938) < 1e-7
    print("mean", cut.fmt(mean))
    gain = losses.none - losses.observed
    print("omit gains", cut.fmt((gain.sum()-gain)/3))
    print("rotations movable mixed mean gain q95 upper", movable, mixed,
          cut.fmt([null.mean(), np.quantile(null, .95), (1+sum(null >= gain.mean()-1e-12))/2000]))
    print("exact mean gain", cut.fmt([mean.none-mean.avg_loss]))

    eligible = df.rate30.notna()
    print("group X n retained")
    for (key, x), sub in df.groupby(["group", "x"]):
        print(key, x, len(sub), int(eligible[sub.index].sum()))
    print("common n none observed rate shift")
    cols = ["none", "observed", "rate", "shift"]
    common = df[eligible].groupby("group")[cols].mean()
    for key, row in common.iterrows():
        print(key, sum(eligible & (df.group == key)), cut.fmt(row))
    print("mean", int(eligible.sum()), cut.fmt(common.mean()))
    enough = len(common) == 4 and df[eligible].group.value_counts().min() >= 15 and mixed > n/2
    primary = (gain > 0).sum() >= 3 and gain.sum() > gain.max()
    exact = mean.observed < min(mean.trainmean, mean.direction, mean.mixture)
    temporal = gain.mean() > np.quantile(null, .95)
    old = common.mean().observed < min(common.mean()[["none", "rate", "shift"]])
    print("support group constant/mixture rotation earlier", *(bool(v) for v in (enough, primary, exact, temporal, old)))


def main(folder, early, late):
    parent, train, grid = cut.load(folder, early, late)
    tags = parent.source.read(cut.Files(early, late), False)
    nom = cut.panel(grid, 300)
    cols = ["k4", "rate30", "shift5", "dz_last", "dz_first", "utc"]
    for name, values in zip(cols, zip(*readings(nom, tags))):
        nom[name] = list(values)
    nom["hour"] = nom.utc//36000
    score(parent.source, train, nom)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
