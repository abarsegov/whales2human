"""Predeclared annotation counts only. No analysis by sign of turn."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from headings import DATES, data
from envelope import panel, distinct
from sound_inputs import CLOCKS, TYPES, events


def match(a, t, g, left, right):
    """Return recent, older and potential duplicates. All times in ms."""
    assert a+60000+g <= t
    recent = {i for i, (_, u) in left.items() if a < u <= a+60000}
    older = {i for i, (_, u) in left.items() if a-180000 < u <= a-120000}
    veto = set()
    if bool(recent) != bool(older):
        for i in recent | older:
            x, y = left[i]
            for j, (b, c) in right.items():
                if c > t:
                    continue
                lo = max(-g, b-x-1000, c-y-1000)
                hi = min(g, b-x+1000, c-y+1000)
                if lo <= hi:
                    veto.add((i, j))
    return recent, older, veto


def inputs(events_by_id, group, cases, kind):
    for key, a in sorted(cases.items()):
        A, B, t = key
        for clock in CLOCKS:
            yield key, clock, (100*a, 100*t, 100*group[-1],
                               events_by_id[A, kind, clock], events_by_id[B, kind, clock])


def reports(group, cases, marks):
    for kind in TYPES:
        layer = {clock: {} for clock in CLOCKS}
        for key, clock, args in inputs(marks, group, cases, kind):
            layer[clock][key] = match(*args)
        yield kind, layer


def orientation(obs):
    recent, old, _ = obs
    return int(bool(recent)) - int(bool(old))


def pairs(keys):
    return f"{len(keys)}/{distinct(keys)}"


def count(layer, keys):
    groups = []
    for clock in CLOCKS:
        here = layer[clock]
        groups.extend([{k for k in keys if here[k][0]},
                       {k for k in keys if orientation(here[k]) == 1},
                       {k for k in keys if orientation(here[k]) == -1}])
    by = {}
    for s in (1, -1):
        by[s] = {k for k in keys if all(orientation(layer[c][k]) == s for c in CLOCKS)}
    veto = {k for k in by[1] | by[-1] if any(layer[c][k][2] for c in CLOCKS)}
    first, second = [by[s] - veto for s in (1,-1)]
    groups.extend([by[1]|by[-1], veto, first, second, first|second])
    return groups


def self_test():
    left = {1:(-1,0), 2:(1,60000), 3:(-181000,-180000), 4:(-200000,-120000)}
    assert match(0,73000,13000,left,{}) == ({2},{4},set())
    left = {1:(0,60000)}
    right = {2:(13000,73000), 3:(13000,73001), 4:(1000,63001), 5:(1000,63000)}
    assert match(0,73000,13000,left,right)[2] == {(1,2),(1,5)}
    assert match(0,73000,13000,{1:(50000,60001)},right) == (set(),set(),set())


if __name__ == "__main__":
    self_test()
    rows = data()
    marks = events(sys.argv[1], rows)
    print("Every cell directed/distinct(B,t). R=any recent, +=recent only, -=older only.")
    print("date set class n GMT_R GMT_+ GMT_- elapsed_R elapsed_+ elapsed_- agree_exclusive veto kept_+ kept_- kept_total")
    for group in DATES:
        (nominal, _, _, stable, _, _), _ = panel(rows, group)
        for kind, layer in reports(group, nominal, marks):
            for scope, keys in (("guarded", nominal), ("same", stable)):
                print(group[0], scope, kind, pairs(keys), *map(pairs,count(layer,keys)))
