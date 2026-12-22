"""d87b029a. python -I restart_cutoff.py PR1092_EXPERIMENTS S148M S160W"""
from pathlib import Path
from hashlib import sha256
import sys

import numpy as np
import pandas as pd


PIN = {
    "reciprocal_clocks.py": "8dad51c32f72b7382e31f2af48e366bf5a26f47837e0ddbf7c573585ba38c7e3",
    "restart_repeat.py": "1310565e448744ebe3038ea2670832794ae1b8e7c7a97394d0b0a05f9313f4aa",
    "buzz-direction/score.py": "94be97fc5e54218378c7e66dc8e76514d505f4cfdeccd59acbb6ecde3c70d831",
}
KEY = ["group", "b", "br"]
SCORES = ["loss_H", "loss_C", "loss_M", "loss_updated", "M_F", "C_F", "H_F"]


class Files:
    def __init__(self, early, late):
        self.files = {"Manuscript_mtab_etab.Rd": early, "Supplementary_data.Rdata": late}

    def __truediv__(self, name):
        return self.files[name]


def fmt(values):
    return " ".join("%+.9f" % v for v in values)


def forecast(parent, train, inputs, x):
    probe = inputs.copy()
    probe["x"] = x
    probe["own"] = [v[:12] for v in probe.context]
    probe["both"] = [v+(lag/10,) for v, lag in zip(probe.context, probe.lag)]
    probe["common"] = [v+(flag,) for v, flag in zip(probe.both, probe.x)]
    z = parent.predict(train, probe)
    for key in "MCH":
        z[key+"_F"] = z["loss_"+key]-z.loss_updated
    return z


def load(folder, early, late):
    for fname, digest in PIN.items():
        if sha256((folder/fname).read_bytes()).hexdigest() != digest:
            raise ValueError(fname)
    sys.path.insert(0, str(folder.resolve()))
    import reciprocal_clocks as rc
    tags = rc.source.read(Files(early, late), False)
    train = rc.parent.trials(tags, rc.source.EARLY)
    assert len(train) == 531 and train.own.map(len).eq(12).all()
    # Calls rc.prior on each available edge, perturbing all later flags.
    opts = rc.design(tags)
    reference = rc.score(train, opts)
    scores = forecast(rc.parent, train, opts, opts.x)
    grid = scores.explode("k", ignore_index=True)
    grid["k"] = grid.k.astype(int)
    idx = KEY+["k"]
    assert not grid.duplicated(idx).any() and len(grid) == 173*401
    a = grid.sort_values(idx).reset_index(drop=True)
    b = reference.sort_values(idx).reset_index(drop=True)
    assert np.array_equal(a[idx+["ar", "x", "y"]].values, b[idx+["ar", "x", "y"]].values)
    error = max(abs(a.M_F-b.guard))
    assert error < 1e-10
    assert np.max(grid.groupby(KEY).loss_H.std()) < 1e-8
    print("grid", len(grid), "max parent error", error)
    return rc.parent, train, grid


def panel(grid, lead10):
    return grid.loc[grid.k == lead10-300].sort_values(KEY).reset_index(drop=True)


def group_mean(data):
    return data.groupby("group")[SCORES].mean().mean()


def leave_one(df, key):
    # Deleting a target changes the size of its group, never the weight of the group.
    group = df.groupby("group")[key]
    value = group.mean().mean()
    n = group.transform("size")
    return value+(group.transform("mean")-df[key])/(4*(n-1))


def transition(parent, train, old, new, label):
    assert old[KEY+["y"]].equals(new[KEY+["y"]])
    assert np.allclose(old.loss_H, new.loss_H)
    assert old.own.equals(new.own)
    old_new = forecast(parent, train, old, new.x)
    new_old = forecast(parent, train, new, old.x)
    assert np.allclose(old_new.q, old.q) and np.allclose(new_old.q, new.q)
    changed = old.ar != new.ar
    flip = old.x != new.x
    assert not (flip & ~changed).any()
    print(label, "changed rows/flags", int(changed.sum()), int(flip.sum()))
    print("context then flag combinations: old-old old-new new-old new-new")
    results = []
    for key in ("M_F", "C_F", "H_F"):
        combo = pd.DataFrame(dict(group=old.group, b=old.b, old=old[key],
                                  flag=old_new[key], context=new_old[key], new=new[key]))
        combo["delta"] = combo.new-combo.old
        combo["flag_part"] = ((combo.flag-combo.old)+(combo.new-combo.context))/2
        combo["ctx_part"] = ((combo.context-combo.old)+(combo.new-combo.flag))/2
        assert abs(combo.delta-combo.flag_part-combo.ctx_part).max() < 1e-12
        assert abs(combo.flag_part[~flip]).max() < 1e-12
        assert abs(combo.delta[~changed]).max() < 1e-12
        columns = ["old", "flag", "context", "new", "delta", "flag_part", "ctx_part"]
        means = combo.groupby("group")[columns].mean().mean()
        print(key, "old-old old-new new-old new-new delta flag context", fmt(means))
        w = 1/(4*combo.groupby("group").b.transform("size"))
        print("change from unchanged X", fmt([sum((w*combo.delta)[~flip])]))
        left, right = [leave_one(combo, k) for k in ("old", "new")]
        print("omit one range old/new", fmt([left.min(), left.max(), right.min(), right.max()]),
              "reversals", int(((left > 0) & (right < 0)).sum()))
        if key == "M_F":
            print("flag-driven", bool(means.flag < 0 < means.context and
                                      abs(means.flag_part) > abs(means.ctx_part)))
        results.append(combo)
    print("group n changed flipped delta M_F / C_F / H_F")
    for group, sub in old.groupby("group"):
        i = sub.index
        print(group, len(i), changed[i].sum(), flip[i].sum(), fmt([v.delta[i].mean() for v in results]))
        for name, block in sub.groupby("b"):
            j = block.index
            if changed[j].any():
                print("recipient", name, len(j), changed[j].sum(), flip[j].sum(),
                      fmt([v.delta[j].mean() for v in results]))
    for key in ("loss_C", "loss_M", "loss_updated"):
        gap = new[key]-old[key]
        print("loss movement", key, fmt([sum(w*gap), sum((w*gap)[flip]), sum((w*gap)[~flip])]))


def main(folder, early, late):
    print("versions", sys.version.split()[0], np.__version__, pd.__version__)
    parent, train, grid = load(folder, early, late)
    avg = grid.groupby(["k", "group"])[SCORES].mean().groupby(level=0).mean()
    assert len(avg) == 401 and avg.loss_H.max()-avg.loss_H.min() < 1e-10
    print("lead H C M F M-F C-F H-F")
    for lead in [100, 239, 240, 241, 300, 500]:
        print(lead/10, fmt(avg.loc[lead-300]))
    assert np.allclose(avg.loc[[-60, -59, 0], "M_F"], [-.001460, .006268, .006183],
                       rtol=0, atol=6e-7)
    for key in ["M_F", "C_F", "H_F"]:
        print(key, "range", fmt([avg[key].min(), avg[key].max()]), "positive", int((avg[key]>0).sum()))
    print("opposite M-F vs C-F", int((avg.M_F*avg.C_F < 0).sum()))
    print("opposite M-F vs H-F", int((avg.M_F*avg.H_F < 0).sum()))
    for lead in [241, 300]:
        old, new = panel(grid, lead), panel(grid, 240)
        assert np.max(abs(group_mean(old)-avg.loc[lead-300])) < 1e-10
        transition(parent, train, old, new, "%.1f to 24.0" % (lead/10))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
