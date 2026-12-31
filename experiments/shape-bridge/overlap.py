"""FL240. Align the two earlier panels of 75 at original-row resolution."""
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support as s
import views

DEP = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
DPIN = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
FIVES = {"5R1", "5R2", "1+1+3"}


def main(path):
    raw, blocked, shared = s.load(path)
    _, groups, selected = s.layout(raw)
    bad = blocked | shared
    clean = {i: z for i, r in raw.items() if i not in bad and r["Tag"] != "sw133b"
             and s.form(r) and (z := s.end(r)) is not None}
    time = {i: float(r["TsTo"]) for i, r in raw.items()}

    def other(i):
        return raw[i]["Focal"] == "0.0" and int(raw[i]["Whale"]) > 1

    fresh = views.discover(raw, groups, selected, clean, other, time)
    bridge = {(p, a, t) for (_, p, t), middle in fresh.items() for a in middle}
    assert len(bridge) == 16
    span = {("20"+r["tag"][2:4], "sw"+r["tag"][5:]):
            (float(r["on_whale_s"]), float(r["off_whale_s"]))
            for r in s.table(subprocess.check_output(["git", "cat-file", "blob", DEP]), DPIN)}
    tag, day, n, label, stop, gap, tapes = {}, {}, {}, {}, {}, {}, defaultdict(list)
    for i, r in raw.items():
        tag[i] = r["Tag"]
        day[i] = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        if tag[i] in {"sw133b", "sw114a"} or r["Focal"] not in {"1.0", "0.0"}:
            continue
        n[i] = int(r["nClicks"])
        k = r["guy_coda_type"]
        label[i] = k if not k or k in FIVES | {"10i", "4R2"} else "other"
        stop[i] = time[i]+float(r["Duration"])
        gap[i] = tuple(float(r["ICI%d" % j]) for j in range(1, min(n[i], 41)))
        tapes[tag[i]].append(i)
    assert len(n) == 3775
    wear = {i for i in n if s.focal(raw[i])}
    assert wear == {i for i in n if raw[i]["Focal"] == "1.0"}

    def copy(i, j):
        return n[i] == n[j] and max((abs(u-v) for u, v in zip(gap[i], gap[j])), default=0.) <= .002

    accepted, why = set(), {}
    for tape, ids in tapes.items():
        ids = sorted(ids, key=time.get)
        w = [i for i in ids if i in wear]
        o = [i for i in ids if i not in wear]
        for p, x in pairwise(w):
            key = p, x
            if not 1 <= time[x]-stop[p] <= 20:
                why[key] = "pause"
                continue
            if any(time[i] < time[x] and stop[i] > time[x]-.5 for i in o):
                why[key] = "last_half_second"
                continue
            possible = [i for i in o if time[i] > stop[p] and stop[i] <= time[x]-.5]
            if not possible:
                why[key] = "no_H"
                continue
            h = possible[-1]
            if not all(label[i] for i in (p, h, x)):
                why[key] = "untyped"
                continue
            on, off = span[day[x][-4:], tape]
            if time[p] < on or stop[x] > off:
                why[key] = "exclude_attachment"
            elif any(day[i] == day[j] and tag[j] != tape and copy(i, j)
                     for i in (p, x) for j in wear):
                why[key] = "exclude_double_wearer"
            elif any(abs(time[h]-time[i]) <= 2 and copy(h, i) for i in w):
                why[key] = "exclude_copy"
            else:
                accepted.add((p, h, x))
                why[key] = "other_middle"
    excluded = Counter(k for k in why.values() if k.startswith("exclude"))
    print("older exclusions", sorted(excluded.items()))
    hits = sum(label[h] == label[x] for p, h, x in accepted)
    own = sum(label[p] == label[x] for p, h, x in accepted)
    print("before after H_matches P_matches", len(accepted)+excluded.total(), len(accepted), hits, own)
    assert (len(accepted)+excluded.total(), len(accepted), hits, own) == (155, 145, 79, 114)
    named = {v for v in accepted if all(n[i] == 5 and label[i] in FIVES for i in v)}
    boxes = defaultdict(set)
    for p, h, x in accepted:
        if n[h] == n[x]:
            boxes[tag[p], label[p], n[h], n[x]].add((p, h, x))
    boxes = {k: v for k, v in boxes.items() if len(v) >= 2}
    paired = set().union(*boxes.values())
    check = len(named), len(paired), len(boxes), len({tag[p] for p, _, _ in paired}), len(
        {day[p] for p, _, _ in paired})
    print("named repeated cells tags dates", *check)
    assert check == (75, 75, 14, 10, 8)

    def fixed(values):
        return {v for v in values if all(s.form(raw[i]) for i in v)}

    print("rows middle5R1 all5R1 dates dates2 useful exact_in_FL238")
    for name, records in [("parent", accepted), ("named", named), ("repeat", paired),
                          ("intersection", paired & named)]:
        pure = fixed(records)
        daily = Counter(day[x] for _, _, x in pure)
        print(name, len(records), sum(s.form(raw[h]) for _, h, _ in records),
              *s.summarize(daily.values()), len(pure & bridge))
    older = fixed(accepted)
    print("older fixed per date", sorted(Counter(day[x] for _, _, x in older).items()))
    common = {(p, x) for p, a, x in bridge & accepted}
    newonly = {(p, x) for _, p, x in fresh} - common
    print("FL238 exact edges", len(common), "missing", len(newonly),
          sorted(Counter(why.get(k, "not_adjacent_or_excluded_tag") for k in newonly).items()))
    place = {i: k for k, ids in groups.items() for i in ids}

    def out(v):
        p, h, x = v
        if any(i not in place for i in v) or len({place[i] for i in v}) > 1:
            return "group"
        if selected[place[p][0]] != tag[p]:
            return "view"
        if any(i not in clean for i in v):
            return "quality"
        if not (clean[p] < time[h] and clean[h] < time[x]):
            return "gap_sum"
        w = sorted((i for i in groups[place[p]] if i in wear), key=time.get)
        if w[w.index(p)+1] != x or any(time[i] in (time[p], time[x]) for i in w if i not in (p, x)):
            return "wearer_order"
        if time[x]-time[p] > 30:
            return "span"
        block = {i: int((time[i]-time[w[0]])//60) for i in w}
        if block[x] != block[p] or sum(i in clean and block[i] == block[p] for i in w) < 3:
            return "block"
        raise AssertionError("unexplained")

    print("older fixed outside FL238", len(older-bridge),
          sorted(Counter(out(v) for v in older-bridge).items()))


if __name__ == "__main__":
    main(sys.argv[1])
