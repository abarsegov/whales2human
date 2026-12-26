"""Mediterranean catalogue check. Use the unedited source files named in med-pairs.md."""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import csv
import datetime
import math
from pathlib import Path
import random
import sys

PINS = {
    "S28M": "6e8ddf2e64ec3082e7075de11d49690a6c6d62af62cdb3d1e6dac6ecd94437b7",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S19": "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
}


def read(folder, key):
    path = folder/(key+".csv")
    assert sha256(path.read_bytes()).hexdigest() == PINS[key]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def intervals(row):
    return tuple(Decimal(row["ICI"+str(i)]) for i in range(1, int(row["nclicks"])))


def key(row):
    return (row["loc"], day(row), row["file"])


def day(row):
    return datetime.date(*(int(row[k]) for k in ("year","month","day")))


def numbers(rows):
    out = {int(r["codanum"]):r for r in rows}
    assert len(rows) == len(out)
    return out


def compare(raw, analysed, earlier):
    a, b = numbers(raw), numbers(analysed)
    early = numbers([r for r in earlier if r["recloc"] == "BAL"])
    print("unique keys raw analysed old-BAL", len(a),len(b),len(early))
    print("region counts", sorted(Counter(r["loc"] for r in raw).items()))
    print("date and file groups", len({day(r) for r in raw}),len({key(r) for r in raw}))
    for name, panel in [("analysed", b),("old-BAL",early)]:
        shared = sorted(a.keys() & panel.keys())
        print(name,"shared, unmatched in panel",len(shared),len(panel)-len(shared))
        left = [a[i] for i in shared]
        right = [panel[i] for i in shared]
        print(name,"region, nclicks, ordered gaps identical",
              sum(x["loc"]==y.get("loc",y.get("recloc")) for x,y in zip(left,right)),
              sum(x["nclicks"]==y["nclicks"] for x,y in zip(left,right)),
              sum(intervals(x)==intervals(y) for x,y in zip(left,right)))
        if name == "analysed":
            print(name,"same date+file+region",sum(key(x)==key(y) for x,y in zip(left,right)))
        for fmt in ("%m/%d/%Y","%d/%m/%Y"):
            hits = parsed = 0
            for x,y in zip(left,right):
                try:
                    t = datetime.datetime.strptime(y["date"],fmt).date()
                except ValueError:
                    continue
                parsed += 1
                hits += t==day(x)
            print(name,fmt,"date parses / matches",parsed,hits)
        dist = [max(abs(c-d) for c,d in zip(intervals(x),intervals(y)))
                for x,y in zip(left,right) if x["nclicks"] == y["nclicks"]]
        print(name, "within 0.2 ms, within 0.5 ms, within 1 ms",
              *(sum(d<=Decimal(lim) for d in dist) for lim in ("0.0002","0.0005","0.001")))

TIGHT = Decimal("0.0002")
WIDE = Decimal("0.010")
UNRESOLVED = {(268,277),(5871,5919),(1039,1040)}


def separate(x, y):
    return max(abs(l-r) for l,r in zip(x,y))


def lock(graph):
    used = set()
    kept = []
    for gap, i, j in sorted(graph):
        if gap <= TIGHT and i not in used and j not in used:
            kept.append((i,j))
            used.update((i,j))
    return kept


class Group:
    def __init__(self, name, rows):
        self.name = name
        rows = sorted(rows,key=lambda r:int(r["codanum"]))
        self.ids = [int(r["codanum"]) for r in rows]
        self.gaps = [intervals(r) for r in rows]
        self.edges = []
        for i,j in combinations(range(len(rows)), 2):
            x,y = self.gaps[i],self.gaps[j]
            if len(x) == len(y):
                d = separate(x,y)
                if d <= WIDE:
                    self.edges.append((d,i,j))
        self.anchors = lock(self.edges)
        self.busy = {i for pair in self.anchors for i in pair}
        self.free = [(d,i,j) for d,i,j in self.edges if i not in self.busy and j not in self.busy]

    def pair(self,p):
        return tuple(self.ids[k] for k in p)

    def extend(self, anchors=None, *, file_min=3, steps=2, equal=False, recursive=True,
               sign=0, reverse_ties=False, pos=None):
        # Occupied rows stay unavailable even if their anchor is withheld.
        start = self.anchors if anchors is None else anchors
        if len(start) < file_min:
            return []
        seed = set(start)
        blocked = set(self.busy)
        if pos is None:
            options = self.free
        else:
            options = [(d,min(pos[i],pos[j]),max(pos[i],pos[j])) for d,i,j in self.free]
        moves = [(a*s,b*s) for a in range(1,steps+1) for b in range(1,steps+1)
                 for s in (-1,1) if (not equal or a==b) and (not sign or s==sign)]
        options = sorted(options,key=(lambda p:(p[0],-p[1],-p[2])) if reverse_ties else None)
        out = []
        while True:
            for _,i,j in options:
                if i in blocked or j in blocked:
                    continue
                if any((i-a,j-b) in seed for a,b in moves):
                    out.append((i,j))
                    blocked.update((i,j))
                    if recursive:
                        seed.add((i,j))
                    break
            else:
                return out


def groups(raw):
    by = defaultdict(list)
    for r in raw:
        by[key(r)].append(r)
    return [Group(k,by[k]) for k in sorted(by)]


def cross(raw):
    by = defaultdict(list)
    for r in raw:
        by[r["loc"],day(r),int(r["nclicks"])].append((r["file"],intervals(r)))
    total = hits = 0
    for block in by.values():
        for (f,x),(g,y) in combinations(block,2):
            if f == g:
                continue
            total += 1
            hits += separate(x,y) <= TIGHT
    print("same region/day/count, different file, pairs and tight",total,hits)


def reconstruct(gs):
    return {(a,b,kind) for g in gs for kind, links in
            (("sure",g.anchors),("place",g.extend())) for a,b in map(g.pair,links)}


def as_id(row):
    code = row["codanum"].strip()
    return int(code) if code.isdecimal() else None


def recount(gs,raw,analysed,earlier):
    links = reconstruct(gs)
    print("tight candidates, exact, kinds",sum(d<=TIGHT for g in gs for d,_,_ in g.edges),
          sum(d==0 for g in gs for d,_,_ in g.edges),sorted(Counter(t for i,j,t in links).items()))
    print("dates and file groups with anchors",len({g.name[1] for g in gs if g.anchors}),
          sum(bool(g.anchors) for g in gs))
    for g in gs:
        if g.anchors:
            print("group by first matched id, size, tight, place, other free edges up to 10ms",
                  min(i for i,_ in map(g.pair,g.anchors)),len(g.ids),len(g.anchors),
                  len(g.extend()),len(g.free)-len(g.extend()))
    cross(raw)
    print("pair list digest",sha256("".join(f"{i},{j},{k}\n" for i,j,k in sorted(links)).encode()).hexdigest())
    hi = {j for i,j,t in links}
    print("after excluding the higher member of all matches")
    cross([r for r in raw if int(r["codanum"]) not in hi])
    old = {int(r["codanum"]) for r in earlier if r["recloc"]=="BAL"}
    for name,table in (("S28M",raw),("S782M",analysed),("S19",earlier)):
        remove = [r for r in table if as_id(r) in hi and
                  (name!="S19" or r["recloc"]=="BAL")]
        print(name,"rows, remove, retain",len(table),len(remove),len(table)-len(remove))
    for label,ids in [("25 scoped numbers",hi & old),("all proposed numbers",hi)]:
        other = [r for r in earlier if r["recloc"]!="BAL" and as_id(r) in ids]
        print(label,"non-BAL losses",len(other),len({r["recloc"] for r in other}))


def compare_list(gs, folder):
    matches = reconstruct(gs)
    with (folder/"repeats.csv").open(encoding="utf-8-sig",newline="") as f:
        reader = list(csv.DictReader(f))
    expected = {(int(r["first"]),int(r["second"]),r["kind"]) for r in reader}
    print("posted rows, matches, missing, extra",len(reader),len(expected & matches),
          sorted(expected-matches),sorted(matches-expected))
    assert len(reader)==len(expected) and expected == matches

def shuffle(gs):
    groups = [g for g in gs if len(g.anchors)>=3]
    n = 10000
    for width,seed in [(None,3340),(12,3341)]:
        rng = random.Random(seed)
        total = [0]*n
        observed = 0
        def show(name, count, v):
            high = sum(z>=count for z in v)
            print(width or "file",name,"observed / mean / q95 / at-least / plus-one",count,
                  f"{sum(v)/n:.5f}",sorted(v)[math.ceil(.95*n)-1],high,
                  f"{(high+1)/(n+1):.6f}", "hist", sorted(Counter(v).items()))
        for g in groups:
            strata = defaultdict(list)
            for j, x in enumerate(g.gaps):
                if j not in g.busy:
                    strata[len(x), j//width if width else 0].append(j)
            dist = []
            for k in range(n):
                destination = list(range(len(g.ids)))
                for idx in strata.values():
                    dest = idx.copy()
                    rng.shuffle(dest)
                    for i,j in zip(idx,dest):
                        destination[i] = j
                # Precomputed distances follow the whole coda to its destination.
                if k == 0:
                    assert sorted(destination) == list(range(len(g.ids)))
                    assert all(destination[i]==i for i in g.busy)
                value = len(g.extend(pos=destination))
                total[k] += value
                dist.append(value)
            current = len(g.extend())
            observed += current
            show(min(g.ids),current,dist)
        show("all",observed,total)

def audit(gs):
    def status(pairs):
        return sorted(set(pairs)&UNRESOLVED)
    def expand(**rules):
        return {g.pair(p) for g in gs for p in g.extend(**rules)}
    original = expand()
    print("loose originals", sorted(original))
    for label,opts in (("no-recursion",dict(recursive=False)),("single",dict(steps=1)),
                       ("same-step",dict(equal=True)),("minimum-one",dict(file_min=1)),
                       ("forward",dict(sign=1)),("backward",dict(sign=-1)),
                       ("reverse-tie",dict(reverse_ties=True))):
        test = expand(**opts)
        print(label, "kept lost added",len(original&test),len(original-test),len(test-original),
              "lost",sorted(original-test),"added",sorted(test-original),"suspects",status(test))
    for g in gs:
        if not g.anchors:
            continue
        full = set(g.extend())
        cases = Counter()
        for p in g.anchors:
            revised = set(g.extend(anchors=[q for q in g.anchors if q!=p]))
            cases[len(full-revised),len(revised-full)] += 1
        print("group",min(g.ids),"anchors",len(g.anchors),"[(losses,additions),count]",sorted(cases.items()))
    for g in gs:
        for _,i,j in g.edges:
            if g.pair((i,j)) in UNRESOLVED:
                print("suspect",g.pair((i,j)),"both free",i not in g.busy and j not in g.busy,
                      "file anchors",len(g.anchors))

def links(gs):
    pairs = reconstruct(gs)
    rep = {b:a for a,b,_ in pairs}
    targets = {"raw":set(), "higher":set(rep), "lower":set(rep.values()),
               "both":set(rep)|set(rep.values()),
               "higher-tight":{b for a,b,k in pairs if k=="sure"}}
    # IDs are global, but construct windows inside each original file-day.
    seq = {k:[[i for i in g.ids if i not in drop] for g in gs] for k,drop in targets.items()}
    values = {i:q for g in gs for i,q in zip(g.ids,g.gaps)}
    def all_runs(sequences,n):
        return {tuple(s[i:i+n]) for s in sequences for i in range(len(s)-n+1)}
    def canon(runs):
        return {tuple(rep.get(i,i) for i in r) for r in runs}
    for length in (2,3):
        original = all_runs(seq["raw"],length)
        for name, series in seq.items():
            after = all_runs(series,length)
            counts = Counter(tuple(values[i] for i in r) for r in after)
            print("windows",length,name,"total, lost, created, exact repeats beyond first",
                  len(after),len(original-after),len(after-original),len(after)-len(counts))
        def contrast(seqs):
            high, low = (canon(all_runs(seqs[k],length)) for k in ("higher","lower"))
            return len(high-low), len(low-high)
        print("mapped only higher-drop / only lower-drop",length,*contrast(seq))
        for j,g in enumerate(gs):
            high,low = contrast({k:[s[j]] for k,s in seq.items()})
            if high or low:
                print("group with minimum ID",min(g.ids),"size",length,high,low)

def run(action,folder,raw,analysed,earlier):
    gs = groups(raw)
    if action == "derive":
        recount(gs,raw,analysed,earlier)
    elif action == "compare":
        compare_list(gs,folder)
    elif action == "shuffle":
        shuffle(gs)
    elif action == "audit":
        audit(gs)
    elif action == "links":
        links(gs)
    else:
        raise ValueError(action)

if __name__ == "__main__":
    action = sys.argv[1]
    folder = Path(sys.argv[2])
    raw, analysed, earlier = (read(folder, name) for name in PINS)
    if action == "tables":
        compare(raw, analysed, earlier)
    else:
        run(action, folder, raw, analysed, earlier)
