"""cddd991b. Same arguments as opposed.py."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opposed as op
import opposed_peaks as pk


def delta(t):
    return (t[2]-t[1])-(t[1]-t[0])


def sign(x):
    return (x > 0)-(x < 0)


def run(src, data, mode):
    with redirect_stdout(StringIO()):
        result = pk.select(src, data, mode)
    return set(result), {k for k, e in result.items() if e.conflict}


def replace_times(data, key, which):
    result = {}
    for name, rows in data.items():
        kept = []
        for c, ts in rows:
            use = ts[0]
            if (name, c.row) == key:
                use = tuple(b if which is None or which == j else a
                            for j, (a, b) in enumerate(zip(ts[0], ts[1])))
            kept.append((c, (use,)))
        result[name] = kept
    return result


def main(parent, roles, audio, pin, root):
    src, wave = op.inputs(parent, roles, audio)
    views = wave["load"](pin, root)
    data, info = pk.measure(views, wave["peak"])
    times = {(name, c.row): t for name, rows in data.items() for c, t in rows}
    assert len(data) == 11 and sum(len(v) for v in data.values()) == 327
    results = [run(src, data, m) for m in range(3)]
    rows, nom = results[0]
    peak = results[1][1]
    edge = results[2][1]
    assert all(r == rows for r, _ in results) and len(rows) == 16
    assert edge == nom and len(nom) == 4 and len(peak) == 2 and peak < nom
    lost = nom-peak
    linked = {(rec, i) for rec, lines in lost for i in lines}
    pairs = [(rec, r) for rec, lines in rows for r in lines[:2]]
    switched = {k for k in pairs if sign(delta(times[k][0])) != sign(delta(times[k][1]))}
    print("P/W uses unique changed", len(pairs), len(set(pairs)), len(switched))
    for m in range(3):
        direct = {k for k in rows if delta(times[k[0], k[1][0]][m])*delta(times[k[0], k[1][1]][m]) < 0}
        assert direct == results[m][1]
    complete = 0
    for key in sorted(switched):
        marks = info[key][:3]
        print("changed opening uses, contrast samples nominal peak edge", pairs.count(key),
              *map(delta, times[key]), "opening marks rail weak", len(marks),
              sum(int(z[2]) for z in marks), sum(int(not z[1]) for z in marks))
        for which in (None, 0, 1, 2):
            cases, opposed = run(src, replace_times(data, key, which), 0)
            direct = replace_times(data, key, which)[key[0]]
            contrast = delta(next(t[0] for c, t in direct if c.row == key[1]))
            exact = cases == rows and opposed == peak
            print("whole" if which is None else f"click {which+1}", "contrast", contrast,
                  "all lost gained", len(cases), len(nom-opposed), len(opposed-nom), "exact", exact)
            complete += int(which is None and exact)
    print("shared train sufficient", len(switched) == complete == 1)
    remove = set()
    for mode in range(3):
        close = []
        for rec, group in data.items():
            for (a, ta), (b, tb) in combinations(group, 2):
                if a.role == b.role:
                    continue
                for u in ta[mode]:
                    for v in tb[mode]:
                        if abs(u-v) <= 120:
                            close.append((abs(u-v), {(rec, a.row), (rec, b.row)}))
                            remove.add(rec)
        print("method", mode, "separation samples, changed train, lost quartet", [
            (gap, bool(s & switched), bool(s & linked)) for gap, s in close])
    keep = {k: v for k, v in data.items() if k not in remove}
    print("remove clips", len(remove))
    filtered = [run(src, keep, mode) for mode in range(3)]
    for m, (all_cases, opp) in enumerate(filtered):
        assert all_cases == {k for k in rows if k[0] in keep}
        print("retained method all opposed", m, len(all_cases), len(opp))
    print("same losses after exclusion", filtered[0][1]-filtered[1][1] == lost)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
