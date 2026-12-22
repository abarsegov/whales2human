"""Separate the cap penalty from loss on marked returns. See wearer-cap-plan.md."""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wearer_projection as p


def by_day(items):
    d = defaultdict(list)
    for day, gain, moved, flags in items:
        d[day].append(gain)
    return {k: mean(v) for k, v in d.items()}


def subset(items, *requires):
    return [r for r in items if set(requires) <= r[3]]


def show(label, items):
    days = by_day(items)
    changed = sum(r[2] for r in items)
    print(label, len(items), len(days), changed,
          round(mean(days.values()), 6) if days else None,
          "thin" if len(days) < 4 or changed < 10 else "")
    return days


def decompose(items, reference=None):
    groups = defaultdict(list)
    for day, gain, moved, flags in items:
        groups[day].append(gain if "B+" in flags else 0.)
    if not groups:
        print("empty")
        return
    overall = mean(by_day(items).values())
    marked = mean(mean(v) for v in groups.values())
    missing = mean(by_day([(d, 0. if "B+" in f else g, m, f)
                           for d, g, m, f in items]).values())
    assert abs(overall-marked-missing) < 1e-9
    if reference is not None:
        assert abs(overall-reference) <= 1e-6
    print("total, B marked, B missing", *(round(x, 6) for x in (overall, marked, missing)))
    for label in ["B+", "B-"]:
        show(label, subset(items, label))


def compute(data, dev, expected):
    seqs = data[1]
    out = []
    for case in p.build(data, dev):
        q, period, (g, u, rival), old, y = case
        flags = set(old)
        later = [z for z in seqs[q.key[:2]] if z.t > q.t]
        if any(z.t-q.t > 8000*p.MS for z in later):
            flags.add("inside")
        a = next((z for z in later if z.t-q.t <= 8000*p.MS and z.other and z.role == q.a.role), None)
        b = next((z for z in later if z.t-q.t <= 8000*p.MS and z.wearer), None)
        assert (a is None) == ("A-" in flags)
        assert (b is None) == ("B-" in flags)
        if b:
            if a and a.t == b.t:
                flags.add("tie")
            flags.add(("first" if a.t < b.t else "second") if a else "absent")
        else:
            assert abs(abs(y-g)-abs(y-u)-(u-g)) < 1e-9
        out.append((q.b.tag, abs(y-g)-abs(y-u), g != u, flags))

    for label, records in [("all", out), ("later mark", subset(out, "inside"))]:
        absent = subset(records, "A-")
        show(label+" A-", absent)
        decompose(absent, expected if label == "all" else None)
        x = show(label+" A+ B+", subset(records, "A+", "B+"))
        y = by_day(subset(absent, "B+"))
        keys = sorted(x.keys() & y.keys())
        diff = [x[k]-y[k] for k in keys]
        print("common dates, positive differences, average difference", len(keys),
              sum(v > 0 for v in diff), round(mean(diff), 6) if keys else None)
    for remove in [False, True]:
        print("remove disputed B", remove)
        kept = [r for r in out if not remove or "target_disputed" not in r[3]]
        for label in ("first", "second", "absent", "tie"):
            show(label, subset(kept, label))


def run(script, file):
    m = p.load(script)
    p.views.audit(file)
    d = p.panel(m, file, m.DEV, (431, 294))
    l = p.panel(m, file, m.LATE, (107, 77))
    print("DEV")
    compute(d, d[0], -52.174802)
    print("LATE")
    compute(l, d[0], -50.076389)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
