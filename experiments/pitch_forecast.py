"""Past-only forecast of settling. See 6bce94ad."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import file_digest
import math
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
RELEASE = {"061b": 26830, "085a": 34260}
S06 = {
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
}
TAGS = {k[5:9] for k in S06}


def verify(path, digest):
    with path.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == digest, path.name


def select(rows, focal, prefix=False):
    chosen = []
    count = Counter()
    fields = "Whale Focal TsTo ICI1 ICI2 ICI3 ICI4".split()
    seq = []
    for i, row in rows:
        if prefix:
            row = {k: row[k] for k in fields}
        role = int(row["Whale"])
        label = float(row["Focal"])
        if (role == 1 and label == 1 if focal else role > 1 and label == 0):
            count["role"] += 1
        else:
            continue
        gaps = [Decimal(row[f"ICI{k}"] or "0") for k in range(1, 5)]
        if not all(g.is_finite() and g > 0 for g in gaps):
            count["missing"] += 1
            continue
        if sum(gaps) > Decimal("1.98"):
            count["late"] += 1
            continue
        if not prefix:
            assert int(row["nClicks"]) >= 5
        t = math.ceil(10*Decimal(row["TsTo"])) + 20
        seq.append((t, i))
    for t, i in sorted(seq):
        if not chosen or t - chosen[-1][0] >= 80:
            chosen.append((t, i))
        else:
            count["space"] += 1
    assert count["role"] == sum(count[k] for k in ("missing", "late", "space")) + len(chosen)
    return chosen, count


def features(x, times):
    starts = times[:, None] + np.array([-80, -60, -40, -20])
    windows = x[starts[:, :, None]+np.arange(20)]
    return np.abs(np.diff(windows, axis=-1)).sum(axis=-1)


def target(x, times):
    windows = x[times[:, None]+np.arange(20)]
    return np.abs(np.diff(windows, axis=-1)).sum(axis=-1)


def predict(x, t):
    # Only inspect samples with index < t. No future eligible-onset list enters.
    if t > len(x) or t < 80:
        return None
    ticks = np.arange(t-100, max(t-18000, 80)-1, -60, dtype=int)
    if len(ticks) < 50:
        return None
    assert ticks.max()+19 < t and ticks.min() >= 80
    z = features(x, np.array([t]))[0]
    if not np.isfinite(z).all():
        return None
    h = features(x, ticks)
    future = target(x, ticks)
    use = np.isfinite(h).all(axis=1) & np.isfinite(future)
    if use.sum() < 50:
        return None
    d = (np.log(h[use]+.0001)-np.log(z+.0001))**2
    distance = (d*np.array([1, 1, 2, 2])).sum(axis=1)
    idx = np.argsort(distance, kind="stable")[:50]
    hits = int((future[use][idx] < .8*h[use][idx, 2]).sum())
    return hits, tuple(ticks[use][idx])


def score(x, t):
    if t < 80 or t+20 > len(x):
        return None, "edge"
    a = predict(x, t)
    assert a == predict(x[:t], t)
    if a is None:
        return None, "history"
    if not np.isfinite(x[t:t+20]).all():
        return None, "outcome"
    y = int(target(x, np.array([t]))[0] < .8*features(x, np.array([t]))[0, 2])
    p = (1+a[0])/52
    q = 3*p/(2+p)
    return (y, p, q, (p-y)**2, (q-y)**2, (p-y)**2-(q-y)**2), "scored"


def avg(data):
    return tuple(mean(v) for v in zip(*data))


def fmt(stats):
    return " ".join(f"{z:+.7f}" for z in stats)


def report(label, data, days):
    active = {k: avg(v) for k, v in data.items() if v}
    if not active:
        print(label, "no observations")
        return {}
    daily = {d: avg([v for k, v in active.items() if days[k] == d])
             for d in sorted({days[k] for k in active})}
    print(label, "n tags dates +tags +dates", sum(map(len, data.values())), len(active), len(daily),
          sum(v[-1] > 0 for v in active.values()), sum(v[-1] > 0 for v in daily.values()))
    print(label, "equal", fmt(avg(daily.values())))
    print(label, "pool", fmt(avg(row for series in data.values() for row in series)))
    if len(daily) > 1:
        loo = [mean(v[-1] for d, v in daily.items() if d != drop) for drop in daily]
        print(label, "date-out", f"{min(loo):+.7f}", f"{max(loo):+.7f}")
    if label == "companion":
        for d, v in daily.items():
            print("date", d, fmt(v))
        top = [min((k for k in active if days[k] == d), key=lambda k: (-len(data[k]), k))
               for d in daily]
        print("one tag", ",".join(top), fmt(avg(active[k] for k in top)))
    return daily


def run(args):
    verify(args.csv, S19A)
    by = defaultdict(list)
    with args.csv.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            by[row["Tag"][2:]].append((i, row))
    assert set(by) - TAGS == set("078a 078b 078c 090a 090b 091a 091b 119a 119b 133b 134a".split())
    days = {}
    actual, own = defaultdict(list), defaultdict(list)
    common = {d: defaultdict(list) for d in (-120, 0, 120)}
    print("role tag date input called incomplete late thinned edge history outcome scored common")
    for filename, digest in sorted(S06.items()):
        tag = filename[5:9]
        path = next(root/filename for root in args.sensors if (root/filename).exists())
        verify(path, digest)
        mat = loadmat(path, variable_names=["fs", "pitch"], squeeze_me=True)
        assert mat["fs"] == 10
        raw = np.asarray(mat["pitch"], dtype=float)
        end = min(len(raw), 10*RELEASE.get(tag, 10**8))-300
        x = raw[:end]
        rows = by[tag]
        # March appears as both a month number and Hebrew text on 061b.
        dates = {datetime.strptime(r["Date"].replace("מרץ", "03"), "%d-%m-%Y").date()
                 for i, r in rows}
        assert len(dates) == 1
        day = dates.pop()
        assert day.strftime("%j") == tag[:3] and day.strftime("%y") == filename[2:4]
        days[tag] = day.isoformat()
        for focal, dest in ((False, actual), (True, own)):
            choices, counts = select(rows, focal)
            assert (choices, counts) == select(rows, focal, True)
            for t, _ in choices:
                value, cause = score(x, t)
                counts[cause] += 1
                if value is None:
                    continue
                dest[tag].append(value)
                if not focal:
                    trio = {d: value if d == 0 else score(x, t+d)[0] for d in common}
                    if all(r is not None for r in trio.values()):
                        for d in common:
                            common[d][tag].append(trio[d])
            print("own" if focal else "other", tag, days[tag], len(rows),
                  *(counts[k] for k in "role missing late space edge history outcome scored".split()),
                  len(common[0][tag]) if not focal else "-")
            if dest[tag]:
                print("stats", tag, "own" if focal else "other", fmt(avg(dest[tag])))
    assert len(set(days.values())) == 9
    print("metrics observed p q Brier(p) Brier(q) gain")
    primary = report("companion", actual, days)
    tests = {d: report(f"shift{d//10}", data, days) for d, data in common.items()}
    report("wearer", own, days)
    if primary and tests[0]:
        gain = [v[-1] for v in primary.values()]
        timing = {d: mean(v[-1] for v in z.values()) for d, z in tests.items()}
        support = sum(map(len, actual.values())) >= 100 and len(primary) >= 6 and len(tests[0]) >= 5
        ok = (support and mean(gain) >= .002 and sum(x > 0 for x in gain)*3 >= 2*len(primary)
              and sum(gain)-max(gain) > 0 and timing[0] > max(timing[-120], timing[120]))
        print("support", support, "all gates", ok)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("sensors", nargs="+", type=Path)
    run(parser.parse_args())
