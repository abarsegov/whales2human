"""Third-click path check on the public second-pairing selection."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from math import ceil
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stereo_latency as stx
import pvt_verify as verify


def isolate(path, decisions):
    indexed = {lines: (*v, lines) for lines, v in decisions.items()}
    panels = stx.link(path, indexed)
    targets, outcomes = set(), []
    for cases, model, guard in product(panels.values(), range(2), range(2)):
        fixed, unknown = set(), []
        for i, (p, choice) in enumerate(cases):
            if choice is None or guard and not p.safe:
                continue
            if choice[model] == "reversed":
                fixed.add(i)
            elif choice[model] in ("both", "neither"):
                unknown.append(i)
        ok = {}
        for k in range(1 << len(unknown)):
            swaps = fixed | {i for j, i in enumerate(unknown) if k & (1 << j)}
            ok[k] = stx.counts(cases, stx.HALF, swaps)[1] == 0
        pivots = [(j, i) for j, i in enumerate(unknown)
                  if any(ok[k] != ok[k ^ (1 << j)] for k in ok)]
        assert len(pivots) == 1
        j, i = pivots[0]
        assert all(ok[k] == bool(k & (1 << j)) for k in ok)
        targets.add(cases[i][1][-1])
        outcomes.append((len(ok), sum(ok.values())))
    pivot, = targets
    assert decisions[pivot][:2] == ("neither", "neither")
    return pivot, outcomes


def extend(rec, item, calls, mapped, shifts, points, previous):
    rows = [calls[i] for i in item.lines]
    if min(len(r.times) for r in rows) < 3:
        return "missing third"
    if max(r.times[1] for r in rows) >= min(r.times[2] for r in rows):
        return "interleaved"
    times = [t for i in range(3) for t in sorted(r.times[i] for r in rows)]
    centers = tuple(round((t - rows[0].start + rec.PAD) * rec.FS) for t in times)
    assert centers[:len(item.centers)] == item.centers
    if any(b - a <= 720 for a, b in zip(centers, centers[1:])):
        return "overlap"
    sources = [(mapped[item.lines[0]], 0)]
    if len(rows) == 2:
        sources.append((mapped[item.lines[1]], shifts[item.lines]))
    keys, cuts = [], []
    for t, center in zip(times, centers):
        for crop, off in sources:
            c = center - off
            if c - 360 >= 0 and c + 360 < len(crop):
                result = rec.measure(crop, (c,), (t,), points)
                if isinstance(result, str):
                    return result
                cut, key = result
                cuts.append(cut[0])
                keys.append(key[0])
                break
        else:
            return "edge"
    assert tuple(keys[:len(item.keys)]) == tuple(item.keys)
    if len(set(keys)) != len(keys):
        return "copy"
    result = rec.Slice(item.group, item.lines, centers, tuple(keys), tuple(cuts), item.answers)
    if any(rec.collision(result, old, shifts) for old in previous):
        return "repeat"
    return result


def support(modules, path, show):
    args, rec, score, drift, extra, original_verify = modules
    with redirect_stdout(StringIO()):
        decisions = stx.stereo(modules)
        keep, refs, _ = rec.assemble(args)
        rows, mapped = rec.read(args)
        shifts = rec.overlaps(rows, mapped)
    pivot, outcomes = isolate(path, decisions)
    linked = set()
    for r in stx.lat.table(HERE.parent / "tools/coda-pairs.csv", stx.lat.REGISTER):
        if r["table"] == "S19A":
            linked.update((int(r["line"]), int(r["other_line"])))
    assert linked.isdisjoint(pivot)
    offset = shifts[pivot]
    a, b = (mapped[i] for i in pivot)
    length = min(len(a) - max(0, offset), len(b) + min(0, offset))
    assert length > 0
    assert np.array_equal(a[max(offset, 0):max(offset, 0) + length],
                          b[max(-offset, 0):max(-offset, 0) + length])
    points = sorted(t for r in rows for t in r.times)
    calls = {r.line: r for r in rows}
    if show:
        print("8 settings, one common pivot. allocations/feasible, screened then wider")
        print(" ".join("%d/%d" % v for v in outcomes))
        print("pivot has no registered other tag. two S07 crops share exact PCM")
    accepted, controls, pivot_state = [], [], None
    for label, batch, dest in [("pairs", keep, accepted), ("isolated", refs, controls)]:
        status = Counter()
        for item in batch:
            value = extend(rec, item, calls, mapped, shifts, points, accepted + controls)
            state = value if isinstance(value, str) else "pass"
            status[state] += 1
            if state == "pass":
                dest.append(value)
            if item.lines == pivot:
                pivot_state = state
        if show:
            print(label, sorted(status.items()), "retained blocks", len({x.group for x in dest}))
    assert pivot_state is not None
    if show:
        print("pivot support", pivot_state)
    return accepted, controls, calls, pivot, pivot_state, decisions


def spectra(score, cuts):
    return score.normalized(np.array([score.spectrum(c) for c in cuts]))


def reference_errors(score, refs):
    if not refs:
        return []
    z = np.array([spectra(score, r.cuts) for r in refs])
    err = np.maximum(score.distance(z[:, 0], z[:, 2]), score.distance(z[:, 1], z[:, 2]))
    return [(r.group, v) for r, v in zip(refs, err)]


def threshold(errors, hold, omit=None):
    train = [(g, value) for g, value in errors if g != hold and g != omit]
    if len(train) < 12 or len({g for g, _ in train}) < 2:
        return None
    return sorted(v for g, v in train)[ceil(9 * len(train) / 10) - 1]


def edges(score, cuts):
    z = spectra(score, cuts)
    return score.distance(z[np.repeat(np.arange(4), 2)],
                          z[np.tile([4, 5], 4)]).reshape(4, 2)


def assign(e, limit):
    # Which bijections from the starts and seconds to the thirds exist?
    def feasible(x):
        return [k for k in (0, 1) if max(x[0, k], x[1, 1-k]) < limit]
    allowed = tuple(sorted({i ^ j for i in feasible(e[:2]) for j in feasible(e[2:])}))
    assert allowed == verify.check(e[:2], e[2:], limit)
    return allowed


def classify(e, limit, key):
    if limit is None:
        return "no_ref"
    choices = assign(e, limit)
    assert assign(e[:, ::-1], limit) == choices
    assert assign(e[[0, 1, 3, 2]], limit) == tuple(sorted(1-i for i in choices))
    for k in (2, 3):
        assert len(assign(e[[0, 1, k, k]], limit)) != 1
    if np.any(abs(e - limit) <= 1e-6):
        return "edge"
    if len(choices) == 1:
        return "listed" if choices[0] == key else "reversed"
    return "both" if choices else "neither"


def controls(score, refs, calls, errors, show):
    groups, tally = set(), Counter()
    for g in sorted({r.group for r in refs}):
        limit = threshold(errors, g)
        roles = [[], []]
        for r in sorted((r for r in refs if r.group == g), key=lambda x: calls[x.lines[0]].start):
            roles[calls[r.lines[0]].role].append(r)
        for a, b in zip(*roles):
            assert not set(a.keys).intersection(b.keys)
            cuts = [cut for pair in zip(a.cuts, b.cuts) for cut in pair]
            tally[classify(edges(score, cuts), limit, 0)] += 1
            groups.add(g)
    n = sum(tally.values())
    passed = n >= 12 and len(groups) >= 3 and 3*tally["listed"] >= 2*n and tally["reversed"] <= 1
    if show:
        print("pseudo pairs", n, "blocks", len(groups), "listed means constructed")
        print(sorted(tally.items()))
        print("gate", passed)
    return passed


def field(score, pairs, pivot, state, decisions, errors, gate):
    tally, robust = Counter(), Counter()
    comparable, conflict = [0, 0], [0, 0]
    target, stable, omitted = state, False, Counter()
    for r in pairs:
        e = edges(score, r.cuts)
        status = classify(e, threshold(errors, r.group), r.answers[0])
        tally[status] += 1
        stress = [classify(e, threshold(errors, r.group, g), r.answers[0])
                  for g in sorted({g for g, _ in errors if g != r.group})]
        unique = status in ("listed", "reversed")
        repeat = unique and bool(stress) and all(x == status for x in stress)
        if repeat:
            robust[status] += 1
        for i in range(2):
            earlier = decisions[r.lines][i]
            if unique and earlier in ("listed", "reversed"):
                comparable[i] += 1
                conflict[i] += int(earlier != status)
        if r.lines == pivot:
            target, stable, omitted = status, repeat, Counter(stress)
    print("original pairs", len(pairs), "of 22", sorted(tally.items()))
    print("stable unique under block omissions", sorted(robust.items()))
    print("co-unique comparisons fixed expanded", *comparable, "conflicts", *conflict)
    print("pivot", target, "omissions", sorted(omitted.items()))
    print("control gate", gate, "candidate", stable and gate)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, parent, source, clips = sys.argv[1:]
    if mode not in ("support", "controls", "field"):
        raise ValueError("expected support, controls or field")
    modules = stx.load_parent(Path(parent), stx.Sources(Path(source), Path(clips)))
    pairs, refs, calls, pivot, state, decisions = support(modules, Path(source), mode == "support")
    if mode != "support":
        score = modules[2]
        errors = reference_errors(score, refs)
        gate = controls(score, refs, calls, errors, mode == "controls")
        if mode == "field":
            field(score, pairs, pivot, state, decisions, errors, gate)
