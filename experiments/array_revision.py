"""b8c10a69. python -I array_revision.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data"""
from contextlib import redirect_stdout
from hashlib import sha256
import importlib.util
import inspect
from io import StringIO
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import array_middle as am
import array_beat as ab
import array_rival as ar

SHA = "55e4ba667b3152a8942836d297531bbfff9ee524f5b56d08027188aac4defd7c"
FS = 48000


def corrected(path, old):
    assert sha256(path.read_bytes()).hexdigest() == SHA
    spec = importlib.util.spec_from_file_location("fixed", path)
    new = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(new)
    for name in ("read", "pulse", "clicks", "one"):
        assert inspect.getsource(getattr(old, name)) == inspect.getsource(getattr(new, name))
    assert (new.SAME, new.HOLD, new.LATE) == (.6, 25, 1080)
    return new


def latest(v, rows):
    paths, live = {}, {}
    for i, x in enumerate(rows):
        if min(abs(x[v.R4]), abs(x[v.R5])) < .7 or max(abs(x[v.D4]), abs(x[v.D5])) >= 18:
            continue
        q = x[[v.D4, v.D5]]
        # Maintain recency order directly. Include chains too short for the retrospective summary.
        assigned = False
        for k in reversed(live):
            if x[v.T]-rows[paths[k][-1], v.T] > 25:
                break
            if np.all(abs(live[k]-q) < .6):
                live[k] = .6*live.pop(k)+.4*q
                paths[k].append(i)
                assigned = True
                break
        if not assigned:
            k = len(paths)
            live[k] = q
            paths[k] = [i]
    ref = v.sources(rows)
    real = {tuple(rows[p, v.T]) for p in paths.values() if len(p) >= 25}
    assert len(ref) == len(real) and real == {tuple(c[:, v.T]) for c in ref}
    keep = [c for c in ref if np.median(c[:, v.D5]) > -10]
    check = v.skipped(rows, keep)
    assert check == (31, 791)
    print("upstream retained tracks, middle, total", len(keep), *check)
    return paths


def score(v, rows, time, paths, original):
    with redirect_stdout(StringIO()) as forecast:
        kept = ab.decisions(v, rows, paths, return_keys=True)
        ab.evaluate(list(kept.values()))
    who = {i: k for k, path in paths.items() for i in path}
    with redirect_stdout(StringIO()) as middle:
        cases = am.rebuild(v, rows, time, paths)
        am.audit(v, rows, time, who, cases)
    assert {r["prior"][-1]: (r["f"], r["calm"], r["far"], r["hit"], r["p"]) for r in cases} == {
        i: (f, calm, cue[0] == "far", hit, p) for i, (f, calm, cue, _, hit, p) in kept.items() if f > 4}
    for tag, buf in (("beat", forecast), ("middle", middle)):
        if original:
            assert (HERE / f"array-{tag}-output.txt").read_text().splitlines() == buf.getvalue().splitlines()
    return {(r["f"], time[r["prior"][-1]]): r for r in cases}, forecast.getvalue(), middle.getvalue()


def periods(a, keys):
    if not keys:
        return "undefined"
    return round(float(np.median([a[k]["p"] for k in keys]))/FS, 6)


def main(orig, changed, fixed, data):
    old, rows = ar.inputs(orig, changed, data)
    new = corrected(fixed, old)
    time = np.rint(rows[:, old.T]*FS).astype(np.int64)
    a, _, _ = score(old, rows, time, ar.replay(old, rows)[0], True)
    print("75139fd1 reproduced both archived outputs")
    b, forecast, middle = score(new, rows, time, latest(new, rows), False)
    shared = a.keys() & b.keys()
    print("old revised shared", len(a), len(b), len(shared))
    print("file old revised shared")
    for j in range(5, 19):
        print(j, *(sum(f == j for f, _ in coll) for coll in (a, b, shared)))
    print("median period (s) old revised", periods(a, a), periods(b, b))
    print("common medians", periods(a, shared), periods(b, shared))
    if shared:
        print("shared same history, period, hit", sum(a[k]["prior"] == b[k]["prior"] for k in shared),
              sum(a[k]["p"] == b[k]["p"] for k in shared), sum(a[k]["hit"] == b[k]["hit"] for k in shared))
    print("c9d61f81a")
    print(forecast + middle, end="")
    if b:
        n = sum(r["counts"][1] >= 3 for r in b.values())
        print("repeated middle <10%", n, len(b), 10*n < len(b))
    else:
        print("no histories for repeated middle check")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
