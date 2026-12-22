"""Where can a level-at-click-five warning precede a #539 steep descent?"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from companion_descent import FLAGS, calls, motion, sources


def anchors(m, rows):
    wear = m["wearer_calls"](rows, Path("."))
    check = m["companion_rows"](rows, wear)
    by_rec = defaultdict(list)
    for i, r in enumerate(rows, 2):
        if r["Whale"] != "1" and int(r["nClicks"]) >= 5:
            by_rec[r["REC"]].append((i, r))
    found = {}
    for w in wear:
        st = m["state"](w["sp"], w["pitch"])
        if st not in ("desc", "level"):
            continue
        for i, r in by_rec[w["rec"]]:
            to = float(r["TsTo"])
            dist = abs(to-w["t"])
            if dist <= 60 and (i not in found or dist < found[i][0]):
                item = dict(tag=w["tag"], name=w["name"], st=st, reg=m["is_regular"](r),
                            anchor=(w["rec"], w["t"]), before=to < w["t"])
                found[i] = dist, item
    assert [v[1] for v in found.values()] == check and len(check) == 977
    return {k: v[1] for k, v in found.items()}


def windows(valid, back, ahead):
    """Complete inclusive intervals, indexed by the present tick."""
    lost = np.r_[0, np.cumsum(~valid)]
    ok = np.zeros(len(valid), bool)
    span = back+ahead+1
    ok[back:len(valid)-ahead] = lost[span:] == lost[:-span]
    return ok


def timeline(name, path):
    tag = name[-4:]
    dep, pitch = motion(path)
    valid = np.isfinite(dep) & np.isfinite(pitch)
    if tag in FLAGS:
        valid[10*(FLAGS[tag]-30):] = False
    if tag == "078c":
        valid[163463:] = False
    if tag == "091a":
        valid[64170:64471] = False
    ready = windows(valid, 400, 0)
    complete = windows(valid, 400, 300)
    long = windows(valid, 400, 600)
    # Only query states inside complete windows.
    speed = (np.roll(dep, 10)-np.roll(dep, 60))/5
    acc = np.r_[0., np.cumsum(np.where(valid, pitch, 0.))]
    angle = np.full(len(dep), np.nan)
    angle[50:] = (acc[50:-1]-acc[:-51])/50
    edge = np.flatnonzero(abs(abs(angle)-20) < 1e-7)
    for i in edge:
        angle[i] = pitch[i-50:i].mean()
    level = (abs(speed) < .3) & (abs(angle) < 20)
    steep = (speed >= .5) & (angle <= -20)
    run = steep & np.roll(steep, -10) & np.roll(steep, -20)
    run[-20:] = False
    future = np.zeros(len(dep), bool)
    for k in range(70, 281, 10):
        future[:-k] |= run[k:]
    # Independent reverse lookup from each run via a difference array per phase.
    reverse = np.zeros(len(dep), bool)
    for phase in range(10):
        series = run[phase::10]
        starts = np.flatnonzero(series)
        starts = starts[starts >= 7]
        delta = np.zeros(len(series)+1, int)
        np.add.at(delta, np.maximum(0, starts-28), 1)
        np.add.at(delta, starts-6, -1)
        reverse[phase::10] = np.cumsum(delta[:-1]) > 0
    assert np.array_equal(future, reverse)
    return dep, pitch, ready, complete, long, level, steep, future


def opportunities(mask, decisions):
    hits = np.flatnonzero(mask)
    times = sorted(t for t, _ in decisions)
    regular = {t for t, reg in decisions if reg}
    groups = near = any_call = any_regular = 0
    for part in np.split(hits, np.flatnonzero(np.diff(hits) > 300)+1):
        if not len(part):
            continue
        groups += 1
        # Each intra-group gap is <=30 s, so the +/-60 s union is contiguous.
        near += bisect_left(times, part[0]-600) < bisect_right(times, part[-1]+600)
        inside = [t for t in times[bisect_left(times, part[0]):bisect_right(times, part[-1])]
                  if mask[t]]
        any_call += bool(inside)
        any_regular += bool(regular.intersection(inside))
    return np.array([len(hits), groups, any_call, any_regular, near], dtype=int)


def run(args):
    m, rows, files = sources(args)
    assoc = anchors(m, rows)
    hh = Counter()
    count = defaultdict(Counter)
    dates = defaultdict(Counter)
    reach = defaultdict(lambda: np.zeros(5, int))
    checked = set()
    for name, path in sorted(files.items()):
        day = name[:-1]
        dep, pitch, ready, full, long, level, steep, future = timeline(name, path)
        decisions = []
        for i, line, _, _, cue in calls(m, rows, name[-4:]):
            can = 0 <= i < len(dep) and ready[i]
            state = ("excluded" if not can else "level" if level[i] else
                     "desc" if steep[i] else "middle")
            if can:
                def code(j):
                    return m["state"]((dep[j-10]-dep[j-60])/5, pitch[j-50:j].mean())
                assert (code(i) or "middle") == state
            if line in assoc:
                checked.add(line)
                item = assoc[line]
                assert bool(cue) == item["reg"] and item["name"] == name
                r = rows[line-2]
                end = Decimal(r["TsTo"])+sum(Decimal(r["ICI%d" % j]) for j in range(1, 5))
                anchor = Decimal(str(item["anchor"][1]))
                for label, use in (("all", True), ("started", item["before"]),
                                   ("fifth", end < anchor), ("grid", Decimal(i)/10 < anchor)):
                    if use:
                        hh[item["st"], cue, label, state] += 1
            tab = count[state, cue]
            tab["n"] += 1
            if not can or not full[i]:
                continue
            tab["known"] += 1
            decisions.append((i, cue))
            seq = "".join("1" if code(i+10*k) == "desc" else "0" for k in range(7, 31))
            assert future[i] == ("111" in seq)
            tab["single"] += "1" in seq
            tab["sustained"] += int(future[i])
            if level[i]:
                dates[day][cue] += 1
                dates[day]["hits"] += int(future[i])
            if long[i]:
                tab["long"] += 1
                extended = steep[i+70:i+601:10]
                tab["hits60"] += int(np.any(extended[:-2] & extended[1:-1] & extended[2:]))
        reach[day] += opportunities(full & level & future, decisions)
    assert checked == set(assoc)
    for k, tab in sorted(count.items()):
        print("all", *k, *(tab[key] for key in ("n", "known", "single", "sustained", "long", "hits60")))
    print("support", len(dates), sum(bool(v[0] and v[1] and v["hits"]) for v in dates.values()))
    for st in ("desc", "level"):
        for cue in (0, 1):
            for label in ("all", "started", "fifth", "grid"):
                vals = [hh[st, cue, label, state] for state in ("level", "desc", "middle", "excluded")]
                print("H8clock", st, cue, label, sum(vals), *vals)
    totals = np.array(list(reach.values()))
    print("opportunities", *totals.sum(axis=0))
    print("dates", *(totals > 0).sum(axis=0), "of", len(reach))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", type=Path)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("sensors", type=Path, nargs="+")
    run(parser.parse_args())
