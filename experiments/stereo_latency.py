"""Retrospective aggregate intersection of T-4249 stereo and T-4246 delay tests."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as Q
from hashlib import sha1
from io import StringIO
from itertools import product
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assignment_coverage as cov
import latency_by_tag as lat
import stx_verify

BLOBS = {
    "recordings.py": "0787eb86a1b2ff9c745ccd533eac8c54eb5ced40",
    "score.py": "802099d483a07eb6b7ec2c92fb815e94c58c27e7",
    "drift.py": "919000414a07a1ce3855183bc6c182dee4af16e5",
    "extra.py": "011b7d593124f0bbc8b829f33467aaba4a6f41d5",
    "verify.py": "aa422466b6aa99783d194ee6afca351b78008c7c",
    "score.txt": "7eb668c733b02ce949161ad3e84daf03aaafea44",
    "drift.txt": "c473a4fe2226fb5582a9c50cea6592db0fdbc89a",
    "extra.txt": "b4f8bac6c5aa6ba59ca440314b3382e87c9e1def",
    "verify.txt": "5e42ae7c2e8c80a0827fde1cdef3e1cd6d59443b",
}
LABELS = ("listed", "reversed", "both", "neither")
HALF, SMALL = Q(1, 2), Q(3, 10)


class Sources:
    """Allow the caller to keep S19A and S07 on different disks."""
    def __init__(self, csv, clips):
        self.csv = csv
        self.clips = clips

    def __truediv__(self, relative):
        p = Path(relative)
        if p.parts == ("S19A", "dswp-2014-2016-retagged-maor-2025.csv"):
            return self.csv
        assert len(p.parts) == 2 and p.parts[0] == "S07" and p.suffix == ".wav"
        return self.clips / p.name


def load_parent(directory, sources):
    for file, expected in BLOBS.items():
        data = (directory/file).read_bytes().replace(b"\r\n", b"\n")
        assert sha1(f"blob {len(data)}\0".encode()+data).hexdigest() == expected, file
    sys.path.insert(0, str(directory.resolve()))
    import recordings
    import score
    import drift
    import verify
    import extra
    # Only redirect the argument parser. This preserves every source and crop check.
    args = SimpleNamespace(root=HERE.parent, data=sources)
    recordings.arguments = lambda: args
    return args, recordings, score, drift, extra, verify


def replay(directory, modules):
    args, recordings, score, drift, extra, verify = modules
    for mod in (score, drift, extra, verify):
        capture = StringIO()
        with redirect_stdout(capture):
            mod.main()
        expected = (directory/(mod.__name__ + ".txt")).read_text(encoding="utf8")
        got = capture.getvalue()
        if got != expected:
            diff = [i for i, (x, y) in enumerate(zip(got.splitlines(), expected.splitlines()), 1)
                    if x != y]
            raise ValueError(mod.__name__, "summary mismatch", diff, len(got), len(expected))
        print(mod.__name__, "matches", len(got.splitlines()), "lines")
    print("219 WAVs, 218 mapped rows, 71 exact intersections, 22 pairs in 5 blocks, 98 references")
    print("fixed 11/2/1/8, refined 13/2/1/6 (listed/reversed/both/neither)")
    print("independent Fourier and assignment checks reproduced")


def stereo(modules):
    args, recordings, score, drift, extra, verify = modules
    with redirect_stdout(StringIO()):
        keep, refs, allowed = recordings.assemble(args)
    assert (len(keep), len(refs), len(allowed)) == (22, 98, 5)
    assert len({line for item in keep for line in item.lines}) == 44
    assert sum(item.answers[1] == 0 for item in keep) == 19
    limits = score.thresholds(refs, allowed)
    decisions = {}
    for item in keep:
        key, starter = item.answers
        raw = np.array([score.spectrum(cut) for cut in item.cuts])
        costs = score.scores(raw)
        threshold = limits[item.group]
        fixed = score.evaluate(costs["stereo"], key, threshold)
        refined = extra.widened(raw, key, threshold, Counter())
        level = "reversed" if costs["level"][1-key] < costs["level"][key] else "listed"
        decisions[item.lines] = (fixed, refined, level, key, starter)
    for model, expected in enumerate(((11, 2, 1, 8), (13, 2, 1, 6), (21, 1, 0, 0))):
        counts = Counter(v[model] for v in decisions.values())
        assert tuple(counts[k] for k in LABELS) == expected
    return decisions


def link(path, decisions):
    # Collect the physical lines while leaving both parent selection functions intact.
    seen, original = [], lat.screen

    def note(a, b, linked):
        seen.append((a, b))
        return original(a, b, linked)

    try:
        lat.screen = note
        panels = cov.collect(path)
    finally:
        lat.screen = original
    assert len(seen) == 138
    index = {}
    for a, b in seen:
        d = b["start"]-a["start"]
        x, y = lat.ms(a["ICI1"]), lat.ms(b["ICI1"])
        if min(d, x-d, x, y) <= 2:
            continue
        key = a["Tag"], d, d+y-x
        assert key not in index
        index[key] = a["line"], b["line"]
    assert len(index) == 136
    out = {}
    for name, rows in panels.items():
        assert len(rows) == (97 if name == "screened" else 136)
        cases = []
        for p in rows:
            lines = index[p.tag, p.d, p.lag]
            choice = decisions.get(lines)
            if choice is not None:
                assert p.stereo and choice[4] == 0 and choice[3] == int(p.lag < 0)
            cases.append((p, choice))
        out[name] = cases
    return out


def counts(cases, b, swaps=frozenset()):
    rows = [(p.tag, p.d, -p.lag if i in swaps else p.lag) for i, (p, _) in enumerate(cases)]
    # Direct evaluation at zero and all possible open lower endpoints. Inside
    # a cell violations can only disappear before another interval starts.
    def minimum(pairs):
        intervals = lat.intervals(pairs, Q(1), Q(50), b)
        points = {Q(0), Q(50)} | {l for l, r in intervals if 0 <= l <= 50}
        return min(sum(l < t <= r for l, r in intervals) for t in points)

    tags = defaultdict(list)
    for tag, d, lag in rows:
        tags[tag].append((d, lag))
    result = minimum([(d, lag) for _, d, lag in rows]), sum(minimum(g) for g in tags.values())
    assert result == stx_verify.minima(rows, b)
    return result


def chosen(cases, model, label):
    return {i for i, (_, status) in enumerate(cases) if status and status[model] == label}


def primary(panels):
    print("panel model linked L R B N | 50% common tag | 30% common tag")
    for name, cases in panels.items():
        half = counts(cases, HALF)
        small = counts(cases, SMALL)
        assert half == ((1, 1) if name == "screened" else (3, 1))
        assert small == (0, 0)
        print(name, "original", len(cases), "-", "-", "-", "-", *half, *small)
        for model, desc in enumerate(("fixed", "refined")):
            stats = [len(chosen(cases, model, k)) for k in LABELS]
            swaps = chosen(cases, model, "reversed")
            result = counts(cases, HALF, swaps)
            print(name, desc, sum(stats), *stats, *result, *counts(cases, SMALL, swaps))
            if name == "screened" and not model:
                print("primary contradiction remains", result[1] > 0)


def variants(cases, model, guard):
    permitted = {i for i, (p, _) in enumerate(cases) if not guard or p.safe}
    swaps = chosen(cases, model, "reversed") & permitted
    variable = sorted((chosen(cases, model, "both") | chosen(cases, model, "neither")) & permitted)
    scores = []
    for bits in product((0, 1), repeat=len(variable)):
        changed = swaps | {i for i, bit in zip(variable, bits) if bit}
        scores.append(counts(cases, HALF, changed))
    out = [len(scores)]
    for axis in zip(*scores):
        out.extend([min(axis), max(axis), axis.count(0)])
    return out


def confirm(cases, model):
    fixed = chosen(cases, model, "listed") | chosen(cases, model, "reversed")
    reverse = chosen(cases, model, "reversed")
    tags, items = defaultdict(list), []
    for i, (p, _) in enumerate(cases):
        # Reuse the previous interval cover with the zero-cost set changed
        # to actual unique nominations. Remaining rows cost one if confirmed.
        updated = p._replace(stereo=i in fixed, lag=-p.lag if i in reverse else p.lag)
        items.append(updated)
        tags[p.tag].append(updated)
    unique = counts([(p, None) for p in items if p.stereo], HALF)
    joint = cov.certificate(items, lambda p: p.stereo)
    costs = [cov.certificate(rows, lambda p: p.stereo) for rows in tags.values()]
    separate = min((x for x in costs if x is not None), default=None)
    for n, cost in zip(unique, [joint, separate]):
        assert (n > 0) == (cost == 0)
    return len(fixed), *unique, joint, separate


def stress(panels):
    print("sensitivity: cases, common(min max zeros), tag(min max zeros)")
    print("check: unique n, unique contradictions(common tag), extra confirmations(common tag)")
    for name, cases in panels.items():
        for model, desc in enumerate(("fixed", "refined")):
            for guarded in (False, True):
                print(name, desc, "guard" if guarded else "free", *variants(cases, model, guarded))
            print(name, desc, "check", *confirm(cases, model))
        level = chosen(cases, 2, "reversed")
        left = [(p, v) for p, v in cases if v is None]
        print(name, "level swaps, common tag", len(level), *counts(cases, HALF, level))
        print(name, "withheld stereo, remaining n common tag", len(left), *counts(left, HALF))


def main():
    mode, directory, csv, clips = sys.argv[1:]
    directory = Path(directory)
    sources = Sources(Path(csv), Path(clips))
    modules = load_parent(directory, sources)
    if mode == "replay":
        replay(directory, modules)
    elif mode in ("primary", "stress"):
        decisions = stereo(modules)
        panels = link(sources.csv, decisions)
        if mode == "primary":
            primary(panels)
        else:
            stress(panels)
    else:
        raise ValueError("use replay, primary or stress")


if __name__ == "__main__":
    main()
