"""Filter sensitivity for T-3506. Standard library, Python 3.10+.

See shifted-marks-plan.md. Supply the original entry.py and two checked
data files. The parent source is verified before any code is loaded.
"""
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from math import exp, isclose, log
from pathlib import Path
from statistics import median
import runpy
import sys

PARENT = "de63a915ffe15740d9e1ecbe9674d7e526c581ece05f6490a360eb11e25f5a7a"


def read_parent(filename):
    src = Path(filename).read_text(encoding="utf-8").strip().encode()
    if sha256(src).hexdigest() != PARENT:
        raise ValueError("expected the T-3506 revision named in shifted-marks-plan.md")
    return runpy.run_path(filename)


def key(b, k, a):
    return b.row, a.row, k


def signature(keys):
    return sha256("".join(f"{b},{a},{k}\n" for b, a, k in sorted(keys)).encode()).hexdigest()


def select(api, panel):
    cases, quiet, _ = api["split"](panel)
    eligible = {}
    values = {}
    for b, k, a in cases:
        ix = key(b, k, a)
        eligible[ix] = b
        diff = api["change"](b, k, quiet)
        if diff is not None:
            values[ix] = (b.day, diff[0]-diff[1])
    assert len(cases) == len(eligible)
    return values, eligible, quiet


def summary(api, values, subset=None):
    rows = [val for ix, val in values.items() if subset is None or ix in subset]
    return 100*api["total"](rows)


def start(api, name, calls):
    assert len({c.row for c in calls}) == len(calls)
    base = select(api, calls)
    kept = base[0]
    n = len(kept)
    days = len({day for day, z in kept.values()})
    score = summary(api, kept)
    expected = (78, 11, .71) if name == "tags" else (291, 17, 1.23)
    assert (n, days, round(score, 2)) == expected
    print(name, n, days, f"{score:+.6f}", signature(kept))
    return base


def neighbors(b, group):
    return [c for c in group if c.row != b.row
            and c.marks[-1] >= b.marks[0]-.25 and c.marks[0] <= b.marks[-1]+.25]


def groups(calls):
    by = defaultdict(list)
    for c in calls:
        by[c.group].append(c)
    return by


def edit_sites(calls):
    # The parent selector without its shared-mark test. Never look at
    # quiet calls, gap residuals or which cases passed the actual score.
    by = groups(calls)
    sites = {}
    for b in calls:
        if not b.focal or len(b.marks) < 5:
            continue
        near = neighbors(b, by[b.group])
        if not near or any(c.who == b.who for c in near):
            continue
        t = min(c.marks[0] for c in near)
        k = sum(x < t for x in b.marks)-1
        if 1 <= k <= len(b.gaps)-2 and min(t-b.marks[k], b.marks[k+1]-t) >= .020:
            sites[b.row] = k
    return sites


def move(b, k, delta, sustained):
    old = b.marks
    p = k+1
    ratio = exp(delta)
    if sustained:
        suffix = tuple(t + (t-old[p])*(ratio-1) for t in old[p+1:])
    else:
        offset = b.gaps[p]*(ratio-1)
        suffix = tuple(t+offset for t in old[p+1:])
    new = replace(b, marks=old[:p+1]+suffix)
    assert new.marks[:p+1] == old[:p+1]
    for j, (x, y) in enumerate(zip(b.gaps, new.gaps, strict=True)):
        factor = ratio if j == p or (sustained and j > p) else 1.
        assert y > 0 and isclose(x*factor, y, rel_tol=0, abs_tol=1e-9)
    return new


def why_missing(api, source, selected, keys):
    # Attribute to the first blocking rule on the side missing the key.
    kept, eligible, quiet = selected
    by = groups(source)
    lookup = {b.row: b for b in source}
    why = Counter()
    for ix in keys:
        assert ix not in kept
        row, other, k = ix
        b = lookup[row]
        if ix in eligible:
            reason = "match" if len(api["matched"](b, k, quiet)) < 3 else "trim"
        else:
            near = neighbors(b, by[b.group])
            if any(c.who == b.who for c in near):
                reason = "label"
            elif not near or min(near, key=lambda a: (a.marks[0], a.row)).row != other:
                reason = "onset"
            elif any(abs(x-y) < .003 for a in near for x in a.marks for y in b.marks):
                reason = "shared"
            else:
                raise AssertionError("unexplained case change")
        why[reason] += 1
    return ",".join(f"{n}-{k}" for k, n in sorted(why.items())) or "0"


def run(api, name, calls, base, sites, delta, sustained):
    old = base[0]
    changed = [move(c, sites[c.row], delta, sustained) if c.row in sites else c for c in calls]
    if delta == 0:
        assert changed == calls
        assert select(api, changed) == base
        return
    result = select(api, changed)
    new = result[0]
    common = old.keys() & new.keys()
    lost = why_missing(api, changed, result, old.keys()-new.keys())
    gained = why_missing(api, calls, base, new.keys()-old.keys())
    shift = summary(api, new)-summary(api, old)
    within = summary(api, new, common)-summary(api, old, common)
    target = 100*delta
    if not sustained:
        assert abs(within-target) < 1e-6
    print(name, f"{target:+.0f}", len(new), len(common), lost, gained,
          f"{shift:+.6f}", f"{within:+.6f}", f"{shift-target:+.6f}",
          "yes" if abs(shift-target) >= 1 else "no", signature(new), flush=True)


if __name__ == "__main__":
    parent, tags, birth = sys.argv[1:4]
    api = read_parent(parent)
    panels = {"tags": api["tags"](tags), "birth": api["birth"](birth)}
    print("SM-01 name n groups score membership-SHA-256")
    original = {name: start(api, name, panel) for name, panel in panels.items()}
    stage = int(sys.argv[4]) if len(sys.argv) == 5 else 3
    assert stage in (1, 2, 3)
    if stage >= 2:
        sites = {name: edit_sites(panel) for name, panel in panels.items()}
        for name, panel in panels.items():
            assert all(sites[name][b] == k for b, a, k in original[name][1])
            run(api, name, panel, original[name], sites[name], 0., False)
            print("zero pass", name, "sites", len(sites[name]), flush=True)
        for sustained in range(stage-1):
            print("SM-03 sustained" if sustained else "SM-02 one gap")
            print("name plant n common lost gained shift within difference material membership-SHA-256")
            for name, panel in panels.items():
                for delta in (-.05, .05):
                    run(api, name, panel, original[name], sites[name], delta, sustained)
