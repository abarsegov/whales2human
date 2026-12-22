"""Availability on the complete grid of two previously analyzed files."""
from collections import Counter
from math import ceil
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace_prefix as q


def relaxed(mod, tracks, rows):
    seen = set()
    for b in tracks:
        marks = b["t_emit"]
        if len(marks) < 12:
            continue
        start = max(20, 10*ceil(float(marks[0])/10)+20)
        for t in range(start, 581, 10):
            f = q.features(mod, tracks, b, t)
            if f is not None and f[3] is not None:
                seen.add((t, f[0]["src"], b["src"]))
    actual = {(r["t0"], r["a_src"], r["b_src"]) for r in rows}
    assert len(actual) == len(rows) and actual <= seen
    ends = {b["src"]: b["t_emit"][-1] for b in tracks}
    assert actual == {z for z in seen if ends[z[2]] >= z[0]+20}
    print("continuation original relaxed extra", len(rows), len(seen), len(seen-actual))


def strict(mod, ref, rowsrc, tracks, cap, cor):
    t = ref["t0"]
    a, b = [q.link(rowsrc[ref[k]], tracks, t, cap, cor) for k in ("a_src", "b_src")]
    if len(a) != 1 or len(b) != 1 or a[0] is b[0]:
        return 0, 0
    f = q.features(mod, tracks, b[0], t)
    if f is None or f[0] is not a[0]:
        return 0, 0
    x = [ref[k] for k in ("da", "db_prev", "log_ici_b", "iqr_b")]
    same = abs(f[1]-ref["d_ab"]) <= 1 and np.max(abs(f[2]-x)) <= 1e-6
    return int(same), int(same and f[3] is not None and abs(f[3]-ref["y"]) <= 1e-6)


def any_history(mod, tracks, t):
    return int(any(q.features(mod, tracks, b, t) is not None for b in tracks))


def summarize(path):
    ordered = sorted(path)
    first = next((d for d in ordered if path[d]), None)
    lost = sum(path[a] and not path[b] for a, b in zip(ordered, ordered[1:]))
    stable = next((d for d in ordered if all(path[h] for h in ordered if h >= d)), None)
    return first, stable, lost


def analyze(mod, solver, root, name, cor):
    print(name, flush=True)
    clicks = mod.detect_clicks_7ch(root/name)
    full = mod.localize_whales(clicks, cor, solver)
    rows, _ = mod.extract_windows_from_whales(full, name[:10], name)
    assert len(rows) == 6
    src = {w["src"]: w for w in full}
    assert len(src) == len(full)
    relaxed(mod, full, rows)
    times = sorted({r["t0"] for r in rows})
    print("issue multiplicity", sorted(Counter(r["t0"] for r in rows).items()), flush=True)
    paths = [{} for _ in rows]
    count = {d: Counter() for d in (0, 20, 40, 60, 120)}
    for cap in range(min(times), 601, 10):
        tracks = mod.localize_whales([z[z < cap] for z in clicks], cor, solver)
        score, _ = mod.extract_windows_from_whales(tracks, name[:10], name)
        scored = {s["t0"] for s in score}
        if cap == 600:
            assert scored == set(times)
        for t in times:
            d = cap-t
            if d not in count or cap == 600:
                continue
            any_pair = any_history(mod, tracks, t)
            count[d].update(times=1, any_pair=any_pair, any_score=int(t in scored),
                            fixed_any=any_history(mod, q.fixed(full, cap, cor), t))
            if d == 40:
                print("no matching +40", t, len(tracks), any_pair, int(t in scored))
        for r, path in zip(rows, paths):
            d = cap-r["t0"]
            if d < 0:
                continue
            same, y = strict(mod, r, src, tracks, cap, cor)
            path[d] = same
            if d in count and cap < 600:
                count[d].update(rows=1, strict=same, outcome_too=y)
            if cap == 600 and (not same or not y):
                print("endpoint mismatch", r["t0"], r["a_src"], r["b_src"], same, y)
    for d, val in count.items():
        print("pad", d, dict(val))
    for r, path in zip(rows, paths):
        print("issue first sustained losses end", r["t0"], *summarize(path), max(path))
    print("done", name, flush=True)


def main(script, root):
    assert summarize({0: 0, 10: 1, 20: 0, 30: 1, 40: 1}) == (10, 30, 1)
    assert summarize({0: 0, 10: 0}) == (None, None, 0)
    mod, solver, dates = q.read_inputs(script, root)
    for name, cor in dates.items():
        analyze(mod, solver, root, name, cor)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
