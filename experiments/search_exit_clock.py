"""06bfb1d3. Run with coda_1120.py and Supplement_data.csv. Aggregate output only."""
import csv
import math
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple


PIN = "8a34d1bca7e9dff69062bb4b5865230c51efff2d1cb7b096619a7f02999e2986"
GRID = 15000
S = 1000
EXIT = ("direct", "other", "continue")


class Warning(NamedTuple):
    tag: str
    grid: int
    standard: int
    earlier: int
    a: object
    b: object
    buzz: int | None
    stop: int

    @property
    def identity(self):
        return self.tag, self.b.row

    def outcome(self, issue):
        if issue > self.stop:
            return "outside"
        if self.b.end <= issue:
            return "early"
        if issue+91000 > self.stop:
            return "censored"
        if self.b.end > issue+90000:
            return "continue"
        return "direct" if self.buzz is not None else "other"


def load(code, file):
    if sha256(code.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected parent")
    sys.path.insert(0, str(code.resolve().parent))
    import coda_1120 as src
    assert Path(src.__file__).resolve() == code.resolve()
    tracks = src.read(file)
    xyz = {}
    with file.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            tag = row["ind"].removeprefix("sw17_")
            if tag not in tracks:
                continue
            key = int(row[""])
            assert key not in xyz
            try:
                u = math.radians(float(row["Lat_whale"]))
                v = math.radians(float(row["Lon_whale"]))
                r = 6371000-float(row["depth_first"])
                xyz[key] = r*math.cos(u)*math.cos(v), r*math.cos(u)*math.sin(v), r*math.sin(u)
            except ValueError:
                xyz[key] = (math.nan,)*3
    return src, tracks, xyz


def warnings(src, tracks, day, shift):
    start, stop, _, delay = (S*k for k in src.SCHEDULE[day])
    for a, b in [(day+"a", day+"b"), (day+"b", day+"a")]:
        def corrected(tag):
            d = S*shift if tag.endswith("b") else 0
            return [m._replace(start=m.start+d, end=m.end+d) for m in tracks[tag]]
        A, B = corrected(a), corrected(b)
        # Each A end belongs to one half-open grid lookahead (s, s+15].
        for donor in A:
            if donor.label != "RC" or donor.start < start:
                continue
            s = ((donor.end-1)//GRID)*GRID
            if s < start or s+GRID > stop or donor.start+5000 > s:
                continue
            assert s < donor.end <= s+GRID
            matched = [i for i, v in enumerate(B) if v.label == "RC" and start <= v.start
                       and v.start+5000 <= s < v.end]
            assert len(matched) <= 1
            if not matched:
                continue
            i = matched[0]
            recipient = B[i]
            if not all(math.isfinite(z) for v in (donor, recipient) for z in (v.depth, v.pitch)):
                continue
            buzz = None
            if i+1 < len(B) and B[i+1].label == "BUZZ" and B[i+1].start-recipient.end <= S:
                buzz = B[i+1].start
            early, standard = donor.end+delay, s+GRID+delay
            assert 0 <= standard-early < GRID
            yield Warning(b, s, standard, early, donor, recipient, buzz, stop)


def possible(w, at, xyz):
    elapsed = (at-w.a.end)/S+2
    r = math.dist(xyz[w.a.row], xyz[w.b.row])
    if not math.isfinite(r):
        return True
    movement = ((w.a.end-w.a.start)+(at-w.b.start))/S+4
    return elapsed >= 0 and r <= 1600*elapsed+2000+10*movement


def count(ws):
    return len(ws), len({w.identity for w in ws})


def show(label, values):
    print(label, *count(values))


def audit_early(ws, xyz):
    early = [w for w in ws if w.outcome(w.standard) == "early"]
    show("early", early)
    print("early complete one-second checks", sum(w.b.end+S <= w.stop for w in early))
    assert all(w.b.end+S <= w.stop for w in early)
    parts = {
        "B ends first or tied": [w for w in early if w.b.end <= w.a.end],
        "during delay": [w for w in early if w.a.end < w.b.end <= w.earlier],
        "grid wait only": [w for w in early if w.earlier < w.b.end],
    }
    assert sum(map(len, parts.values())) == len(early)
    print("stage n unique, direct n unique, possible by B end n unique, by buzz n unique")
    for label, cases in list(parts.items())+[("all early", early)]:
        direct = [w for w in cases if w.buzz is not None]
        print(label, *count(cases), *count(direct),
              *count([w for w in direct if possible(w, w.b.end, xyz)]),
              *count([w for w in direct if possible(w, w.buzz, xyz)]))
    show("all early possible by B end", [w for w in early if possible(w, w.b.end, xyz)])
    print("missing geometry", sum(not math.isfinite(math.dist(xyz[w.a.row], xyz[w.b.row])) for w in ws))
    for mode in ("standard", "earlier"):
        keep = [w for w in ws if w.outcome(getattr(w, mode)) in EXIT]
        dire = [w for w in keep if w.outcome(getattr(w, mode)) == "direct"]
        print(mode, "kept possible at decision, direct possible at decision, end, buzz",
              *count([w for w in keep if possible(w, getattr(w, mode), xyz)]),
              *count([w for w in dire if possible(w, getattr(w, mode), xyz)]),
              *count([w for w in dire if possible(w, w.b.end, xyz)]),
              *count([w for w in dire if possible(w, w.buzz, xyz)]))


def check(day, shift, src, tracks, xyz):
    ws = list(warnings(src, tracks, day, shift))
    reference = src.collect(tracks, day, shift, 0)
    parent = [(r.b, r.s, r.t, r.arow, r.brow, r.event) for r in reference if r.cue]
    ours = [(w.tag, w.grid, w.standard, w.a.row, w.b.row, w.outcome(w.standard))
            for w in ws if w.outcome(w.standard) in EXIT]
    assert sorted(parent) == sorted(ours)
    stages = Counter((w.outcome(w.standard), w.outcome(w.earlier)) for w in ws)
    print("pair shift initial warning n distinct", day, shift, *count(ws))
    print("transition", dict(sorted(stages.items())))
    unique = []
    for mode in ("standard", "earlier"):
        all_ok = [w for w in ws if w.outcome(getattr(w, mode)) in EXIT]
        direct = [w for w in ws if w.outcome(getattr(w, mode)) == "direct"]
        other = [w for w in ws if w.outcome(getattr(w, mode)) == "other"]
        print(mode, "kept, direct, other pairs of n and unique", *count(all_ok), *count(direct), *count(other))
        unique.append({w.identity for w in direct})
        if not shift:
            for tag in sorted({w.tag for w in ws}):
                print(mode, tag, "kept, direct", *count([w for w in all_ok if w.tag == tag]),
                      *count([w for w in direct if w.tag == tag]))
    print("distinct direct gained lost", len(unique[1]-unique[0]), len(unique[0]-unique[1]))
    if not shift:
        expected = (235, 105, 128, 12) if day == "182" else (350, 280, 69, 2)
        assert (len(ws), sum(w.outcome(w.standard) == "early" for w in ws),
                len(parent), len(unique[0])) == expected
        audit_early(ws, xyz)
    return len(unique[1])


def main(code, file):
    src, tracks, xyz = load(code, file)
    results = [check(d, h, src, tracks, xyz) for d in ("182", "186") for h in (0, -2, 2)]
    print("distinct per pair 0 -2 +2", *results, "all at least five", min(results) >= 5)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
