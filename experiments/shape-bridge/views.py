"""FL239. Intervening calls, one-use support and direct linked views."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support as s


def links():
    oid, key = s.TABLES[0]
    joined = defaultdict(set)
    for r in s.table(subprocess.check_output(["git", "cat-file", "blob", oid]), key):
        if r["table"] == "S19A":
            a, b = int(r["line"]), int(r["other_line"])
            joined[a].add(b)
            joined[b].add(a)
    return joined


def discover(raw, groups, chosen, clean, other, time):
    candidates = defaultdict(set)
    for (d, tag, rec, bout), ids in groups.items():
        if tag != chosen.get(d):
            continue
        w = [i for i in ids if s.focal(raw[i])]
        if len(w) < 3:
            continue
        base = min(time[i] for i in w)
        block = {i: int((time[i]-base)//60) for i in w}
        for a in ids:
            if a not in clean or not other(a):
                continue
            before = [p for p in w if time[p] < time[a]]
            after = [t for t in w if time[t] > time[a]]
            if not before or not after or len(before)+len(after) != len(w):
                continue
            p, t = max(before, key=time.get), min(after, key=time.get)
            if any(time[i] in (time[p], time[t]) for i in w if i not in (p, t)):
                continue
            if not (p in clean and t in clean and block[p] == block[t]):
                continue
            if sum(i in clean and block[i] == block[p] for i in w) < 3:
                continue
            if time[t]-time[p] > 30 or clean[p] >= time[a] or clean[a] >= time[t]:
                continue
            candidates[d, p, t].add(a)
    assert Counter(d for d, _, _ in candidates) == {"2015-04-01": 13, "2015-04-07": 2}
    assert len(set().union(*candidates.values())) == sum(map(len, candidates.values()))
    return candidates


def disjoint(rows, time, owner):
    witness = set()
    last = {}
    for p, t in sorted(rows, key=lambda pt: time[pt[1]]):
        key = owner[p]
        if time[p] > last.get(key, -float("inf")):
            assert witness.isdisjoint([p, t])
            witness.update([p, t])
            last[key] = time[t]
    upper = next(k for k in reversed(range(len(rows)+1))
                 if any(len({i for pair in sub for i in pair}) == 2*k
                        for sub in combinations(rows, k)))
    assert upper == len(witness)//2
    return upper


def main(path):
    raw, blocked, shared = s.load(path)
    _, groups, choice = s.layout(raw)
    time = {i: float(r["TsTo"]) for i, r in raw.items()}
    bad = blocked | shared
    clean = {i: z for i, r in raw.items() if i not in bad
             and r["Tag"] != "sw133b" and s.form(r) and (z := s.end(r)) is not None}
    owner = {i: g for g, ids in groups.items() for i in ids}

    def other(i):
        return float(raw[i]["Focal"] or -1) == 0 and int(raw[i]["Whale"]) > 1

    recorders = defaultdict(set)
    for r in raw.values():
        date = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        recorders[s.datetime.strptime(date, "%d-%m-%Y").date().isoformat()].add(r["Tag"])
    pairs = links()
    cases = discover(raw, groups, choice, clean, other, time)
    print("edges", len(cases), "middle choices", sum(map(len, cases.values())))
    names = ("all", "sole", "other_view_day", "middle_link", "middle_focal",
             "middle_focal_clean", "all_linked", "reciprocal")
    by = {k: defaultdict(set) for k in names}
    for (d, p, t), middle in cases.items():
        g = owner[p]
        assert g == owner[t]
        for a in middle:
            assert owner[a] == g
            by["all"][d].add((p, t))
            if sum(time[p] < time[i] < time[t] for i in groups[g]) == 1:
                by["sole"][d].add((p, t))
            if recorders[d] - {g[1], ""}:
                by["other_view_day"][d].add((p, t))
            for x in pairs[a]:
                assert raw[x]["Tag"] != g[1]
                by["middle_link"][d].add((p, t))
                if s.focal(raw[x]):
                    by["middle_focal"][d].add((p, t))
                    if x in clean:
                        by["middle_focal_clean"][d].add((p, t))
                for u, v in product(pairs[p], pairs[t]):
                    if not (raw[u]["Tag"] == raw[x]["Tag"] == raw[v]["Tag"]):
                        continue
                    by["all_linked"][d].add((p, t))
                    if not all(i in owner and i in clean for i in [u, x, v]):
                        continue
                    if not (owner[u] == owner[x] == owner[v] and owner[x][0] == d):
                        continue
                    if not (other(u) and s.focal(raw[x]) and other(v)
                            and raw[u]["Whale"] == raw[v]["Whale"]):
                        continue
                    if clean[u] < time[x] and clean[x] < time[v]:
                        by["reciprocal"][d].add((p, t))
    days = sorted(by["all"])
    print("edges and max disjoint by day", *days)
    for name in names:
        ct = [len(by[name][d]) for d in days]
        mx = [disjoint(by[name][d], time, owner) for d in days]
        print(name, sum(ct), sum(mx), "by_day", *ct, "maxima", *mx)


if __name__ == "__main__":
    main(sys.argv[1])
