"""How much of the #1088 adjustment depends on the observed opening rate?"""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd

CODE = {
    "buzz_depth_pull.py": "e2407ddb43040c03c36e1efc20e7f4fe4411d2574fb51444da47c7d3791a723c",
    "buzz_opening.py": "c043cbc6bf01e2c7ee4473a71e09c5d694f086fd352223b1c814d07b8291e758",
}
EXPECTED = {
    "182a": (20, 840.07, 971.43, 956.75),
    "182b": (19, 504.39, 595.65, 589.91),
    "186a": (95, 522.62, 528.74, 532.42),
    "186b": (35, 1171.32, 1118.35, 1160.44),
}


def load(folder):
    for name, expected in CODE.items():
        assert sha256((folder/name).read_bytes()).hexdigest() == expected
    sys.path.insert(0, str(folder.resolve()))
    import buzz_depth_pull as p
    return p


def views(p, table, archive):
    assert sha256(table.read_bytes()).hexdigest() == p.MTAB
    with archive.open("rb") as f:
        from hashlib import file_digest
        check = file_digest(f, "sha256").hexdigest()
    assert check == "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
    days = list(p.CLOCKS)
    tags = p.minutes(table, days)
    marks, openings = p.inputs(archive, days)
    all_ids = [m.key for rows in marks.values() for m in rows]
    assert len(all_ids) == len(set(all_ids))
    with Path("sealed-views.private.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f)
        out.writerow("source sha release group tag start_us end_us stop_us rows use cuts".split())
        for d, (prefix, origin, _) in p.CLOCKS.items():
            for letter, t in zip("abc", origin):
                tag = prefix+letter
                b, m = tags[tag], marks[tag]
                role = "2005 fit" if d == "199" else "2017 evaluation, reused"
                assert b[0].us-round(b[0].sfromtot*p.SECOND) == p.clock(t)
                for src, h, version, start, stop, n in [
                    ("S148M", p.MTAB, "2020 mtab", b[0].us, b[-1].us+p.MIN, len(b)),
                    ("S101B", check, "2018 btab ltab", min(v.start for v in m), max(v.end for v in m), len(m))]:
                    out.writerow([src, h, version, d, tag, start, stop, p.CUT[d][1], n, role,
                                  "same device, 1088 history and rate screens"])
            group = [t for t in tags if t.startswith(prefix)]
            print("inventory group, minutes, marks and openings", d, sum(len(tags[t]) for t in group),
                  sum(len(marks[t]) for t in group), sum(m.key in openings for t in group for m in marks[t]))
    return tags, marks, openings


def check_fit(train):
    x = np.stack(train.x)
    center, scale = x.mean(0), x.std(0)
    scale[scale == 0] = 1.
    z = (x-center)/scale
    target = train[["y", "rate"]].to_numpy()
    ybar = target.mean(0)
    dims = x.shape[1]
    design = np.vstack([z, np.sqrt(30.)*np.eye(dims)])
    y = np.vstack([target-ybar, np.zeros((dims, 2))])
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    return lambda df: ybar+(np.stack(df.x)-center)/scale @ coef


def prior(p, current, group, tag, openings):
    # No observation from the other tag is used to choose a donor.
    choices = [m for m in group if tag[0].us <= m.start and m.end <= tag[-1].us+p.MIN
               and m.end < current.start and m.key in openings and p.history(m, openings[m.key]) is not None
               and openings[m.key].end < current.start and m.depth//250 == current.depth//250]
    return min(choices, key=lambda m: (-m.end, m.key)) if choices else None


def substitutions(p, data, g, expectations, train_mean, shift):
    tags, marks, openings = data
    lookup = {m.key: m for rows in marks.values() for m in rows}
    stale, age = [], []
    for row in g.itertuples():
        current = lookup[row.A]
        series = marks[current.tag]
        assert current.start+shift*p.SECOND == row.start and current.tag != row.B
        assert openings[row.A].row == row.bin
        assert current.end+shift*p.SECOND <= row.t-30*p.SECOND
        args = tags[current.tag], openings
        donor = prior(p, current, series, *args)
        before = [m for m in series if m.end < current.start]
        assert donor == prior(p, current, before, *args)
        stale.append(openings[donor.key].rate if donor is not None else np.nan)
        age.append((current.start-donor.end)/p.SECOND if donor is not None else np.nan)
    context, rate_hat = expectations(g).T
    assert np.max(abs(g.context-context)) < 1e-7
    scale = .5*g.sign.to_numpy()
    adjust = lambda hz: scale*np.clip(hz-rate_hat, -10., 10.)
    actual = adjust(g.rate.to_numpy())
    assert np.max(abs(g.step-actual)) < 1e-7
    error = g.y.to_numpy()-context
    loss = lambda delta: (error-delta)**2
    constant = adjust(train_mean)
    old = adjust(np.asarray(stale))
    out = g.assign(expected=rate_hat, base_loss=loss(0), now_loss=loss(actual),
                   old_loss=loss(old), mean_loss=loss(constant), old=old, age=age)
    assert np.max(abs(out.base_loss-out.now_loss-out.gain)) < 1e-5
    return out


def rotate(g):
    raw, clipped = 0., 0.
    for _, rows in g.groupby("band"):
        a = rows.sort_values("t")
        # Rows are slots and columns are donor slots in the same band.
        gap = a.rate.to_numpy()[None, :]-a.expected.to_numpy()[:, None]
        revised = np.clip(gap, -10, 10)
        errors = (a.y-a.context).to_numpy()[:, None]
        mse = lambda u: ((errors-.5*a.sign.to_numpy()[:, None]*u)**2).mean(axis=1).sum()
        raw += mse(revised)
        clipped += mse(a.u.to_numpy()[None, :])
    return raw/len(g), clipped/len(g)

def rnd(*values):
    return tuple(round(float(x), 5) for x in values)


def summary(g, shift):
    print("test offset", shift)
    for key, rows in g.groupby("B"):
        name = key[-4:]
        raw, residual = rotate(rows)
        base = rows.base_loss.mean()
        loss = rows.now_loss.mean()
        if not shift:
            n, want, wanted_loss, old = EXPECTED[name]
            assert n == len(rows) and max(abs(base-want), abs(loss-wanted_loss), abs(residual-old)) < .0051
        print(name, "all n, context actual mean raw-roll residual-roll",
              len(rows), rnd(base, loss, rows.mean_loss.mean(), raw, residual))
        part = rows.dropna(subset=["old_loss"])
        delta = part.old_loss-part.now_loss
        print(name, "matched n, context actual earlier, gain and median age", len(part),
              rnd(part.base_loss.mean(), part.now_loss.mean(), part.old_loss.mean(), delta.mean(),
                  part.age.median()), "win loss tie", dict(Counter(map(int, np.sign(delta)))),
              "sign changes", int((np.sign(part.old) != np.sign(part.step)).sum()))
        if len(part) < 2:
            continue
        omit = [delta[part.hour != h].mean() for h in part.hour.unique() if (part.hour != h).any()]
        best = delta.idxmax()
        print(name, "largest row and gain, omit row, min/max hour omission",
              part.loc[best, "row"], rnd(delta.loc[best], delta.drop(index=best).mean(),
                                        min(omit, default=np.nan), max(omit, default=np.nan)))
        quiet = part[(part.sign*part["pre"] <= 0) & (part.sign*part["repeat"] <= 0)]
        print(name, "no approach", len(quiet), "base actual earlier",
              rnd(quiet.base_loss.mean(), quiet.now_loss.mean(), quiet.old_loss.mean()),
              "toward pre, prior, next", *(int((part.sign*part[k] > 0).sum()) for k in ("pre", "repeat", "y")))
    for day, rows in g.groupby("day"):
        means = rows.groupby("B")[["base_loss", "now_loss", "mean_loss"]].mean().mean()
        print(day, "equal B all", len(rows), rnd(*means))
    print(flush=True)


if __name__ == "__main__":
    folder, table, archive = map(Path, sys.argv[1:])
    p = load(folder)
    data = views(p, table, archive)
    train = p.build("199", *data)
    assert len(train) == 117 and train.y.notna().all()
    predict = p.fit(train)
    expected = check_fit(train)
    print("training rate", train.rate.mean())
    for shift in (0, -15, 15):
        cases = pd.concat([p.build(d, *data, shift) for d in ("182", "186")], ignore_index=True)
        assert cases.y.notna().all() and cases.row.is_unique
        scored = predict(cases)
        # Changing the observed following displacement cannot alter the step.
        changed = predict(cases.assign(y=1e6-cases.y))
        assert np.array_equal(scored[["context", "step", "cue"]], changed[["context", "step", "cue"]])
        if not shift:
            assert scored.groupby("day").size().to_dict() == {"182": 39, "186": 130}
        summary(substitutions(p, data, scored, expected, train.rate.mean(), shift), shift)
