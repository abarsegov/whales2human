"""FL277. Score a full five-mark bracket after re-fitting its anchor."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import io
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import specific as sp
from specific import a, field, p, transfer, w


def sequence(marks, links):
    t = np.array([s for s, _ in marks], dtype=int)
    u = np.array([v for _, v in marks]).reshape(-1, 3)
    assert np.all(np.diff(t) > 0)
    return links.Marks(t, u, None), {s:v for s, v in marks}


def status(seq, local, links, wt, ft, centers):
    left, anchor, right, end = ft
    q, mirror = centers[:2]
    samples = all(k in local for k in ft)
    cone = samples and all(local[k] @ local[anchor] >= links.CONE for k in ft)
    if anchor not in local:
        return (0, 0, 0, 0, 0, 0)
    # The original candidate selector is applied only to this one witness.
    # It searches all possible anchors. Test membership of the original one.
    matches = [v[1] for v in links.candidates(wt, seq, 0) if v[1][1] == anchor]
    linked = ft in matches
    near = sorted(s for s, v in local.items()
                  if left-192 <= s <= end+192 and v @ local[anchor] >= links.CONE)
    predicted = wt[[0, 3, 4]]+anchor-wt[1]
    triples = [[s for s in near if abs(s-x) <= 96] for x in predicted]
    def inside(a0, b0):
        return [s for s in near if a0+2400 <= s <= b0-2400]
    direct = (cone and triples == [[left], [right], [end]]
              and not inside(left, anchor) and not inside(right, end))
    assert linked == direct
    middle = inside(anchor, right)
    one = linked and len(middle) == 1
    return tuple(map(int, [samples, cone, linked, one,
                           one and abs(middle[0]-q) <= 64,
                           one and abs(middle[0]-mirror) <= 64]))


def collect(directory):
    devices = {r["recorder"][-3:]:r for r in csv.DictReader(io.StringIO(p.src(p.GEOMETRY)))
               if r["recorder"] in ("BLE2018-384", "BLE2019-705")}
    m, links = p.imports()
    code = p.src(p.LINKS)
    exec(compile(code[code.index("def interior("):code.index("def link(")],
                 "candidates.py", "exec"), vars(links))
    center = w.fitters(m, links)[1]
    output = []
    seen = {}
    checked = 0
    for name, (meta, gaps) in sorted(transfer.roster().items()):
        raw = a.decode(name, (directory/(name+".clip")).read_bytes())
        unit = meta["target"]
        cal = links.calibration(devices[unit])
        x = raw.T.astype("f4") / np.float32(2**31)
        origin = 0 if unit == "384" else (325-int(meta["delta"]))*16000
        wanted = []
        for gap in gaps:
            # Cover whole p..n span, plus both eligibility windows even
            # if an original outer mark was exactly 96 samples off center.
            left, end = int(gap["p"]), int(gap["n"])
            for t in range(left-192, end+193+128, 128):
                wanted.append(dict(a=left-512, at_q=t))
        orig, short, _, aligned = field.readouts(x, cal, origin, wanted, m, links, center)
        sets = [sequence(h, links) for h in (orig, short, aligned)]
        for gap in gaps:
            centers, interior, disjoint = sp.projections(gap)
            wt = np.array([int(gap[k]) for k in ("wP", "wA", "wM", "wB", "wN")])
            ft = tuple(int(gap[k]) for k in ("p", "a", "b", "n"))
            assert status(*sets[0], links, wt, ft, centers) == (1, 1, 1, 0, 0, 0)
            seq, local = sets[0]
            assert not seq.near(local_index(seq, ft[1]), ft[1]+2400, ft[2]-2400).size
            checked += 1
            if not interior or not disjoint:
                continue
            for t in ft:
                seen[name, t] = (t in sets[1][1], t in sets[2][1])
            scores = [status(*entry, links, wt, ft, centers) for entry in sets[1:]]
            fixed = tuple((sp.hit(short, t, local[ft[1]]), sp.hit(aligned, t, local[ft[1]]))
                          for t in centers)
            assert fixed[0][0] == int(gap["short"])
            output.append((meta["file384"][:8], name, unit, fixed, *scores))
    assert checked == 277 and len(output) == 201
    print("original brackets, disjoint, distinct flank samples, lost short and centered",
          checked, len(output), len(seen), *(sum(not s[i] for s in seen.values()) for i in (0, 1)))
    return output


def local_index(seq, t):
    i = seq.t.searchsorted(t)
    assert seq.t[i] == t
    return i


def average(rows, fun):
    files = defaultdict(list)
    for r in rows:
        files[r[:2]].append(F(fun(r)))
    daily = defaultdict(list)
    for (d, _), values in files.items():
        daily[d].append(mean(values))
    return mean([mean(values) for values in daily.values()])


def score(rows):
    q = average(rows, lambda r:r[5][4]-r[4][4])
    mirror = average(rows, lambda r:r[5][5]-r[4][5])
    return (q, mirror, q-mirror)


def fmt(v):
    return " ".join(f"{float(x*100):.4f}" for x in v)


def report(rows):
    for j, expected in enumerate(((69, 76, 3, 53), (197, 0, 1, 3),
                                  (201, 0, 0, 0), (199, 2, 0, 0))):
        c = Counter(r[3][j] for r in rows)
        assert tuple(c[i, k] for i in (0, 1) for k in (0, 1)) == expected
    check = sp.score([(*r[:3], True, r[3]) for r in rows])
    assert [round(100*float(v), 4) for v in check] == [44.4451,-.2778,0,1.7857,44.7228,43.5522]
    print("fixed results matched")
    print("all four, cone, original link, single middle, by q, by mirror")
    for j, name in enumerate(("short", "centered"), 4):
        print(name, "counts", *map(sum, zip(*(r[j] for r in rows))))
        print(name, "percent", fmt(average(rows, lambda r:r[j][k]) for k in range(6)))
    added = [r for r in rows if r[3][0] == (0, 1)]
    assert len(added) == 76
    fraction = (average(rows, lambda r:r[3][0] == (0, 1) and r[5][4] == 1)
                / average(rows, lambda r:r[3][0] == (0, 1)))
    print("of 76 additions still complete, original weighted share %",
          sum(r[5][4] for r in added), fmt([fraction]))
    print("changes in percentage points q, mirror, q minus mirror")
    full = score(rows)
    print("all", fmt(full))
    parts = []
    for target in ("384", "705"):
        parts.append(score([r for r in rows if r[2] == target]))
        print(target, fmt(parts[-1]))
    for day in sorted({r[0] for r in rows}):
        parts.append(score([r for r in rows if r[0] != day]))
        print("without", day, fmt(parts[-1]))
    print("joint gate", all(full[k] >= F(1, 10) and min(v[k] for v in parts) > 0 for k in (0, 2)))


if __name__ == "__main__":
    assert __debug__
    report(collect(Path(sys.argv[1])))
