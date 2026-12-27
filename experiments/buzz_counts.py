"""Conditional side-score decomposition, using frozen #4018 fits and marks."""
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
HERE = Path(__file__).resolve().parent
PARENT = HERE / "buzz-side/training.py"
assert sha256(PARENT.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "d19d1172f50e949fa5c785b11f32149607a53c5e1944587452db0243b9faf91a"
)
native = runpy.run_path(str(PARENT))
check = native["check"]
verify = runpy.run_path(str(HERE / "bc_verify.py"))
PAIRS = list(check["TEST"])


def panels(folder):
    tags = native["inputs"](folder, True)
    train = check["samples"](tags, check["TRAIN"])
    groups = np.array([k[0] for k in train[0]])
    rank = np.cumsum(groups == "199")
    with redirect_stdout(StringIO()):
        early = native["exclusions"](tags, train[0], None)
    assert len(groups) == 729 and int(early.sum()) == 132
    assert [int(sum(groups == k)) for k in check["TRAIN"]] == [419, 145, 165]
    assert np.array_equal(early, (groups == "199") & (rank <= 132))
    remove = {"all": np.zeros(len(groups), bool), "early": early, "199": groups == "199"}
    later = [(groups == "199") & (rank >= i) & (rank < i+132) for i in range(133, 289)]
    assert len(later) == 156 and all(int(z.sum()) == 132 for z in later)
    test_tags = native["inputs"](folder, False)
    tests = dict(native["readings"](test_tags))
    # Integer tenths of seconds on the left target tag, in UTC hours.
    hours = {}
    for pair, (tag, _) in check["TEST"].items():
        for row, t in zip(test_tags[tag].row, test_tags[tag].t):
            hours[pair, int(row)] = int(t) // 36000
    return train, tests, remove, later, hours


def forecasts(train, test, mask):
    keys, flags, labels, design = train
    keep = ~mask
    sub = ([k for k, ok in zip(keys, keep) if ok], flags[keep],
           labels[keep], design[keep.repeat(2)])
    p, innovation = check["forecast"](sub, test)
    ell = np.log(p[:, :3, :]) - np.log1p(-p[:, :3, :])
    odds = ell[:, :, 0] - ell[:, :, 1]
    assert np.isfinite(odds).all()
    return odds, innovation


def controls(train, tests, remove, later, hours):
    expected = {"original": (1121, 510, -.008582, .000631),
                "repaired": (1121, 556, .019961, .009463),
                "dives out": (948, 445, .022704, .010426)}
    print("Training 729, early removed 132. Pinned inputs and repair verified.")
    print("labels windows singles H-F C-F (native side scores, nats)")
    for label, test in tests.items():
        totals = native["score"](train, test, remove["all"])
        h, c, f = totals.mean(axis=0)
        n, singles = len(test[0]), int(sum(test[2].sum(axis=1) == 1))
        assert (n, singles, round(h-f, 6), round(c-f, 6)) == expected[label]
        print(label, n, singles, f"{h-f:.6f}", f"{c-f:.6f}")
    for rule, mask in remove.items():
        test = tests["repaired"]
        lev, _ = forecasts(train, test, mask)
        base = native["score"](train, test, mask)
        own = []
        for g in PAIRS:
            use = np.array([k[0] == g for k in test[0]]) & (test[2].sum(axis=1) == 1)
            val = (1 - 2*test[2][use, :1])*lev[use]
            own.append(np.logaddexp(0, val).mean(axis=0))
        np.testing.assert_allclose(own, base, atol=1e-10, rtol=0)
        if rule == "early":
            np.testing.assert_allclose(base.mean(0), [.430697, .434458, .423939],
                                       atol=5e-7, rtol=0)
        print(rule, "repaired H C F", *(f"{v:.9f}" for v in base.mean(0)))


def loss(logits, y, audit=False):
    """Totals, in nats. Coefficient of t**K in product(1+t*exp(logit))."""
    n, m = logits.shape
    k = int(y.sum())
    overall = np.logaddexp(0, (1-2*y[:, None])*logits).sum(axis=0)
    if k in (0, n):
        within = np.zeros(m)
    else:
        poly = np.full((k+1, m), -np.inf)
        poly[0] = 0.
        for i, v in enumerate(logits):
            r = min(i+1, k)
            poly[1:r+1] = np.logaddexp(poly[1:r+1], poly[:r]+v)
        within = poly[k] - y @ logits
    result = np.array([overall, overall-within, within])
    assert np.min(result) > -1e-8
    np.testing.assert_allclose(result, verify["losses"](logits, y), atol=1e-8, rtol=0)
    if audit:
        np.testing.assert_allclose(loss(-logits, 1-y), result, atol=1e-8, rtol=0)
        shifted = logits + np.linspace(-4, 3, m)
        np.testing.assert_allclose(loss(shifted, y)[2], within, atol=1e-8, rtol=0)
    return result


def fixtures():
    verify["_test"]()
    test = np.arange(18).reshape(6, 3)/5 - 1
    for k in range(7):
        subsets = list(combinations(range(6), k))
        z = np.logaddexp.reduce([test[list(s)].sum(axis=0) for s in subsets])
        for s in subsets:
            y = np.zeros(6)
            y[list(s)] = 1
            np.testing.assert_allclose(loss(test, y, True)[2], z - y@test, atol=1e-10, rtol=0)
    print("Enumeration, independent recursion, label exchange and offset checks passed.")


def decompose(train, test, mask, hours, kind="pair", audit=False):
    odds, innovation = forecasts(train, test, mask)
    keys, flags, target, _ = test
    q = flags[:, ::-1] - innovation
    # Direct flag component of F minus C is constant within each flag stratum.
    residual = odds[:, 1] + np.log(1.5)*(q[:, 1] - q[:, 0])
    np.testing.assert_allclose(odds[:, 2] - residual,
                               np.log(1.5)*(flags[:, 1] - flags[:, 0]),
                               rtol=0, atol=1e-10)
    totals, support = [], []
    for g in PAIRS:
        cells = defaultdict(list)
        for i, (pair, row, _) in enumerate(keys):
            if pair != g or target[i].sum() != 1:
                continue
            clock = hours[g, row] if kind in ("hour", "both") else None
            pattern = tuple(flags[i]) if kind in ("pattern", "both") else None
            cells[clock, pattern].append(i)
        total = np.zeros((3, 3))
        count = mixed = 0
        for ids in cells.values():
            y = target[ids, 0].astype(float)
            count += len(y)
            if 0 < sum(y) < len(y):
                mixed += len(y)
            values = loss(odds[ids], y, audit)
            if kind in ("pattern", "both"):
                alt = loss(residual[ids, None], y)
                assert abs(alt[2, 0] - values[2, 2]) < 1e-8
            total += values
        totals.append(total / count)
        support.append((count, mixed, len(cells)))
    return np.array(totals), np.array(support)


def stats(losses):
    gains = losses[:, :2] - losses[:, 2:]
    h, c = gains.mean(axis=0)
    wins = int(np.sum(gains[:, 1] > 0))
    return h, c, wins, bool(h >= .002 and c >= .002 and wins >= 3)


def numbers(seq):
    return " ".join(f"{v:+.9f}" for v in seq)


def report(terms, support, detail):
    print("singles mixed cells", *(int(n) for n in support.sum(axis=0)))
    if detail:
        print("pair term H C F H-F C-F (nats per single)")
        for label, rows in list(zip(PAIRS, terms)) + [("mean", terms.mean(0))]:
            for name, (h, c, f) in zip(("total", "count", "allocation"), rows):
                print(label, name, numbers([h, c, f, h-f, c-f]))
    print("pair singles mixed cells H-F C-F within")
    for label, (_, _, (h, c, f)), s in zip(PAIRS, terms, support):
        print(label, *s, numbers([h-f, c-f]))
    h, c, wins, screen = stats(terms[:, 2])
    print("mean H-F C-F wins screen", numbers([h, c]), wins, screen)
    if detail:
        for i, g in enumerate(PAIRS):
            sub = np.delete(terms[:, 2], i, axis=0)
            print("omit", g, "H-F C-F", numbers(stats(sub)[:2]))


def paired(train, tests, remove, later, hours):
    fixtures()
    terms, support = decompose(train, tests["repaired"], remove["all"], hours, audit=True)
    assert list(support[:, 0]) == [218, 102, 161, 75]
    np.testing.assert_allclose(terms[:, 0], native["score"](train, tests["repaired"],
                               remove["all"]), atol=1e-10, rtol=0)
    report(terms, support, True)



def slices(train, tests, remove, later, hours):
    for kind in ("hour", "pattern", "both"):
        print("Hold totals within pair plus", kind)
        terms, support = decompose(train, tests["repaired"], remove["all"],
                                   hours, kind, audit=True)
        report(terms, support, False)
    print("Within flag strata, expectation-only correction matches F within 1e-8 nats.")



def sensitivity(train, tests, remove, later, hours):
    print("labels fit singles H-F C-F wins screen 245_C-F (allocation)")
    for name, sample in tests.items():
        for label, mask in remove.items():
            terms, support = decompose(train, sample, mask, hours)
            h, c, wins, ok = stats(terms[:, 2])
            pair = terms[PAIRS.index("245"), 2]
            print(name, label, int(support[:, 0].sum()), numbers([h, c]), wins, ok,
                  numbers([pair[1]-pair[2]]))
    results = []
    for mask in later:
        terms, support = decompose(train, tests["repaired"], mask, hours)
        assert stats(terms[:, 0])[2] == 2
        idx = PAIRS.index("245")
        assert terms[idx, 0, 1] < terms[idx, 0, 2]
        assert support[:, 0].sum() == 556
        results.append(terms)
    totals = np.stack(results)
    print("All", len(results), "later deletions reproduce two ordinary C wins and 245 loss.")
    print("Allocation after later training deletions. Intervals are ranges, not confidence limits.")
    for k, name in enumerate(["H-F", "C-F"]):
        gain = totals[:, :, 2, k] - totals[:, :, 2, 2]
        print(name, "mean min max", numbers([gain.mean(1).min(), gain.mean(1).max()]))
        for j, tag in enumerate(PAIRS):
            print(tag, "min max positives", numbers([gain[:, j].min(), gain[:, j].max()]),
                  int((gain[:, j] > 0).sum()))
    flags = [stats(r[:, 2]) for r in results]
    print("Conditional C wins 0..4:", *(sum(f[2] == k for f in flags) for k in range(5)))
    print("Conditional size and breadth screen:", sum(f[3] for f in flags), "of", len(flags))



if __name__ == "__main__":
    _, directory, mode = sys.argv
    args = panels(Path(directory))
    if mode == "controls":
        controls(*args)
    elif mode == "pair":
        paired(*args)
    elif mode == "slices":
        slices(*args)
    elif mode == "sensitivity":
        sensitivity(*args)
    else:
        raise SystemExit("Choose controls, pair, slices or sensitivity")
