"""PHU. Reanalyse the reported bearing summaries, no acoustic or tracking inference."""
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha1
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phu_verify import estimate

BLOBS = {
    "minutes.csv": "dc33a818501abd1790928c2b0d6d663eaa01196b",
    "check.py": "9b9da9981395cc1456db6821438e10ac3582c4e5",
    "towards-cases.csv": "1bcd83b5df2adde718842bf871b753c5b74f9104",
    "towards-again.txt": "98e1692fad6e48a2031d2fc5bb163f3878e87a3d",
}
TENTH = Decimal("0.1")


def get_files(path):
    texts = {}
    for name, pin in BLOBS.items():
        data = (path / name).read_bytes()
        if sha1(b"blob %d\0" % len(data) + data).hexdigest() != pin:
            raise ValueError(f"Check immutable source or line endings for {name}")
        texts[name] = data.decode("utf-8")
    return texts


def rows(text):
    return list(csv.DictReader(text.splitlines()))


def day(r):
    return (r["recorder"], r["recording"][:8])


def key(r):
    return (r["recorder"], r["recording"],
            *(Decimal(r[x]).quantize(TENTH) for x in ("a", "b", "second")))


def audit(files, events):
    plan = Counter(map(key, rows(files["towards-cases.csv"])))
    real = Counter(map(key, events))
    print(f"locked {plan.total()} reported {real.total()} shared {(plan & real).total()} "
          f"missing {(plan-real).total()} extra {(real-plan).total()} distinct {len(real)}")
    lines = files["towards-again.txt"].split("Ten main cases")[-1].strip().splitlines()[4:]
    assert len(lines) == 10
    gaps, absent, ambiguous = [], 0, 0
    for line in lines:
        v = line.split()
        assert len(v) == 16
        candidates = [r for r in events if
                      (r["recorder"], r["recording"], Decimal(r["a"]), Decimal(r["b"]))
                      == (v[0], v[1], Decimal(v[3]), Decimal(v[4]))
                      and abs(Decimal(r["second"]) - Decimal(v[2])) <= Decimal(".051")]
        if len(candidates) != 1:
            absent += int(not candidates)
            ambiguous += int(len(candidates) > 1)
        else:
            gaps.append([abs(float(candidates[0][col]) - float(v[i]))
                         for i, col in [(8, "before"), (9, "after")]])
    print(f"independent examples unique {len(gaps)} absent {absent} ambiguous {ambiguous}")
    if gaps:
        print(f"both slopes within 0.00011 {sum(max(g) <= .00011 for g in gaps)}/{len(gaps)} "
              f"max absolute gaps (before,after) {np.max(gaps, axis=0)} deg/min")
    if plan != real:
        raise ValueError("Stop: event roster discordance")


def build(events, controls, equal):
    days = sorted(set(map(day, events + controls)))
    indices = {d: i for i, d in enumerate(days)}
    mult = Counter(r["buzz"] for r in events) if equal else {}
    # Days x arms x cells x (weight, prior, post, simulated gain, cross, square)
    out = np.zeros((len(days), 2, 4, 6))
    for arm, lines in enumerate((events, controls)):
        for r in lines:
            b, a = float(r["before"]), float(r["after"])
            w = 1 / mult[r["buzz"]] if equal and arm == 0 else 1.
            gain = float(r["had_it_turned"]) - a if arm == 1 else 0.
            cell = int(r["kind"])
            assert 0 <= cell <= 3
            out[indices[day(r)], arm, cell] += w * np.array([1., b, a, gain, b*a, b*b])
    return out


def fit(samples, matched=False, fixed=None):
    e, c = samples[:, 0], samples[:, 1]
    cc = c.sum(axis=1)
    ne = e[:, :, 0].sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        global_means = cc[:, None, 1:4] / cc[:, None, :1]
        by_cell = np.where(c[:, :, :1] > 0, c[:, :, 1:4] / c[:, :, :1], global_means)
        mix = (by_cell * e[:, :, :1]).sum(axis=1) / ne[:, None]
        pre, post = (e[:, :, 1:3].sum(axis=1) / ne[:, None] - mix[:, :2]).T
        k = cc[:, 4] / cc[:, 5]
        s = mix[:, 2] if matched else cc[:, 3] / cc[:, 0]
        if fixed is not None:
            k, s = (np.full(len(ne), x) for x in fixed)
        values = np.column_stack([k, s, (post-pre)/s, (post-k*pre)/s])
    ok = np.isfinite(values).all(axis=1) & (s > 0) & (ne > 0) & (cc[:, 0] > 0)
    return values, ok


def draws(n, times, rng):
    idx = rng.integers(n, size=(times, n))
    offsets = n * np.arange(times)[:, None]
    return np.bincount((idx + offsets).ravel(), minlength=n*times).reshape(times, n)


def resample(t, counts, matched=False, fixed=False):
    all_values, valid = fit(t.sum(axis=0, keepdims=True), matched)
    assert valid.all()
    point = all_values[0]
    samples = (counts @ t.reshape(len(t), -1)).reshape(-1, *t.shape[1:])
    boot, keep = fit(samples, matched, point[:2] if fixed else None)
    print(f"union days {len(t)} valid {keep.sum()}/{len(keep)} "
          f"k {point[0]:.7f} scale {point[1]:.7f} deg/min")
    if not keep.all():
        raise ValueError("Missing arm or invalid scale, withhold verdict")
    return point, boot[:, 2:]


def intervals(name, point, boot):
    limits = np.percentile(boot, [2.5, 97.5], axis=0)
    a = np.column_stack([point, (point + 1.28*(limits-point)).T])
    print(f"{name} " + " | ".join(f"{x:+.3%} [{l:+.3%}, {h:+.3%}]" for x, l, h in a))
    return a


def anchor(files, events, controls, silent):
    audit(files, events)
    rng = np.random.default_rng(1)
    for name, lines in (("silence", silent), ("rows", events)):
        t = build(lines, controls, False)
        point, boot = resample(t, draws(len(t), 4000, rng), fixed=True)
        v = intervals(name, point[2:], boot)
    if np.rint(v*100).tolist() != [[-4, -32, 13], [-14, -38, 3]]:
        raise ValueError("Published rounding failed")
    print("Primary rounding recovered")

def sensitivity(events, controls, matched):
    counts = None
    results = []
    for equal, label in ((False, "rows"), (True, "runs")):
        t = build(events, controls, equal)
        if counts is None:
            counts = draws(len(t), 10000, np.random.default_rng(4258))
        if matched:
            cell = t.sum(axis=0)
            print(f"{label} cell mix " + " ".join(f"{x:.3f}" for x in cell[0, :, 0]))
            if not equal:
                print("calm rows", cell[1, :, 0].astype(int), "control days",
                      (t[:, 1, :, 0] > 0).sum(axis=0))
                print("calm scales", np.round(cell[1, :, 3]/cell[1, :, 0], 5))
        point, boot = resample(t, counts, matched)
        direct = estimate(events, controls, equal, matched)
        np.testing.assert_allclose(direct, point, rtol=1e-11, atol=1e-12)
        v = intervals(label, point[2:], boot)
        print("independent points agree, both upper ends below 20%:", max(v[:, 2]) < .2)
        results.append((point[2:], boot))
        if matched:
            for scale in (False, True):
                omit, ok = fit(t.sum(axis=0, keepdims=True) - t, scale)
                assert ok.all()
                print("omit day", "matched" if scale else "global",
                      " | ".join(f"{min(q):+.3%} to {max(q):+.3%}" for q in omit[:, 2:].T))
    intervals("runs minus rows", *(x-y for x, y in zip(results[1], results[0])))


def main(mode, folder):
    files = get_files(folder)
    table = rows(files["minutes.csv"])
    events, controls, silent = ([r for r in table if r["what"] == w]
                                for w in ("buzz", "calm", "silent"))
    ids = Counter(r["buzz"] for r in events)
    print("Git pins OK. Estimates, bounds: after less before | beyond persistence.")
    print("rows (events,controls,silence)", len(events), len(controls), len(silent),
          "recorder-days", *(len(set(map(day, v))) for v in (events, controls, silent)))
    print("run count", len(ids), "neighbours:frequency", sorted(Counter(ids.values()).items()))
    assert (len(events), len(ids), len(controls)) == (808, 387, 4782)
    assert "" not in ids and len({(r["buzz"], day(r)) for r in events}) == len(ids)
    if mode == "anchor":
        anchor(files, events, controls, silent)
    elif mode in ("weights", "stress"):
        sensitivity(events, controls, matched=(mode == "stress"))
    else:
        raise ValueError("Expected anchor, weights or stress")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
