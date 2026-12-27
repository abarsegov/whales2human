"""PT-02. Distinguish shared predictor input from shared matching history."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, pairwise, product
from pathlib import Path
import sys

import posture_transfer as pt
from posture_transfer import F

DAY = "sw15_085a"


def interval(t, mode):
    pad = mode == "full" or (mode == "predict" and t.state[0])
    return (t.start - 300 * int(pad), t.stop)


def enumerate_sets(pairs, mode):
    def ok(rows):
        windows = sorted(interval(t, mode) for pair in rows for t in pair)
        return all(j <= k for (_, j), (k, _) in pairwise(windows))
    candidates = [pair for pair in pairs if ok([pair])]
    last = set()
    for n in range(1, len(candidates) + 1):
        now = {tuple(sorted(s)) for s in combinations(candidates, n) if ok(s)}
        if not now:
            break
        last = now
    return last


def choices(reader, days, mode):
    selected = {}
    for tag, pairs in days.items():
        best = enumerate_sets(pairs, mode)
        if mode != "predict":
            conventional = {tuple(sorted(s)) for s in reader["largest"](pairs, mode)}
            assert best == conventional
        if best:
            selected[tag] = best
    return selected


def configs(by_date):
    return [[(F(1, len(sets)*len(chosen)), *pt.pair_values(t, c)) for chosen in sets
             for t, c in chosen] for sets in product(*by_date.values())] if by_date else []


def overlap(x, y):
    n = max(0, min(x[1], y[1]) - max(x[0], y[0]))
    assert n == len(set(range(*x)) & set(range(*y)))
    return n


def windows(case):
    a, r = case.start, case.stop - 50
    b, rem = divmod(a + r, 2)
    assert rem == 0 and a + 50 <= b and b + 50 <= r
    return [(a-300, a), (a, a+50), (b, b+50), (r, r+50)]


def timing(rows):
    assert len(rows) == 1
    first, second = sorted(rows[0], key=lambda t: t.start)
    assert first.state[0] and second.state[0]
    print("March 26 samples at 10 Hz, measured gap", second.start-first.stop,
          "full overlap", overlap(interval(first, "full"), interval(second, "full")))
    u2 = windows(second)[0]
    counts = [overlap(reg, u2) for reg in windows(first)]
    print("earlier U E P C samples included in later U", *counts)
    assert sum(counts) <= 300


def main(ref, data, more):
    if not __debug__:
        raise ValueError("Enable assertions")
    reader = pt.source(ref)
    with redirect_stdout(StringIO()):
        panels = reader["reconstruct"](pt.Inputs(data, more))
    days = panels[0]
    assert sum(map(len, days.values())) == 31
    central = choices(reader, days, "measured")
    assert len(configs(central)) == 18
    timing(days[DAY])
    every = []
    for name in days:
        group = configs({k: v for k, v in central.items() if k != name})
        pt.assess("omit " + name, group)
        every.extend(group)
    pt.assess("all omissions together", every)
    together = []
    for shift in (-1, 0, 1):
        picked = choices(reader, panels[shift], "measured")
        picked.pop(DAY, None)
        subset = configs(picked)
        if shift:
            pt.assess("omit March 26 at shift " + str(shift), subset)
        together.extend(subset)
    pt.assess("omit March 26 all shifts", together)
    predict = choices(reader, days, "predict")
    full = choices(reader, days, "full")
    for mode, pool in (("measured", central), ("predict", predict), ("full", full)):
        print(mode, "choices by date", *(len(pool.get(k, ())) for k in days))
    compare = {k: v for k, v in central.items() if k != DAY}
    print("prediction equals deletion", compare == predict)
    print("full subset of deletion", full.keys() == compare.keys() and
          all(v <= compare[k] for k, v in full.items()))
    pt.assess("predict", configs(predict))
    pt.assess("full", configs(full))
    print("Both interval solvers and both enumerators agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
