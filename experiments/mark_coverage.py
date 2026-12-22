"""Check the scope of the paired annotation comparison. See mark-coverage-plan.md."""
from bisect import bisect_left
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from other_audio import SCRIPT, check

EXPECTED = {
    "sw119a": (4, 5, 31, 31), "sw119b": (3, 4, 37, 38),
    "sw090a": (28, 30, 134, 143), "sw090b": (4, 4, 223, 226),
    "sw091a": (9, 9, 26, 26), "sw091b": (12, 13, 19, 19),
    "sw133a": (0, 0, 0, 0),
}


def origins(os, jc, rows, dates, flags, table):
    cohort = os.cohorts(jc, rows, flags)["far"]
    p = os.prepare(jc, cohort, dates, flags)
    ends = defaultdict(list)
    for row in rows:
        if row["focal"] == 1 and row["complete"] and row["line"] not in flags:
            ends[row["tag"]].append(row["end"])
    targets = {}
    for (i, risk, age), (date, cnt, event) in zip(p["risk"], p["D"], strict=True):
        iv = p["ivs"][i]
        k = iv["target"]
        b = table[k]
        assert iv["event"] and iv["tag"] == b["tag"] and iv["voice"] == b["voice"]
        assert dates[b["tag"]] == date and i in risk and sum(cnt.values()) == len(risk)
        t = iv["E"]+age
        assert t == b["start"] and k not in targets and k not in flags
        exposed = any(t-2*jc.U < e <= t for e in ends[b["tag"]])
        assert exposed == event[os.C]
        targets[k] = exposed
    assert (len(targets), sum(targets.values())) == (957, 93)
    return targets


def mark(os, jc, rows, flags, dates):
    def sec(s):
        return os.seconds(jc, s)

    groups = defaultdict(list)
    for r in rows:
        groups[r["tag"]].append(r)
    marks, claimed, ties = [], Counter(), Counter()
    for a, b in os.PAIRS:
        offset, drift = os.clock(jc, groups[a], groups[b])
        for source, tag in ((b, a), (a, b)):
            local = groups[tag]
            here = sorted((sec(r["start"]), sec(r["last"]), r["focal"], r["line"]) for r in local)
            wearer = [r for r in here if r[2] == 1]
            if not wearer:
                continue
            ends = [sec(r["end"]) for r in local if r["focal"] == 1 and r["complete"] and r["line"] not in flags]
            on = [(sec(s)-os.EDGE, sec(e)+os.EDGE) for s, e, _ in jc.clusters(local)]
            starts = [x[0] for x in here]
            for r in groups[source]:
                t = sec(r["start"])
                at = t+offset+drift*t if source == a else (t-offset)/(1+drift)
                if not any(lo <= at <= hi for lo, hi in on):
                    continue
                i = bisect_left(starts, at)
                j = min(range(max(0, i-1), min(i+1, len(here))), key=lambda k: abs(starts[k]-at))
                near = here[j]
                dist = min(abs(x[0]-at) for x in here)
                tied = [x for x in here if abs(x[0]-at) == dist]
                # Match the parent's sorted bisect_left. The preceding group
                # contributes its last member, the following group its first.
                prior = [x for x in tied if x[0] < at]
                assert near == (prior[-1] if prior else tied[0])
                found = abs(near[0]-at) <= os.FOUND
                if found and len(tied) > 1:
                    ties[near[2] == 1, len({x[2] for x in tied}) > 1] += 1
                candidates = [x["line"] for x in local
                              if r["complete"] and x["complete"] and r["n"] == x["n"]
                              and abs(sec(x["start"])-at) <= os.FOUND
                              and all(abs(u-v) <= 2*jc.U//1000
                                      for u, v in zip(r["gaps"], x["gaps"], strict=True))]
                claimed.update(candidates)
                if found and near[2] == 1:
                    continue
                broad = any(s <= at <= e+2 for s, e, _, _ in wearer)
                during = any(s <= at <= e for s, e, _, _ in wearer)
                model = any(at-2 < e <= at for e in ends)
                assert not model or broad
                marks.append(dict(tag=tag, day=dates[tag], own=r["focal"] == 1,
                                  broad=broad, model=model, during=during,
                                  match=near[3] if found else None,
                                  untied=near[3] if found and len(tied) == 1 else None,
                                  shape=candidates[0] if len(candidates) == 1 else None))
    print("ties (wearer excluded, mixed labels)", ties)
    for r in marks:
        if claimed[r["shape"]] != 1:
            r["shape"] = None
    return marks


def counts(rows, cue="model", pick="match"):
    cells = []
    for yes in (True, False):
        group = [r for r in rows if r[cue] == yes]
        cells.extend([sum(r[pick] is not None for r in group), len(group)])
    return tuple(cells)


def show(label, rows):
    for method in ("match", "untied", "shape"):
        a, b, c, d = counts(rows, "model", method)
        print(label, method, a, b, c, d, "ratio", round((a/b)/(c/d), 5) if b and c else None)


def main(script, modules, data):
    check(script, SCRIPT)
    spec = spec_from_file_location("other_shortage", script)
    os = module_from_spec(spec)
    spec.loader.exec_module(os)
    jc = os.parent(modules)
    rows = jc.load(data, jc.manifest())
    dates = jc.tag_dates(rows)
    flags = jc.flag_duplicates(rows, dates)
    cls = jc.ipi_classes(rows, jc.signatures(rows, flags))
    table = {r["line"]: r for r in rows}
    targets = origins(os, jc, rows, dates, flags, table)
    marks = mark(os, jc, rows, flags, dates)
    for tag, expected in EXPECTED.items():
        assert counts([r for r in marks if r["tag"] == tag], "broad") == expected
    assert counts(marks, "broad") == (60, 65, 470, 483)
    for tag in sorted({table[k]["tag"] for k in targets}):
        ids = [k for k in targets if table[k]["tag"] == tag]
        print(tag, dates[tag], "targets/exposed", len(ids), sum(targets[k] for k in ids))
    print("split", Counter(("cue" if r["model"] else "during" if r["during"] else
                            "other broad" if r["broad"] else "outside", bool(r["match"])) for r in marks))
    print("repeated nearest", sum(bool(r["match"]) for r in marks)-len({r["match"] for r in marks if r["match"]}))
    print("shape differs from nearest", sum(bool(r["shape"]) and r["shape"] != r["match"] for r in marks))
    show("all", marks)
    show("source wearer", [r for r in marks if r["own"]])
    for d in sorted({dates[t] for t in EXPECTED}):
        show(d, [r for r in marks if r["day"] == d])
        show("without "+d, [r for r in marks if r["day"] != d])
    for name, subset in [("all", marks), ("source wearer", [r for r in marks if r["own"]])]:
        for key in ("match", "untied", "shape"):
            found = {r[key] for r in subset if r[key]}
            print(name, key, "distinct found", len(found), "duplicate", len(found & flags),
                  "not far", sum(cls.get(i) != "far" for i in found),
                  "both", sum(cls.get(i) != "far" for i in found & flags))
            for yes in (True, False):
                event = {i for i, cue in targets.items() if cue == yes}
                paired = {i for i in event if table[i]["tag"] in EXPECTED}
                checked = {r[key] for r in subset if r["model"] == yes}
                print(name, key, "cue", yes, "total/paired/match/same exposure",
                      len(event), len(paired), len(event & found), len(event & checked))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
