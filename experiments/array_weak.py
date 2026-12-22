"""0d2c6e71. python -I array_weak.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_revision as rev

FS = 48000
REACH = 2976
WINDOW = 120


def prepare(raw):
    # Mirror the pinned detector, keeping its original power reference for the injection check.
    low = np.stack([resample_poly(raw[:, c].astype(np.float32), 1, 6) for c in (2, 0, 3, 4)])
    filters = butter(4, (2000, 20000), "bandpass", fs=FS, output="sos")
    y = sosfiltfilt(filters, low, axis=1).astype(np.float32)
    power = uniform_filter1d(y[0]**2, 14)
    block = FS//2
    n = len(power)//block
    medians = np.median(power[:n*block].reshape(n, block), axis=1)
    floor = np.interp(np.arange(len(power)), (np.arange(n)+.5)*block, medians)
    assert min(medians) > 0
    return y, floor, power/floor


def peaks(ratio, height):
    ix = find_peaks(ratio, height=height, distance=480)[0]
    return ix[(ix >= REACH+WINDOW//3) & (ix+WINDOW+REACH <= len(ratio))]


def measure(y, p, channels=(1, 2, 3)):
    a, b = p-WINDOW//3, p+WINDOW
    x = y[0, a:b]
    answer = {}
    for c in channels:
        other = y[c, a-REACH:b+REACH]
        denom = np.convolve(other**2, np.ones(len(x)), "valid")*(x**2).sum()
        r = np.correlate(other, x, "valid")/np.sqrt(denom+1e-9)
        i = int(np.argmax(abs(r)))
        answer[c] = (i-REACH, r[i])
    return answer


def accepted(m):
    return all(abs(m[c][1]) >= .70 and abs(m[c][0]) < 18*48 for c in (2, 3))


def near(m, base):
    return accepted(m) and all(10*abs(m[c][0]-base[c][0]) <= 288 for c in (2, 3))


def witness(m, base):
    if min(abs(m[1][1]), abs(base[1][1])) < .70:
        return "missing"
    return "agree" if abs(m[1][0]-base[1][0]) <= 48 else "disagree"


def inject(y, ratio, floor, origin, target, base):
    # Read every source snippet before any edit, and restore the edited region exactly.
    positions = [(0, 0), (2, base[2][0]), (3, base[3][0])]
    starts = [(c, origin+d-48, target+d-48) for c, d in positions]
    assert all(a >= 0 and a+192 < b and b+192 < y.shape[1] for _, a, b in starts)
    copy = [y[c, a:a+192].copy() for c, a, b in starts]
    original = [y[c, b:b+192].copy() for c, a, b in starts]
    amplitude = np.sqrt(10*floor[target]/uniform_filter1d(copy[0]**2, 14)[48])
    try:
        for (c, _, b), snippet in zip(starts, copy):
            y[c, b:b+192] += amplitude*snippet
        # Only update power points whose 14-sample window could intersect the edit.
        alt = ratio.copy()
        lo, hi = target-48-14, target+144+14
        power = uniform_filter1d(y[0, lo-32:hi+32]**2, 14)[32:-32]
        alt[lo:hi] = power/floor[lo:hi]
        pick = peaks(alt, 5)
        found = pick[abs(pick-target) <= 48]
        if not len(found):
            return "no peak"
        assert len(found) == 1
        p = found[0]
        m = measure(y, p, (2, 3))
        if alt[p] >= 20:
            return "strong match" if near(m, base) else "strong other"
        return "weak match" if near(m, base) else "weak other"
    finally:
        for (c, _, b), snippet in zip(starts, original):
            y[c, b:b+192] = snippet


def fingerprint(y):
    return sha256(memoryview(np.ascontiguousarray(y)).cast("B")).digest()


def process(v, wav, f, table, cases):
    y, floor, ratio = prepare(v.read(wav))
    before = fingerprint(y)
    p = peaks(ratio, 20)
    index = np.rint(table[:, v.T]*FS).astype(int)-(f-1)*60*FS
    assert np.array_equal(index, p)
    low = peaks(ratio, 5)
    assert np.array_equal(low[ratio[low] >= 20], p)
    low = low[ratio[low] < 20]
    assert not set(p).intersection(low)
    events, checked, tests = {}, set(), []
    for stamp, case in cases:
        anchor = int(stamp-(f-1)*60*FS)
        item = table[np.searchsorted(index, anchor)]
        base = measure(y, anchor)
        for c, d, r in ((1, v.D1, v.R1), (2, v.D4, v.R4), (3, v.D5, v.R5)):
            assert base[c][0] == round(item[d]*48) and abs(base[c][1]-item[r]) < 1e-10
        assert accepted(base)
        period = int(case["p"])
        dt = 10*(low-anchor)
        result = {"file": f, "anchor": anchor, "return": case["hit"]}
        for name, start in (("early", 3), ("expected", 8)):
            band = low[(start*period <= dt) & (dt <= (start+4)*period)]
            found = {}
            for q in band:
                if q not in events:
                    events[q] = measure(y, q)
                m = events[q]
                if near(m, base):
                    found[(f, int(q))] = witness(m, base)
            result[name] = found
            checked.update(band)
        target = anchor+round(period/2)
        result["pre"] = any(abs(q-target) <= 48 for _, q in result["early"])
        result["injection"] = inject(y, ratio, floor, anchor, target, base)
        tests.append(result)
    assert before == fingerprint(y) and checked == set(events)
    stats = Counter(strong=len(p), low=len(low), screened=len(checked),
                    quality=sum(accepted(m) for m in events.values()))
    return tests, stats

def contrast(rows):
    return sum(int(bool(r["expected"]))-int(bool(r["early"])) for r in rows)


def summary(rows):
    hits = {}
    unique = {}
    for band in ("early", "expected"):
        ids = Counter(k for r in rows for k in r[band])
        unique[band] = {k for r in rows for k, q in r[band].items() if q == "agree"}
        hits[band] = sum("agree" in r[band].values() for r in rows)
        level = Counter(q for r in rows for q in r[band].values())
        print(band, "histories unique repeated-uses histories-sharing", sum(bool(r[band]) for r in rows),
              len(ids), sum(ids.values())-len(ids), sum(any(ids[k] > 1 for k in r[band]) for r in rows))
        print("candidate uses on 1 agree disagree missing", *(level[n] for n in ("agree", "disagree", "missing")),
              "agreeing histories distinct arrivals", hits[band], len(unique[band]))
    pair = Counter((bool(r["expected"]), bool(r["early"])) for r in rows)
    print("expected only, early only, both, neither",
          *(pair[k] for k in [(True, False), (False, True), (True, True), (False, False)]))
    for label in (0, 1):
        subset = [r for r in rows if r["return"] == label]
        print("return label, n, expected, early", label, len(subset),
              *(sum(bool(r[q]) for r in subset) for q in ("expected", "early")))
    delta = contrast(rows)
    fx = [contrast([r for r in rows if r["file"] == f]) for f in range(5, 19)]
    assert sum(fx) == delta
    pos = sum(v > 0 for v in fx)
    print("paired excess, positive files, omission range", delta, pos, delta-max(fx), delta-min(fx))
    inj = Counter(r["injection"] for r in rows)
    print("injections", dict(inj), "prior weak matches within 1 ms", sum(r["pre"] for r in rows))
    support = [delta >= 10, pos >= 5, delta-max(fx) > 0,
               len(unique["expected"]) >= 5, hits["expected"] > hits["early"]]
    print("excess files omit distinct support vs earlier", *support, "pass", all(support))
    print("recovery >=20%", inj["weak match"], len(rows), 5*inj["weak match"] >= len(rows))


def main(orig, changed, fixed, data):
    old, x = rev.ar.inputs(orig, changed, data)
    v = rev.corrected(fixed, old)
    time = np.rint(x[:, v.T]*FS).astype(np.int64)
    paths = rev.latest(v, x)
    cases, scores, audit = rev.score(v, x, time, paths, False)
    assert len(cases) == 218 and sum(c["hit"] for c in cases.values()) == 131
    prior = Path(__file__).with_name("array-revision-output.txt").read_text()
    assert (scores+audit).strip() in prior
    wavs = [data/"S06V"/s.split()[1] for s in orig.with_name("vertical.sha256").read_text().splitlines() if s]
    rows = []
    total = Counter()
    print("file test strong weak weak-scanned quality expected early injections-recovered")
    for f in range(5, 19):
        selected = sorted((t, case) for (j, t), case in cases.items() if j == f)
        group, counts = process(v, wavs[f-1], f, x[x[:, v.FILE] == f], selected)
        print(f, len(group), *(counts[k] for k in ("strong", "low", "screened", "quality")),
              sum(bool(r["expected"]) for r in group), sum(bool(r["early"]) for r in group),
              sum(r["injection"] == "weak match" for r in group), flush=True)
        total.update(counts)
        rows.extend(group)
    assert len(rows) == len(cases)
    print("verified strong peak indices, anchor delays, correlations and audio restoration", dict(total))
    summary(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
