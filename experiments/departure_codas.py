"""Same-tag post-departure checks on the S06 / S19A sample of T-1405."""
from bisect import bisect_right
from collections import defaultdict
import csv
import hashlib
from itertools import combinations,product
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

# Centiseconds relative to the paired record. Use the same offsets as #1405.
G = {"sw14_119":dict(a=0,b=187017), "sw15_061":dict(b=0,c=383384),
     "sw15_078":dict(a=0,b=122422,c=246684), "sw15_090":dict(a=0,b=144972),
     "sw15_091":dict(a=0,b=201147)}
SHIFT = {"sw15_091a":(6432,1123),"sw15_078c":(16346,1200)}
SPAN = 120000000000


def common(tag,sec):
    cut,correction = SHIFT.get(tag,(float("inf"),0))
    return round(sec*1e9)+10000000*(G[tag[:-1]][tag[-1]]+(correction if sec>cut else 0))


class Stay(NamedTuple):
    tag: str
    arrival: int
    leave: int
    late: bool


def passages(tag,p):
    # Each gap between successive shallow marks is one candidate descent.
    shallow = np.flatnonzero(p<10)
    far = np.flatnonzero(p>=200)
    over = np.flatnonzero(p>50)
    ids = np.unique(np.searchsorted(shallow,far)-1)
    out = []
    for i in ids:
        if i<0:
            continue
        at = int(shallow[i])+1
        prev = over.searchsorted(at)-1
        if prev<0:
            continue
        out.append(Stay(tag,common(tag,int(over[prev])/10),common(tag,at/10),
                        tag=="sw15_078c" and at>163460))
    return out


def read(table,*roots):
    digests = {name:sha for sha,name in (s.split() for s in Path(__file__).with_name(
               "departure-codas.sha256").read_text().splitlines())}
    def check(path,key):
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest()==digests[key]
    tags = {day+k:"sw"+day[-3:]+k for day in G for k in G[day]}
    lookup = {value:key for key,value in tags.items()}
    check(table,"retag.csv")
    marks = {tag:[] for tag in tags}
    focal = {tag:[] for tag in tags}
    with table.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            tag = lookup.get(row["Tag"])
            if tag:
                t = common(tag,float(row["TsTo"]))
                marks[tag].append(t)
                if float(row["Focal"])==1:
                    focal[tag].append(t)
    stays = {}
    for tag in tags:
        marks[tag].sort()
        focal[tag].sort()
        name = tag+"prh10.mat"
        path = next(r/name for r in roots if (r/name).is_file())
        check(path,"S06/"+name)
        mat = loadmat(path,variable_names=["p","fs"],squeeze_me=True)
        assert mat["fs"]==10 and mat["p"].ndim==1
        stays[tag] = passages(tag,mat["p"])
    assert len(stays)==11 and len(digests)==12
    return stays,marks,focal


def pairs(stays):
    out = []
    for day,tags in G.items():
        for x,y in combinations(tags,2):
            for a,b in product(stays[day+x],stays[day+y]):
                first,last = sorted((a,b),key=lambda p:p.leave)
                if first.leave-max(a.arrival,b.arrival)>=SPAN//2:
                    out.append((first,last,last.leave-first.leave<SPAN//2))
    return out


def hit(marks,tag,a,b):
    seq = marks[tag]
    return bisect_right(seq,b)>bisect_right(seq,a)


def either(marks,tags,a,b):
    return any(hit(marks,t,a,b) for t in tags)


def replicate(rows,marks):
    result = []
    for status in (True,False):
        subset = [(a,b) for a,b,g in rows if g==status]
        before = after = not_later = 0
        for a,b in subset:
            tags = (a.tag,b.tag)
            before += either(marks,tags,a.leave-SPAN//2,a.leave)
            after += either(marks,tags,a.leave,a.leave+SPAN)
            if status:
                not_later += either(marks,tags,a.leave,b.leave)
        result.append((len(subset),before,after,not_later))
    assert result==[(10,0,9,0),(15,0,0,0)],result
    print("Reproduced joint/apart: n, last 60, next 120, joint hits by second departure",result)


def by_pair(rows,marks):
    print("At own departure: n, earlier tag, later tag, union, either on later clock, missing a tag, union when a tag missing")
    for status in (True,False):
        vals = []
        for a,b,g in rows:
            if g!=status:
                continue
            early,late = [hit(marks,s.tag,s.leave,s.leave+SPAN) for s in (a,b)]
            second = either(marks,[a.tag,b.tag],b.leave,b.leave+SPAN)
            absent = not (marks[a.tag] and marks[b.tag])
            vals.append([1,early,late,early or late,second,absent,absent and (early or late)])
        print("joint" if status else "apart",*map(sum,zip(*vals)))

def compare(rows,marks,focal,label,strict=True):
    uses = defaultdict(set)
    for a,b,g in rows:
        for st in (a,b):
            uses[st].add(g)
    same = {s:next(iter(u)) for s,u in uses.items() if len(u)==1}
    def available(s):
        events = marks[s.tag]
        return bool(events and (not strict or (events[0]<=s.leave-SPAN and events[-1]>s.leave+SPAN)))
    usable = {s:g for s,g in same.items() if available(s)}
    crossed = set(s.tag for s,g in usable.items() if g)&set(s.tag for s,g in usable.items() if not g)
    keep = {s:g for s,g in usable.items() if s.tag in crossed}
    def ns(items):
        return len(items),len({s.tag[:-1] for s in items})
    print(label,"pairs",len(rows),"records n/dates unique, single status, supported, comparable",
          ns(uses),ns(same),ns(usable),ns(keep),"mixed",len(uses)-len(same),"matched tags",len(crossed))
    for mode,table,shift in [("all",marks,0),("focal",focal,0),("before",marks,-SPAN)]:
        scores = defaultdict(lambda:{True:[],False:[]})
        for s,joint in keep.items():
            scores[s.tag][joint].append(hit(table,s.tag,s.leave+shift,s.leave+shift+SPAN))
        by_date = defaultdict(list)
        for tag,d in scores.items():
            by_date[tag[:-1]].append(mean(d[True])-mean(d[False]))
        all_d = [mean(v) for k,v in sorted(by_date.items())]
        loo = [mean(all_d[:i]+all_d[i+1:]) for i in range(len(all_d))] if len(all_d)>1 else []
        totals = []
        for g in (True,False):
            values = [w for d in scores.values() for w in d[g]]
            totals.append((sum(values),len(values)))
        print(" ",mode,"joint/apart hits/n",totals,"date mean",
              round(mean(all_d),6) if all_d else None,"leave-one range",
              (round(min(loo),6),round(max(loo),6)) if loo else None,
              "positive and supported",bool(len(all_d)>=3 and mean(all_d)>0 and min(loo)>0))


def run(*args):
    stays,marks,focal = read(*args)
    rows = pairs(stays)
    replicate(rows,marks)
    by_pair(rows,marks)
    compare(rows,marks,focal,"strict")
    compare(rows,marks,focal,"any mark on tag",False)
    compare([(a,b,g) for a,b,g in rows if not (a.late or b.late)],marks,focal,"without late 078c")
    compare([(a,b,g) for a,b,g in rows if marks[a.tag] and marks[b.tag]],marks,focal,"both annotated")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
