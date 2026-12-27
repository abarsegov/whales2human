"""RMX-03. Break timing alignment, check sparse inputs and attribute one date's leverage."""
from collections import Counter
import random
import sys
import numpy as np
from rmx_forecast import panel, compare, early, summary, weights, GROUPS, base


def result(d, label, **kwargs):
    stats = summary(d, compare(d, True, **kwargs))
    gains = [stats[k][3] for k in ["all", *GROUPS]]
    print(label, len(d.tag), *("%.8f" % x for x in gains))
    return gains[0]


def shift(d, rng):
    x = d.clicks.copy()
    for tag in base.TAGS:
        ix = np.flatnonzero(d.tag == tag)
        if len(ix) > 1:
            x[ix] = np.roll(x[ix], rng.randrange(1, len(ix)), axis=0)
    return x


def diagnostic(data):
    # Extra diagnosis after seeing RMX-02. No threshold changes or search.
    keep = data.tag != "114a"
    reduced = data.subset(keep)
    full_loss = compare(data, False)
    refit_loss = compare(reduced, False)
    original = summary(data, full_loss)
    reweighted = summary(reduced, full_loss[keep])
    refit = summary(reduced, refit_loss)
    group_j = reduced.unit == "J"
    assert np.allclose(full_loss[keep][group_j], refit_loss[group_j], atol=1e-12, rtol=0)
    print("post-score 114a decomposition")
    print("date_weight", "%.8f" % weights(data.tag)[~keep].sum())
    print("set primary reweight_only refit scoring_delta training_delta")
    for k in ["all", *GROUPS]:
        a, b, c = [x[k][3] for x in (original, reweighted, refit)]
        print(k, *("%.8f" % v for v in (a, b, c, b-a, c-b)))


def report(path):
    for first, second, expected in [
            (".1", ".4", (1, 1, .1, .5)), (".1", ".4001", (1, 0, .1, .5)),
            (".1", "5", (1, 0, .1, .5)), (".51", ".1", (0, 0, .5, .5)),
            ("0", ".1", (0, 0, .5, .5)), ("", "0", (0, 0, .5, .5))]:
        assert early(dict(ICI1=first, ICI2=second)) == expected
    data = panel(path)
    d = data.subset(data.credit == 0)
    print("scenario n gain", *GROUPS)
    obs = result(d, "observed")
    largest = Counter(d.tag).most_common(1)[0][0]
    g = result(d.subset(d.tag != largest), "omit_"+largest)
    c = result(d.subset(d.target != 2), "conditional")
    zero = result(d, "constant", add=np.ones_like(d.clicks))
    plant = result(d, "planted", planted=d.clicks[:, 1], verify=True)
    assert abs(zero) < 1e-10
    print("click2, click3 counts", *map(int, d.clicks[:, :2].sum(axis=0)))
    rng = random.Random(3803669)
    w = weights(d.tag)
    shifts = []
    for _ in range(199):
        losses = compare(d, True, add=shift(d, rng))
        shifts.append(float(w @ (losses[:, 1]-losses[:, 2])))
    nwin = sum(obs > x for x in shifts)
    print("displacements beaten, at_least_observed, min median max", nwin, len(shifts)-nwin,
          *("%.8f" % x for x in (min(shifts), np.median(shifts), max(shifts))))
    print("passes displacement omission conditional plant", nwin >= 195, g > 0, c > 0, plant >= .02)
    diagnostic(data)
    print("PASS censoring, constant features and held-group identity")


if __name__ == "__main__":
    report(sys.argv[1])
