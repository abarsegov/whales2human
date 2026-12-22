"""Reproduce 6bce94ad and decompose the late gain, plan 602dec64."""
from collections import Counter, defaultdict
from decimal import Decimal
import csv
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pitch_forecast as pf


def parse(r):
    role, focal = int(r["Whale"]), float(r["Focal"])
    assert (role == 1 and focal == 1) or (role > 1 and focal == 0)
    return Decimal(r["TsTo"]), role == 1, r["REC"]


def triggers(history, tick, rec=None):
    u = Decimal(tick)/10
    intervals = [(u-s, own) for s, own, key in history
                 if u-12 <= s < u and (rec is None or rec == key)]
    return (any(own for lag, own in intervals),
            any(not own for lag, own in intervals),
            any(own and lag <= 4 for lag, own in intervals),
            any(not own and lag <= 4 for lag, own in intervals))


def group(rows, key):
    mapping = defaultdict(list)
    for r in rows:
        mapping[r[key]].append(r)
    return mapping


def by_date(rows, func):
    return {day: mean(mean(func(r) for r in tag)
                      for tag in group(part, "tag").values())
            for day, part in sorted(group(rows, "day").items())}


def average(rows, func):
    return mean(by_date(rows, func).values())


def rows_from(source, folders):
    pf.verify(source, pf.S19A)
    with source.open(encoding="utf-8-sig", newline="") as f:
        data = {i: row for i, row in enumerate(csv.DictReader(f), 2)}
    output, wear = [], []
    for filename, digest in sorted(pf.S06.items()):
        tag, day = filename[5:9], filename[2:4]+filename[5:8]
        path = next(d/filename for d in folders if (d/filename).exists())
        pf.verify(path, digest)
        mat = pf.loadmat(path, variable_names=["pitch", "fs"], squeeze_me=True)
        assert mat["fs"] == 10
        pitch = mat["pitch"]
        x = pitch[:min(len(pitch), 10*pf.RELEASE.get(tag, 10**8))-300]
        lines = [(i, r) for i, r in data.items() if r["Tag"][2:] == tag]
        history = sorted(parse(r) for _, r in lines)
        for focal in (False, True):
            for t, i in pf.select(lines, focal)[0]:
                v, _ = pf.score(x, t)
                if v is None:
                    continue
                if focal:
                    wear.append(dict(tag=tag, day=day, gain=v[-1]))
                    continue
                u = t+120
                ref = Decimal(u)/10
                prefix = [item for item in history if item[0] < ref]
                own, other, recent, companion = triggers(prefix, u)
                assert (own, other, recent, companion) == triggers(history, u)
                key = data[i]["REC"]
                same = triggers(prefix, u, key)
                last = max(s for s, _, k in history if k == key)
                early = pf.score(x, t-120)[0]
                late = pf.score(x, u)[0]
                assert early and late
                output.append(dict(tag=tag, day=day, original=v[-1], early=early[-1],
                                   late=late[-1], delta=late[-1]-v[-1], covered=ref <= last,
                                   own=own, other=other, recent=recent, companion=companion,
                                   sameOwn=same[0], sameOther=same[1],
                                   sameRecent=same[2], sameCompanion=same[3]))
    assert len(output) == 487 and len(wear) == 399
    for key, wanted in zip(("early", "original", "late"), (-.0120503, .0013529, .0058364)):
        assert round(average(output, lambda r: r[key]), 7) == wanted
    assert round(average(wear, lambda r: r["gain"]), 7) == .0141150
    return output


def subset(name, cases):
    if not cases:
        print(name, "empty")
        return
    print(name, len(cases), len(group(cases, "tag")), len(group(cases, "day")),
          *(f"{average(cases,lambda r:r[k]):+.8f}" for k in ("original", "late", "delta")))


def analyze(rows):
    print("check 487, 399 and four contrasts verified")
    print("partition n dates contribution(late,delta) date counts")
    sums = Counter()
    for label, flags in (("wearer", (1, 0)), ("companion", (0, 1)), ("both", (1, 1)), ("neither", (0, 0))):
        def in_group(r):
            return (r["own"], r["other"]) == flags
        cases = [r for r in rows if in_group(r)]
        parts = []
        for k in ("late", "delta"):
            term = average(rows, lambda r: r[k]*in_group(r))
            sums[k] += term
            parts.append(f"{term:+.8f}")
        print(label, len(cases), len(group(cases, "day")), *parts,
              *(sum(map(in_group, part)) for day, part in sorted(group(rows, "day").items())))
    for k, v in sums.items():
        assert abs(v-average(rows, lambda r: r[k])) < 1e-12

    print("tag-wide vs same recording counts",
          *((k, sum(r[k] for r in rows), sum(r["same"+k.capitalize()] for r in rows))
            for k in ("own", "other", "recent", "companion")))
    gains = {}
    for name in ("all", "own", "recent", "companion"):
        def on(r):
            return name == "all" or r[name]
        cases = [r for r in rows if on(r)]
        gains[name] = by_date(rows, lambda r: r["late"]*on(r))
        vals = list(gains[name].values())
        print(name, "N dates gain positive date-out min", len(cases), len(group(cases, "day")),
              f"{mean(vals):+.8f}", sum(v > 0 for v in vals), f"{(sum(vals)-max(vals))/(len(vals)-1):+.8f}")
    for day in gains["all"]:
        print("date", day, *(f"{v[day]:+.8f}" for v in gains.values()))
    for name in ("all", "companion"):
        diff = [v-gains[name][day] for day, v in gains["recent"].items()]
        print("recent minus", name, f"{mean(diff):+.8f}", "positive", sum(v > 0 for v in diff))

    print("subset n tags dates original late difference")
    for title, sub in (("all", rows), ("covered", [r for r in rows if r["covered"]])):
        subset(title, sub)
        subset(title+"-noWearer", [r for r in sub if not r["own"]])
        subset(title+"-neither", [r for r in sub if not (r["own"] or r["other"])])


if __name__ == "__main__":
    analyze(rows_from(Path(sys.argv[1]), list(map(Path, sys.argv[2:]))))
