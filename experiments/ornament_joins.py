"""Accounting identity for the 20 and 220 joins. See ornament-joins-plan.md."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import runpy
from types import SimpleNamespace
import sys


def select(folder):
    f = Path(__file__).with_name("ornament_witness.py")
    if sha256(f.read_bytes()).hexdigest()!="18b374b796f232b071aec317cc86279ee3aa92cd9b9c66d3947ffe2cb7538a01":
        raise ValueError(f.name)
    api = SimpleNamespace(**runpy.run_path(str(f)))
    rows = api.load(folder)
    original = api.ledger(rows,False)
    risks = []
    records = []
    for block in api.blocks(rows):
        n = len(block)
        if block[0]["time"]==block[-1]["time"]:
            continue
        # At edge i, release a row only if the preceding edge did not pair it.
        gap = [y["time"]-x["time"] for x,y in zip(block,block[1:])]
        match = []
        for g in gap:
            match.append(g<2 and not (match and match[-1]))
        flags = [a or b for a,b in zip([False]+match,match+[False])]
        for j,x in enumerate(block):
            y = x["orn"]
            pub = bool(y or not any(z["orn"] for z in block[max(j-4,0):min(n-1,j+4)]))
            pos = 0 if j==0 else 1 if j==n-1 else 2 if j<=3 else 3 if j>=n-5 else 4
            key = pos,flags[j]
            outcomes = []
            for k in range(j+1,min(n-1,j+5)):
                a,b = block[k:k+2]
                ready = not any(flags[j:k])
                # If j was free of a carry-in pair, each subsequent gap
                # through the opening of k has to be at least two seconds.
                check = (not j or not match[j-1]) and min(gap[j:k])>=2
                assert ready==check
                if not (ready and x["role"]==a["role"] and x["REC"]==a["REC"]
                        and a["time"]>x["end"]):
                    continue
                assert flags[k]==(gap[k]<2)
                hit = int(gap[k]<2 and b["REC"]==x["REC"] and b["role"]!=x["role"]
                          and b["time"]>=x["end"]+F(1,4))
                outcomes.append(hit)
                risks.append(SimpleNamespace(idx=x["line"],opening=a["line"],day=x["day"],
                       book=x["book"],key=key,y=y,pub=pub,step=k-j,hit=hit,
                       spaced=int(hit and gap[k]>=F(1,4))))
            assert sum(outcomes)<=1
            if pub:
                records.append((x["day"],key,y,int(any(outcomes))))
    assert records==[(day,key,y,int("candidate" in f)) for day,key,y,f in original]
    basis = [r for r in risks if r.pub]
    assert len(records)==3135 and [sum(r.hit for r in basis if r.y==y) for y in (1,0)]==[20,220]
    pub = api.scores(original)
    expected = pub[2]["candidate"]
    assert abs(float(expected)-12.246766)<1e-6
    return rows,basis,risks,expected


def calc(label,risks,order=True,bydate=False,endpoint="hit"):
    table = defaultdict(Counter)
    for r in risks:
        group = (r.key,r.step if order else 0,r.day if bydate else None)
        table[group][r.y,getattr(r,endpoint)] += 1
    expected,control = F(0),F(0)
    hits,comp,exposed,unmarked,support,shared = 0,0,0,0,0,0
    for t in table.values():
        a,b,c,d = t[1,1],t[1,0],t[0,1],t[0,0]
        expected += F((a+b)*(a+c),a+b+c+d)
        hits += a
        comp += c
        exposed += a+b
        unmarked += c+d
        if c+d:
            support += a+b
            shared += a
            control += F((a+b)*c,c+d)
    diff = hits-expected
    print(label,"hits/opps",hits,exposed,comp,unmarked,"support",support,
          "E",round(float(expected),5),"adjusted",round(float(diff),5),
          "vs controls",round(float(shared-control),5))
    return diff,support,exposed


def run(folder):
    rows,base,full,e0 = select(folder)
    print("unique indices, openings, max reuse, openings both exposures",
          len(set(r.idx for r in base)),len(set(r.opening for r in base)),
          max(Counter(r.opening for r in base).values()),
          len(set(r.opening for r in base if r.y).intersection(r.opening for r in base if not r.y)))
    first = calc("position",base,order=False)
    primary,support,n = calc("position and step",base)
    print("total excess, mix before and after step adjustment",
          *[round(float(v),7) for v in (20-e0,20-e0-first[0],20-e0-primary)])
    parts = [calc("step "+str(i),[r for r in base if r.step==i])[0] for i in range(1,5)]
    assert sum(parts)==primary
    tests = [primary>(20-e0)/2,5*support>=4*n]
    for v in [True,False]:
        tests.append(calc("development "+str(v),[r for r in base if (r.day<="2015-03-31")==v])[0]>0)
    dates = sorted(set(r["day"] for r in rows))
    delete = [calc("omit "+d,[r for r in base if r.day!=d])[0] for d in dates]
    print("omission extrema",min(zip(delete,dates))[1],float(min(delete)),
          max(zip(delete,dates))[1],float(max(delete)))
    tests.append(min(delete)>0)
    tests.append(calc("also date",base,bydate=True)[0]>0)
    totals = Counter(r["book"] for r in rows)
    keep = {min({r["book"] for r in rows if r["day"]==d},key=lambda name:(-totals[name],name))
            for d in dates}
    tests.append(calc("one tag",[r for r in base if r.book in keep])[0]>0)
    tests.append(parts[0]>0)
    calc("spaced",base,endpoint="spaced")
    nearest = {r.opening:r for r in sorted(base,key=lambda r:r.step,reverse=True)}
    calc("nearest",list(nearest.values()))
    calc("all indices",full)
    print("criteria",tests,"retained",all(tests))


if __name__=="__main__":
    run(Path(sys.argv[1]))
