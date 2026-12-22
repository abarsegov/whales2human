"""Phase and common-support diagnostics. See return-phase-plan.md."""
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from math import fsum
from pathlib import Path
from statistics import fmean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regular_return as base

S = base.S


def future(decision, times):
    # -120 s reproduces using a call from (issue+90, issue+120].
    t = decision.issue
    lo, hi = t+90*S, t+120*S
    if decision.tag in base.CUTS:
        cut, _ = base.CUTS[decision.tag]
        if t < cut:
            hi = min(hi, cut-1)
    return bisect_right(times, hi) > bisect_right(times, lo)


def separate(rows, flags):
    later = [replace(r, exposed=v) for r, v in zip(rows, flags, strict=True)]
    with redirect_stdout(StringIO()):
        a = base.compare("now", rows)
        b = base.compare("future", later)
    assert a and b
    return a[0], b[0], a[1] and b[1]


def shared(rows, collapse):
    # Code 0 neither, 1 recent only, 2 later only, 3 both.
    groups = defaultdict(lambda: defaultdict(list))
    cells = Counter()
    for r, later in rows:
        code = int(r.exposed) + 2*int(later)
        cells[code] += 1
        if code != 3:
            key = r.tag, r.band, r.active, r.own
            groups[key][code].append(r)
    dates = defaultdict(list)
    seen = [set() for _ in range(3)]
    counts = Counter()
    for key, groups_by_arm in groups.items():
        if len(groups_by_arm) != 3:
            continue
        rates, sizes = [], []
        for arm in range(3):
            values = groups_by_arm[arm]
            counts[arm] += len(values)
            by_pause = defaultdict(list)
            for r in values:
                prev = r.tag, r.previous
                by_pause[prev].append(r.hit)
                seen[arm].add(prev)
            if collapse:
                rates.append(fmean(map(fmean, by_pause.values())))
                sizes.append(len(by_pause))
            else:
                rates.append(fmean(r.hit for r in values))
                sizes.append(len(values))
        dates[key[0][:-1]].append((min(sizes[1:]), *rates))
    if not dates:
        return None
    day_rates, contrasts = [], []
    for day, items in sorted(dates.items()):
        total = sum(row[0] for row in items)
        means = tuple(fsum(row[0]*row[j] for row in items)/total for j in (1, 2, 3))
        day_rates.append(means)
        contrasts.append(fsum(n*(now-later) for n, _, now, later in items)/total)
        if collapse:
            print("pool-day", day, total, *means)
    blank, recent, later = map(fmean, zip(*day_rates))
    a, b = blank-recent, blank-later
    assert abs((b-a)-fmean(contrasts)) < 1e-12
    return (a, b, len(dates), sum(map(len, dates.values())),
            *(counts[k] for k in range(3)), *(len(u) for u in seen),
            len(seen[1] & seen[2]), cells[3], blank, recent, later)


def summary(label, pairs):
    print("direction", label, len(pairs), sum(a > 1e-12 for a, b in pairs),
          sum(b > 1e-12 for a, b in pairs), sum(b-a > 1e-12 for a, b in pairs))
    if pairs:
        for key, nums in (("recent", [a for a, b in pairs]),
                          ("later", [b for a, b in pairs]),
                          ("advantage", [b-a for a, b in pairs])):
            print("range", label, key, min(nums), median(nums), max(nums))


def main(path, click_path):
    by_tag = base.cues(path)
    calls, own = base.pulses(path), base.wearer(path)
    marks = base.trains(click_path, by_tag)
    ends = {t: sorted(b for _, b in rows) for t, rows in by_tag.items()}
    all_rows, original, common = [], [], []
    windows = set()
    for phase in range(60):
        rows = base.sample(marks, calls, own, phase=phase)
        flags = [future(r, ends[r.tag]) for r in rows]
        if phase in (0, 30):
            check = base.sample(marks, calls, own, phase=phase, shift=-120)
            assert [(r.tag, r.issue, v, r.hit) for r, v in zip(rows, flags, strict=True)] == [
                (r.tag, r.issue, r.exposed, r.hit) for r in check]
        now, later, supported = separate(rows, flags)
        if phase == 0:
            assert abs(now-.016481217250772506) < 1e-12
            assert abs(later-.09194958610677752) < 1e-12
        if phase == 30:
            assert abs(now+.15139928976307238) < 1e-12
        print("separate", phase, now, later, supported)
        if supported:
            original.append((now, later))
        paired = list(zip(rows, flags, strict=True))
        stats = shared(paired, False)
        if stats is not None:
            print("common", phase, *stats)
            common.append(stats[:2])
        all_rows.extend(paired)
        windows.update((r.tag, r.issue) for r in rows)
    assert len(all_rows) == len(windows)
    summary("separate", original)
    summary("common", common)
    print("pooled windows", len(all_rows))
    print("pooled raw", *shared(all_rows, False))
    print("pooled collapse", *shared(all_rows, True))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
