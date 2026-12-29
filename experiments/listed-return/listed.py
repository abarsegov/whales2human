"""FL69. A documented return requires both continuation and next-role credit."""
import sys

import numpy as np

from conditional import mean_by_date, predict, sample


def heldout(x, c, z, day, fold, verify=True, direct=False):
    preds = np.empty((len(z), 2, 2), float)
    one = np.empty((len(z), 2), float)
    for group in sorted(set(fold)):
        test = fold == group
        tr = ~test
        for k, design in enumerate((x[:, :22], x)):
            preds[test,k,0] = predict(design, c.astype(int), day, tr, test, verify)
            preds[test,k,1] = predict(design, z, day, tr & c, test, verify)
            if direct:
                one[test,k] = predict(design, z, day, tr, test, verify)
    return preds, one if direct else None


def parts(preds, z):
    # Columns HH RH HR RR. First letter selects the continuation fit.
    q, p = preds[:, :, 0], preds[:, :, 1]
    probs = np.column_stack((q[:,0]*p[:,0], q[:,1]*p[:,0], q[:,0]*p[:,1], q[:,1]*p[:,1]))
    losses = (probs - z[:, None])**2
    hh, rh, hr, rr = losses.T
    through_q = (hh-rh + hr-rr) / 2
    through_p = (hh-hr + rh-rr) / 2
    assert np.max(np.abs(through_q+through_p-(hh-rr))) < 1e-12
    return np.column_stack((losses, hh-rr, through_q, through_p))


def fmt(values):
    return " ".join(f"{v:+.8f}" for v in values)


def mixed(day, v):
    return sum(len(set(v[day == a])) == 2 for a in set(day))


def decision(day, group, x, c, z, show=False):
    if mixed(day, c) < 4 or mixed(day[c], z[c]) < 4:
        return "inconclusive"
    try:
        preds, direct = heldout(x, c, z, day, day, show, show)
        blocked, _ = heldout(x, c, z, day, group, show)
    except ValueError as exc:
        if show or str(exc) != "one class in training":
            raise
        return "inconclusive"
    rows = parts(preds, z)
    total = mean_by_date(day, rows)
    blocks = mean_by_date(day, parts(blocked, z))
    daily = np.stack([rows[day == d].mean(axis=0) for d in sorted(set(day))])
    omissions = (daily[:,4].sum() - daily[:,4]) / (len(daily) - 1)
    if show:
        print("n", len(x), "dates", len(daily), "blocks", len(set(group)), "mixed C, I",
              mixed(day, c), mixed(day[c], z[c]))
        print("product HH RH HR RR | G continuation role")
        print("date-held", fmt(total))
        print("block-held", fmt(blocks))
        print("test-date omission range", fmt([min(omissions), max(omissions)]))
        print("date n C Z gain via-C via-I omission")
        for d, v, omit in zip(sorted(set(day)), daily, omissions):
            m = day == d
            print(d, sum(m), sum(c[m]), sum(z[m]), fmt([*v[4:], omit]))
        for name, keep, values in [
            ("continuation", np.ones(len(x), bool), (preds[:,:,0] - c[:,None])**2),
            ("conditional", c, (preds[:,:,1] - z[:,None])**2),
            ("direct", np.ones(len(x), bool), (direct - z[:,None])**2)]:
            h, r = mean_by_date(day[keep], values[keep])
            print(name, "H R gain", fmt([h, r, h-r]))
        contrib = np.array([mean_by_date(day, rows[:,4:] * (c == k)[:,None])
                            for k in (True, False)])
        assert np.allclose(contrib.sum(0), total[4:], rtol=0, atol=1e-12)
        print("known contribution", fmt(contrib[0]))
        print("unresolved contribution", fmt(contrib[1]))
    if total[4] <= 0:
        return "fail"
    if total[4] >= .005 and min(omissions) > 0 and total[6] > 0 and blocks[4] > 0:
        return "pass"
    return "inconclusive"


def main(paths):
    records, day, x, c, z = sample(paths)
    group = np.array([v["group"] for v in records])
    verdict = decision(day, group, x, c, z, True)
    print("primary", verdict)
    print("checks n dates C Z | HH RH HR RR G continuation role")
    for name in ("pre", "coverage"):
        m = np.array([r[name] for r in records])
        if m.all():
            print(name, "nothing removed")
            continue
        if name == "pre":
            pred = heldout(x[m], c[m], z[m], day[m], day[m])[0]
        else:
            pred = heldout(x, c, z, day, day)[0][m]
        v = mean_by_date(day[m], parts(pred, z[m]))
        print(name, sum(m), len(set(day[m])), sum(c[m]), sum(z[m]), fmt(v))


if __name__ == "__main__":
    main(sys.argv[1:])
