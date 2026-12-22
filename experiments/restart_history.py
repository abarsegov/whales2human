"""Earlier feeding history in #1092. Same arguments as restart_cutoff.py."""
from collections import namedtuple
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restart_cutoff as cut


Key = namedtuple("Key", "features y")
BLOCKS = {"L": [24], "P": [12, 13, 14, 15, 16, 17, 18, 23], "V": [19, 20, 21, 22]}
MODELS = ("", "L", "P", "V", "LP", "LV", "PV", "LPV", "count")


def features(vector, key):
    assert len(vector) == 25
    if key == "count":
        return tuple(vector[:19]) + (sum(vector[19:23]),) + tuple(vector[23:])
    idx = sorted(i for letter in key for i in BLOCKS[letter])
    return tuple(vector[:12])+tuple(vector[i] for i in idx)


def forecast(source, train, test, k):
    fit = [Key(features(t.both, k), t.y) for t in train.itertuples()]
    cases = [Key(features(v, k), None) for v in test]
    return source.forecast(fit, cases, "features", "y")


def changed(v, values):
    return v[:19]+tuple(values)+v[23:]


def validate(df, tags, parent):
    shifts, hours, u = [], [], []
    for row in df.itertuples():
        a, b = tags[row.a], tags[row.b]
        j = int(np.flatnonzero(a.row == row.ar)[0])+1
        i = int(np.flatnonzero(b.row == row.br)[0])
        assert a.t[j]+row.lag == b.t[i] and a.mark[j-1] == row.x
        assert tuple(a.mark[j-5:j-1]) == row.both[19:23]
        assert row.both[23] == abs(a.z[j]-b.z[i]) and row.both[24] == row.lag/10
        assert tuple(row.both[12:19]) == parent.history(a, j)[:7]
        assert row.both[:12] == parent.history(b, i)+(1,)
        eligible = j >= 10 and a.base[j-10:j+1].all() and np.isfinite(a.mark[j-10:j]).all()
        shifts.append(tuple(a.mark[j-10:j-6]) if eligible else None)
        hours.append(int(b.t[i]//36000))
        u.append(int(b.t[i]))
    df["old"], df["hour"], df["utc"] = shifts, hours, u


def decomposition(avg):
    print("losses H HL HP HV HLP HLV HPV C count")
    for lead in (300, 241, 240):
        row = avg.loc[lead-300]
        effects = dict.fromkeys(BLOCKS, 0.)
        for order in permutations(BLOCKS):
            key = ""
            for letter in order:
                other = "".join(sorted(key+letter))
                effects[letter] += (row[key]-row[other])/6
                key = other
        assert abs(sum(effects.values()) - (row[""]-row.LPV)) < 1e-11
        print(lead/10, cut.fmt(row[list(MODELS)]))
        print("L P V sum", cut.fmt([*effects.values(), sum(effects.values())]))
    margin = avg.LP-avg.LPV
    print("guard range", cut.fmt([margin.min(), margin.max()]), "positive", int(sum(margin > 0)))


def nominal(source, train, nom):
    reverse = [changed(v, v[19:23][::-1]) for v in nom.both]
    shifted = [changed(row.both, row.old) if row.old is not None else row.both for row in nom.itertuples()]
    zeros = [changed(v, (0,)*4) for v in nom.both]
    n = len(nom)
    scores = forecast(source, train, reverse+shifted+zeros, "LPV")
    nom["rev"] = source.loss(nom.y, scores[:n])
    nom["oldloss"] = source.loss(nom.y, scores[n:2*n])
    nom["base"] = scores[2*n:]
    nom["mark_effect"] = nom.full_logit - nom.base
    nom["gain"] = nom.LP - nom.LPV
    nom["keep"] = [v is not None for v in nom.old]
    print("group n repeats older-gain count-minus-C reverse-minus-C shifted coverage by latest X")
    for key, z in nom.groupby("group"):
        margin = [z.gain.mean(), (z["count"]-z.LPV).mean(), (z.rev-z.LPV).mean()]
        support = [(int(k), len(a), int(a.keep.sum())) for k, a in z.groupby("x")]
        print(key, len(z), int(z.y.sum()), cut.fmt(margin), support)
    by_group = nom.groupby("group").gain.mean()
    print("omit group", cut.fmt((by_group.sum()-by_group)/3))
    print("count reverse over C", cut.fmt(nom.groupby("group")[["count", "rev"]].mean().mean()
                                          - nom.groupby("group").LPV.mean().mean()))
    common = nom[nom.keep]
    avg = common.groupby("group")[["LP", "LPV", "oldloss"]].mean()
    print("shifted common rows groups", len(common), len(avg),
          "noV C shifted", cut.fmt(avg.mean()))

    rng = np.random.default_rng(741)
    null = np.zeros(1999)
    movable, mixed = 0, 0
    sizes = nom.group.value_counts()
    for _, chunk in nom.groupby(["a", "b", "hour"]):
        z = chunk.sort_values("utc")
        k = len(z)
        movable += k * (k > 1)
        mixed += k * (len(set(v[19:23] for v in z.both)) > 1)
        idx = (np.arange(k)-rng.integers(k, size=(1999, 1))) % k
        score = z.base.to_numpy()+z.mark_effect.to_numpy()[idx]
        loss = source.loss(z.y.to_numpy(), score)
        null += (z.LP.to_numpy()-loss).sum(axis=1)/(4*sizes[z.group.iloc[0]])
    print("rotations movable mixed", movable, mixed, "mean q95 tail",
          cut.fmt([null.mean(), np.quantile(null, .95), (1+sum(null >= by_group.mean()-1e-12))/2000]))


def main(folder, early, late):
    parent, train, grid = cut.load(folder, early, late)
    tags = parent.source.read(cut.Files(early, late), False)
    # Same options are repeated across neighboring leads. Fit and score each once.
    keys = cut.KEY+["ar"]
    unique = grid.drop_duplicates(keys).copy()
    validate(unique, tags, parent)
    for k in MODELS:
        logits = forecast(parent.source, train, unique.both, k)
        unique[k] = parent.source.loss(unique.y, logits)
        if k == "LPV":
            unique["full_logit"] = logits
    assert max(abs(unique[""]-unique.loss_H)) < 1e-10
    assert max(abs(unique.LPV-unique.loss_C)) < 1e-10
    all_rows = grid[keys+["k"]].merge(unique.drop(columns="k"), on=keys, validate="many_to_one")
    assert len(all_rows) == 69373
    avg = all_rows.groupby(["k", "group"])[list(MODELS)].mean().groupby(level=0).mean()
    decomposition(avg)
    nominal(parent.source, train, cut.panel(all_rows, 300))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
