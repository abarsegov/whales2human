"""Reverse projection from #1083's events. See mark-reach-plan.md."""
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mark_coverage import SCRIPT, check, origins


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
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    events = origins(os, jc, rows, dates, flags, {r["line"]: r for r in rows})
    totals, projection = defaultdict(Counter), Counter()
    invariant = set()
    case_labels = Counter()
    for a, b in os.PAIRS:
        shift, drift = os.clock(jc, by_tag[a], by_tag[b])
        scale = 1+drift
        assert .999 < scale < 1.001
        for tag, peer in ((a, b), (b, a)):
            loc, other = by_tag[tag], by_tag[peer]
            focal = [r for r in loc if r["focal"] == 1]
            usable = [r for r in focal if r["line"] not in flags and r["complete"]]
            if not focal:
                continue
            offset, rate = (shift, scale) if tag == a else (-shift/scale, 1/scale)
            intervals = [(lo/jc.U, hi/jc.U) for lo, hi, _ in jc.clusters(other)]
            span = min(r["start"]/jc.U for r in other), max(r["last"]/jc.U for r in other)

            def examine(r):
                start = r["start"]/jc.U
                t = offset+rate*start
                out = Counter(n=1)
                out["span"] = int(span[0] <= t <= span[1])
                for margin in (0, 30, 60):
                    out["cluster"+str(margin)] = int(any(x-margin <= t <= y+margin for x, y in intervals))
                errors = [(abs(s["start"]/jc.U-t), s) for s in other]
                for tol in (.05, .25, .5, 2):
                    candidates = [s for delta, s in errors if delta <= tol]
                    reverse = [s for s in other if abs((s["start"]/jc.U-offset)/rate-start) <= tol/rate]
                    assert candidates == reverse
                    shape = [s for s in candidates if s["complete"] and r["complete"] and jc.same_gaps(r, s)]
                    out["time"+str(tol)] = int(bool(candidates))
                    out["shape"+str(tol)] = int(bool(shape))
                    if tol == .05:
                        out["in30_hit"] = int(bool(candidates) and out["cluster30"])
                return out

            local = defaultdict(Counter)
            for r in loc:
                k = r["line"]
                if k not in events:
                    continue
                category = "exposed" if events[k] else "control"
                local[category].update(examine(r))
                ends = [v for v in usable if r["start"]-jc.END_WIN < v["end"] <= r["start"]]
                assert bool(ends) == events[k]
                if ends:
                    summaries = [examine(v) for v in ends]
                    local["cue start per exposed"].update({key: max(c[key] for c in summaries)
                                                           for key in summaries[0]})
                    local["cue start per exposed"]["cue rows"] += len(ends)
            for key, counts in local.items():
                totals[key].update(counts)
                print(tag, key, [counts[q] for q in ("n", "span", "cluster30", "time0.05", "time2")])

            # Rebuild the broad denominator, count complete ends before
            # and after flags, and trace the three projected-cue cases.
            here = [(lo/jc.U, hi/jc.U) for lo, hi, _ in jc.clusters(loc)]
            for v in other:
                for u in loc:
                    if not (u["focal"] == 1 or v["focal"] == 1):
                        continue
                    if u["complete"] and v["complete"] and jc.same_gaps(u, v):
                        assert u["line"] in flags and v["line"] in flags
                        invariant.add(tuple(sorted((u["line"], v["line"]))))
                at = (v["start"]/jc.U-offset)/rate
                if not any(x-30 <= at <= y+30 for x, y in here):
                    continue
                closest = min(abs(r["start"]/jc.U-at) for r in loc)
                tied = sorted((r["start"], r["last"], r["focal"], r["line"]) for r in loc
                              if abs(r["start"]/jc.U-at) == closest)
                prior = [x for x in tied if x[0]/jc.U < at]
                _, _, who, idx = prior[-1] if prior else tied[0]
                found = closest <= .05
                if found and who == 1:
                    continue
                if not any(r["start"]/jc.U <= at <= r["last"]/jc.U+2 for r in focal):
                    continue
                prev = [r for r in focal if r["complete"] and at-2 < r["end"]/jc.U <= at]
                good = any(r["line"] not in flags for r in prev)
                kind = "eligible" if good else "flagged only" if prev else "none"
                projection[kind, found] += 1
                if good:
                    assert found
                    case_labels[idx in flags, cls.get(idx), idx in events] += 1
    assert totals["exposed"]["n"] == 8 and totals["control"]["n"] == 90
    assert sum(projection.values()) == 65 and sum(n for (_, yes), n in projection.items() if yes) == 60
    assert sum(case_labels.values()) == 3
    for key, values in totals.items():
        print("total", key, dict(values))
    print("all pattern pairs with wearer flagged", len(invariant))
    print("broad denominator by end", projection)
    print("eligible cases (flagged, class, event)", case_labels)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
