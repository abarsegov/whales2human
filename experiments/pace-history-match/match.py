"""FL29-02. Match independently within each catalogue row."""
from collections import defaultdict, Counter
import csv
import hashlib
from math import isclose
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple


class Mark(NamedTuple):
    e: str
    row: int
    rec: str
    site: str
    j: int
    d: int
    left: float
    right: float
    clean: int
    A: float
    B: float
    C: float | None
    yflag: str

    @property
    def X(self):
        return self.B-self.A

    @property
    def Y(self):
        assert self.yflag == "ok"
        return self.C-self.B


def read_cache(folder):
    path = folder/"directions.csv"
    with path.open("rb") as fh:
        h = hashlib.file_digest(fh,"sha256").hexdigest()
    assert h==(folder/"verified.sha256").read_text().strip()
    hits = defaultdict(list)
    with path.open(newline="",encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for e,row,rec,site,j,d,l,r,clean,a,b,c,x,y in reader:
            if x=="ok":
                m = Mark(e,int(row),rec,site,int(j),int(d),float(l),float(r),int(clean),
                         float(a),float(b),float(c) if c else None,y)
                hits[m.row].append(m)
    return hits


def choose(target, pool, with_trend):
    # First keep the closest direction in each moved start.
    moves = {}
    for q in pool:
        db = q.B-target.B
        dx = q.X-target.X if with_trend else 0.
        if max(abs(db),abs(dx))>.05:
            continue
        cost = db*db+dx*dx
        key = (cost,q.j,q.d,q)
        if q.j not in moves or key<moves[q.j]:
            moves[q.j] = key
    picks = []
    for _,_,_,q in sorted(moves.values()):
        if all(q.right<=w.left or w.right<=q.left for w in picks):
            picks.append(q)
            if len(picks)==3:
                return tuple(picks)
    return ()


def matched(hits, mode):
    pairs = {}
    for r,marks in hits.items():
        support = [m for m in marks if mode=="before" or m.yflag=="ok"]
        goals = [m for m in support if m.j==0]
        controls = [m for m in support if m.j and m.clean]
        if not goals:
            continue
        picks = [(m,choose(m,controls,mode!="level")) for m in goals]
        if mode!="before" and any(not q for m,q in picks):
            continue
        for m,q in picks:
            if q:
                pairs[m] = q
    return pairs


def byrow(values):
    tab = defaultdict(list)
    for m,x in values.items():
        tab[m.row].append(x)
    return {i:mean(v) for i,v in tab.items()}


def avg(values):
    return mean(byrow(values).values()) if values else float("nan")


def support(title, cases):
    cases = list(cases)
    n = len({m.row for m in cases})
    e = len({m.e for m in cases})
    print(title,"directions starts files encounters",len(cases),n,
          len({m.rec for m in cases}),e,"support", "ok" if n>=27 and e>=8 else "limited")


def summarize(label, pairs):
    support(label,pairs)
    if not pairs:
        return
    for key in ("B","X","Y","outer"):
        def value(m):
            return m.X+m.Y if key=="outer" else getattr(m,key)
        raw = {m:value(m) for m in pairs}
        ref = {m:mean(value(q) for q in picks) for m,picks in pairs.items()}
        delta = {m:raw[m]-ref[m] for m in pairs}
        print(" ",key,"actual control gap mean-absolute-imbalance",
              *(f"{v:+.8f}" for v in (avg(raw),avg(ref),avg(delta),avg({m:abs(x) for m,x in delta.items()}))))


def simple_reference(hits, primary, clean):
    # Match the parent's one vote per supported moved time, including all
    # its usable directions, then one vote per actual start.
    reference = {}
    for r in {m.row for m in primary}:
        moved = defaultdict(list)
        for q in hits[r]:
            if q.j and (not clean or q.clean) and q.yflag=="ok":
                moved[q.j].append(q.Y)
        assert moved
        reference[r] = mean(mean(g) for g in moved.values())
    return {m:m.Y-reference[m.row] for m in primary}


def residuals(pairs):
    return {m:m.Y-mean(q.Y for q in picks) for m,picks in pairs.items()}


def main(cache):
    hits = read_cache(cache)
    actual = [m for v in hits.values() for m in v if not m.j and m.yflag=="ok"]
    support("source",actual)
    assert len(actual)==68 and len({m.row for m in actual})==53
    source = avg(simple_reference(hits,actual,False))
    assert round(source,6)==.040812
    print("source Y contrast",f"{source:+.8f}")
    primary = matched(hits,"primary")
    level = matched(hits,"level")
    summarize("matched B and X",primary)
    if primary:
        ctrl = [q for picks in primary.values() for q in picks]
        print("chosen controls/unique inventory moves",len(ctrl),len({(m.row,m.j) for m in ctrl}))
        same = {m:level[m] for m in primary if m in level}
        paired = {m:primary[m] for m in same}
        summarize("B only on common roster",same)
        print("B and X on common roster",f"{avg(residuals(paired)):+.8f}")
        contrasts = [avg(simple_reference(hits,primary,f)) for f in (False,True)]
        contrasts += [avg(residuals(primary))]
        print("primary starts Y gaps: published clean BX",*(f"{v:+.8f}" for v in contrasts))
        print("at least half attenuation vs positive clean gap",
              contrasts[1]>0 and contrasts[2]<=contrasts[1]/2)
    support("B only available",level)
    print("B only available Y gap",f"{avg(residuals(level)):+.8f}")


if __name__=="__main__":
    main(Path(sys.argv[1]))
