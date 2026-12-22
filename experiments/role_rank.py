"""Audit #1389. Run with dialogue CSV and the directory of May workbooks."""
from collections import defaultdict, Counter
from typing import NamedTuple
from itertools import combinations, pairwise
from pathlib import Path
from statistics import mean,median
import csv
import hashlib
import sys

import xlrd

TOL = 2000000
KNOWN = {"S01":{"061":(34,25,21,23),"078":(6,6,3,3),"085":(10,10,7,7.5),
         "090":(1,0,0,0),"091":(1,1,0,0),"097":(2,1.5,.5,1.5),
         "100":(2,2,2,2),"115":(1,1,0,1),"133":(5,4,3,4),"134":(1,0,0,0)},
         "S04":{"140":(3,2,2,2),"143":(2,2,2,2)}}


class Mark(NamedTuple):
    file: str
    number: int
    t: int
    role: str
    gaps: tuple

    @property
    def size(self):
        return len(self.gaps)

    @property
    def length(self):
        return sum(self.gaps)

    @property
    def valid(self):
        return bool(self.role and self.size>0 and min(self.gaps)>0)


def ns(t):
    return round(1e9*float(t))


def read(csvpath,folder):
    files = {"S01":defaultdict(list),"S04":defaultdict(list)}
    lines = Path(__file__).with_name("role-rank.sha256").read_text().splitlines()
    assert len(lines)==28
    for line in lines:
        digest,name = line.split()
        source = name[:3]
        p = csvpath if source=="S01" else folder/Path(name).name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
        if source=="S01":
            with p.open(encoding="utf-8-sig",newline="") as f:
                for r,row in enumerate(csv.DictReader(f),2):
                    gaps = tuple(ns(row[f"ICI{k}"]) for k in range(1,int(row["nClicks"])))
                    who = row["REC"]
                    files[source][who].append(Mark(who,r,ns(row["TsTo"]),row["Whale"],gaps))
        else:
            book = xlrd.open_workbook(str(p))
            sheet = book.sheet_by_index(0)
            for j in range(1,sheet.nrows):
                row = sheet.row_values(j)
                ts = [ns(t) for t in row[4:] if t!=""]
                if len(ts)>1:
                    files[source][p.stem].append(Mark(p.stem,j+1,ts[0],str(row[1]),
                                                      tuple(b-a for a,b in pairwise(ts))))
    for source in files.values():
        for seq in source.values():
            seq.sort(key=lambda m:m.t)
    return files


def segment(files):
    by_size = defaultdict(list)
    for seq in files.values():
        for m in seq:
            by_size[m.file[:5],m.size].append(m)
    bad = set()
    for group in by_size.values():
        for a,b in combinations(group,2):
            if a.file[:6]!=b.file[:6] and all(abs(i-j)<=TOL for i,j in zip(a.gaps,b.gaps)):
                bad.update((a,b))
    runs = []
    for seq in files.values():
        cut = [-1]+[j for j,m in enumerate(seq) if m in bad]+[len(seq)]
        runs.extend(seq[a+1:b] for a,b in pairwise(cut) if b>a+1)
    return len(bad),runs


def sign(delta):
    return (delta>TOL)-(delta< -TOL)


class Forecast(NamedTuple):
    day: str
    origin: tuple
    phase: int
    full: bool
    rank: int
    typical: int | None
    latest: int | None
    target: int | None


def opening(seq,i):
    a,b = seq[i:i+2]
    if not (a.valid and b.valid and a.role!=b.role and a.size==b.size):
        return None
    rank = sign(a.length-b.length)
    future = seq[i+2:i+6]
    if not rank or (future and future[0].t<=max(a.t+a.length,b.t+b.length)):
        return None
    h = defaultdict(list)
    for r in seq[:i]:
        if r.valid and r.size==a.size and r.t+r.length<=a.t:
            h[r.role].append(r.length)
    x,y = h[a.role],h[b.role]
    typical = latest = None
    if x and y:
        typical = sign(median(x)-median(y))
        latest = sign(x[-1]-y[-1])
    seen = {}
    for r in future:
        seen.setdefault(r.role,r)
    c,d = seen.get(a.role),seen.get(b.role)
    target = sign(c.length-d.length) if c and d and c.valid and d.valid else None
    return Forecast(a.file[2:5],(a.file,a.number,b.number),i%6,len(future)==4,
                    rank,typical,latest,target)


def pool(runs):
    return [r for seq in runs for i in range(len(seq)-1) if (r:=opening(seq,i)) is not None]


def direct_blocks(runs,offset):
    # Enumerate disjoint complete groups separately, including prior history.
    ret = {}
    for seq in runs:
        for i in range(offset,len(seq)-5,6):
            a,b,*rest = seq[i:i+6]
            if not a.valid or not b.valid or a.size!=b.size or a.role==b.role:
                continue
            if a.t+a.length>=rest[0].t or b.t+b.length>=rest[0].t or abs(a.length-b.length)<=TOL:
                continue
            answers = []
            for role in [a.role,b.role]:
                nxt = next((r for r in rest if r.role==role),None)
                answers.append(nxt.length if nxt and nxt.valid else None)
            h = [[r.length for r in seq[:i] if r.role==v and r.size==a.size and r.valid
                  and a.t-r.t>=r.length] for v in (a.role,b.role)]
            ret[a.file,a.number,b.number] = (
                1 if a.length>b.length else -1,
                sign(median(h[0])-median(h[1])) if all(h) else None,
                sign(h[0][-1]-h[1][-1]) if all(h) else None,
                sign(answers[0]-answers[1]) if None not in answers else None)
    return ret

def point(pred,y):
    return .5 if 0 in (pred,y) else float(pred==y)


def compare(r,y):
    a = point(r.rank,y)
    return (a,a-.5,a-point(r.typical,y),a-point(r.latest,y))


def byday(rows,fn):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r.day].append(fn(r))
    return {d:tuple(mean(v) for v in zip(*s)) for d,s in grouped.items()}


def means(days):
    return tuple(mean(v) for v in zip(*days.values()))


def numbers(v):
    return " ".join(f"{x:.6f}" for x in v)


def known(source,files):
    disputed,runs = segment(files)
    clean = pool(runs)
    base = [r for r in clean if r.full and r.phase==0 and r.target is not None]
    support = [r for r in base if r.latest is not None]
    k = disputed,sum(len(s)//6 for s in runs),len(base),len(support)
    assert k=={"S01":(696,424,84,63),"S04":(6,113,7,5)}[source],k
    tab = defaultdict(list)
    for r in support:
        tab[r.day].append([point(p,r.target) for p in (r.rank,r.typical,r.latest)])
    check = {d:(len(v),*map(sum,zip(*v))) for d,v in tab.items()}
    assert check==KNOWN[source],check
    print(source,"published date totals match. Disputed, complete, scored, matched",*k)
    return runs,clean


def assess(source,runs,clean,raw):
    print(source,"phase, matched scored, dates, rank, gain vs half, vs median, vs last, supported")
    def scored(r):
        return compare(r,r.target)
    def complete(r):
        return r.target is not None and r.latest is not None and r.full
    for i in range(6):
        checks = direct_blocks(runs,i)
        assert checks=={r.origin:r[4:] for r in clean if r.full and r.phase==i}
        sub = [r for r in clean if complete(r) and r.phase==i]
        days = byday(sub,scored)
        print(i,len(sub),len(days),numbers(means(days)),len(days)>=2 and len(sub)>=10)
    sub = [r for r in clean if complete(r)]
    days = byday(sub,scored)
    print("all full",len(sub),len(days),numbers(means(days)))
    omitted = [means({k:v for k,v in days.items() if k!=d}) for d in days]
    print("drop one date, min",numbers(map(min,zip(*omitted))))
    print("drop one date, max",numbers(map(max,zip(*omitted))))

    def bounds(r):
        if r.target is not None:
            return scored(r)*2
        cols = list(zip(*(compare(r,y) for y in (-1,0,1))))
        return tuple(map(min,cols))+tuple(map(max,cols))
    for name,rows in (("segmented",clean),("whole file",raw)):
        matched = [r for r in rows if r.latest is not None]
        obs = [r for r in matched if r.target is not None]
        print(name,"origins, with history, with outcome and history, added tails",len(rows),
              len(matched),len(obs),sum(not r.full for r in obs))
        print("earlier role longer (1) or later (-1), missing, count",
              sorted(Counter((r.rank,r.target is None) for r in matched).items()))
        known_dates = byday(obs,scored)
        all_dates = byday(matched,bounds)
        print("observed",len(known_dates),numbers(means(known_dates)))
        bound = means(all_dates)
        print("including unknown, dates",len(all_dates),"low",numbers(bound[:4]),"high",numbers(bound[4:]))
        assert all(a<=b for a,b in zip(bound[:4],bound[4:]))
    print("Independent complete-block enumeration agrees on all six offsets")


def run(csvpath,folder):
    files = read(csvpath,folder)
    parsed = {s:known(s,table) for s,table in files.items()}
    for s,(runs,clean) in parsed.items():
        assess(s,runs,clean,pool(files[s].values()))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
