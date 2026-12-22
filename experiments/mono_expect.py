"""MF-02. Same arguments as mono_follow.py, which stays unchanged."""
from collections import defaultdict
import contextlib
import io
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mono_follow as src

U = src.MS


def first_gap(sections):
    # The reference bank in MF-01 starts with two observed intervals.
    rows = sorted((line, name[:5], t[2]-t[1], t[1]-t[0])
                  for name, runs in sections.items() if name[:5] in src.EARLY
                  for t, _, line, valid in runs if valid and len(t) >= 3)
    _, dates, answers, single = zip(*rows)
    return np.array(dates), np.array(answers), np.log(np.asarray(single)[:, None])


def estimate(bank, date, history):
    diffs = np.diff(history)
    if len(diffs) not in bank:
        return int(diffs[-1])
    dates, answers, features = bank[len(diffs)]
    # Secondary ordering by source line (array position).
    keep = np.flatnonzero(dates != date)
    if not len(keep):
        return int(diffs[-1])
    d = ((np.log(diffs)-features[keep])**2).sum(axis=1)
    order = np.lexsort((keep, d))[:21]
    return int(np.median(answers[keep[order]]))


def compare(e, a, b, bank):
    j, k = e["j"], e["k"]
    cue, previous = a[k-1]-a[k-2], a[k-2]-a[k-3]
    prior = a[:k-1]
    assert len(prior) >= 2 and a[k-1] <= b[j]-50*U and a[k-1] > b[0]
    expected = estimate(bank, e["day"], prior)
    # Use only clicks up to the *start* of the cue interval.
    mask = [x for x in a if x <= a[k-2]]
    assert mask == prior
    assert expected == src.predict(bank, e["day"], [0, U, 2*U], mask)[0]//5
    base = estimate(bank, e["day"], b[:j+1])
    truth = b[j+1]-b[j]

    def shift(delta):
        return 5*base+min(50*U, max(-50*U, delta))

    values = [5*base, shift(previous-base), shift(cue-base), shift(expected-base),
              shift(cue-expected), shift(expected-cue)]
    loss = np.abs(np.array(values)-5*truth)/(5*U)
    assert np.array_equal(loss[:3], e["error"][:3])
    clean = min(abs(x-y) for x, y in product(a, b)) > 2*U
    return {**e, "error": np.r_[loss, abs(previous-cue)/U, abs(expected-cue)/U],
            "equal": values[2] == values[3], "clean": clean, "large": abs(cue-expected) >= 20*U,
            "long": len(prior) >= 3}


def gather(data, book, retag, overlap, mo_dir):
    sections, bank = src.setup(data, retag)
    extended = {**bank, 1: first_gap(sections)}
    samples = defaultdict(list)
    original = src.issue

    def observe(bank0, day, label, a, b, third, count, verify=False):
        # Ignore both artificial shifts in the mono replay. Only unshifted
        # mono issues pass verify=True. S19A uses sw-prefixed day labels.
        for e in original(bank0, day, label, a, b, third, count, verify):
            if e["active"] and (verify or day.startswith("sw")):
                group = "mono" if verify else "early" if day in src.EARLY else "later"
                samples[group].append(compare(e, a, b, extended))
            yield e

    # Observe the original generator without changing any return value.
    src.issue = observe
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            src.benchmark(sections, bank)
            src.transfer(data, book, overlap, mo_dir, bank)
    finally:
        src.issue = original
    for key, n, target in [("early", 595, "27.273 29.876 27.552"),
                           ("later", 189, "27.614 28.307 27.517"),
                           ("mono", 43, "13.153 16.839 13.937")]:
        assert len(samples[key]) == n
        _, vals = src.aggregate(samples[key])
        assert src.fmt(np.mean(list(vals.values()), axis=0)[:3]) == target
    return samples

def show(key, rows, detail=False):
    n, vals = src.aggregate(rows)
    if not n:
        print(key, "empty")
        return
    table = np.stack(list(vals.values()))
    mean = table.mean(axis=0)
    print(key, len(rows), n, len(vals), src.fmt(mean),
          "actual gain vs predicted/B", src.fmt([mean[3]-mean[2], mean[0]-mean[2]]))
    if not detail:
        return
    print("  same update", sum(x["equal"] for x in rows), "of", len(rows),
          "older minus predicted loss %.4f" % (mean[1]-mean[3]))
    delta = table[:, 3]-table[:, 2]
    gains = table[:, 0]-table[:, 2]
    print("  date gains over predicted/B",
          " ".join(f"{day}={q:+.4f}/{w:+.4f}" for day, q, w in zip(vals, delta, gains)))
    for name, arr in [("predicted", delta), ("B", gains)]:
        omit = (arr.sum()-arr)/(len(arr)-1)
        ge = sum(np.dot(arr, signs) >= arr.sum()-1e-10 for signs in product((-1, 1), repeat=len(arr)))
        print(" ", name, "omit %.5f..%.5f signs %d/%d" % (omit.min(), omit.max(), ge, 2**len(arr)))


def main(*paths):
    samples = gather(*paths)
    print("sample gaps pairs dates | ms B/older/actual/predicted/residual/opposite | A repeat/predicted")
    for name in ("later", "early", "mono"):
        rows = samples[name]
        show(name, rows, True)
        first = {}
        for r in rows:
            first.setdefault((r["day"], r["pair"]), r)
        show("  first", list(first.values()))
        for f in ("long", "large", "clean"):
            show("  "+f, [r for r in rows if r[f]])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
