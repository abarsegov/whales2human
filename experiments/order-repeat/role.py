"""Compare opening references without changing the role being forecast."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import importlib.util
import sys

import numpy as np


spec = importlib.util.spec_from_file_location("order", Path(__file__).with_name("order.py"))
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)


def annotate(p, raw, c, panel):
    calls = {r.line:r for rows in raw.values() for r in rows}
    streams = {k:sorted((t,r.line) for r in rows for t in r.clicks) for k,rows in raw.items()}
    times = {k:[t for t,i in v] for k,v in streams.items()}
    def bit(x,prev):
        pairs = list(zip(x.gaps[:2],prev.gaps[:2],strict=True))
        assert len(pairs)==2
        direct = all(Q(4,5) <= i/j <= Q(5,4) for i,j in pairs)
        assert direct == all(4*j <= 5*i and 4*i <= 5*j for i,j in pairs)
        return int(direct)
    out = []
    for r in panel:
        tag = r["tag"]
        current = calls[r["anchor"]]
        prior = [calls[j] for j in r["prior"]]
        a,b = [max((v for v in prior if v.role==role),key=lambda v:v.onset)
               for role in (current.role,1)]
        assert a.onset != b.onset and a.group == b.group == current.group
        assert max(a.clicks[-1],b.clicks[-1]) < current.onset
        assert max(a.onset,b.onset) == max(t.onset for t in prior)
        issue = Q(r[c]["issue"])
        stream, ts = streams[tag], times[tag]
        assert not p.competition((current,a),issue,stream,ts)
        conflict = p.competition((b,),issue,stream,ts)
        assert conflict == any(abs(t-u) <= Q(2,1000) for u in b.clicks[:3]
                               for t,idn in stream if idn != b.line and t <= issue)
        aa, bb = bit(current,a),bit(current,b)
        assert aa == r["bits"]["R"]
        recent = aa if a.onset > b.onset else bb
        # Reuse the validated order.py solver. Internally the last two
        # matrix slots U and reverse now stand for B and recent.
        out.append(dict(r, recentA=a.onset>b.onset, clean=not conflict,
                        bits={"R":aa,"U":bb,"reverse":recent}))
    return out


def compare(p, rows, c, primary):
    dates, y, z = o.calculate(p,rows,c)
    w = o.weights(dates)
    o.verify(p,rows,c,z)
    losses = {k:(y-v)**2 for k,v in z.items()}
    bits = np.array([[r["bits"][k] for k in ("R","U")] for r in rows])
    diff = losses["U"]-losses["R"]
    recent_a = np.array([r["recentA"] for r in rows])
    discord = bits[:,0]!=bits[:,1]
    unique = sorted(set(dates))
    g = w @ diff
    lo,hi = p.uncertainty([float(diff[dates==d].mean()) for d in unique])
    assert abs(g-np.mean([diff[dates==d].mean() for d in unique])) < 1e-12
    print("rows dates A B discordant dates positives",len(rows),len(unique),
          *bits.sum(axis=0),int(discord.sum()),len(set(dates[discord])),int(y[discord].sum()))
    print("prior G A B recent lockedB", *(f"{w @ losses[k]:.9f}" for k in
                                          ("prior","G","R","U","reverse","frozen")))
    print("B-A lo hi recent-A lockedB-A",*(f"{x:.9f}" for x in
           (g,lo,hi,w @ (losses["reverse"]-losses["R"]),w @ (losses["frozen"]-losses["R"]))))
    if not primary:
        return
    for name,m in (("recentA",recent_a),("recentB",~recent_a),
                   ("different",discord),("same",~discord)):
        print(name,int(m.sum()),f"{w @ (diff*m):.9f}")
    stats = Counter((int(a),int(b),int(t)) for (a,b),t in zip(bits,y))
    print("raw n then wearer for 00 01 10 11",*(j for a in range(2) for b in range(2)
          for j in (stats[a,b,0]+stats[a,b,1],stats[a,b,1])))
    for d in unique:
        r = dates==d
        print("date",d,int(r.sum()),int(sum(r & discord)),f"{diff[r].mean():.9f}")
    omit = [o.summary(p,[r for r in rows if r["date"]!=d],c,full=False) for d in unique]
    drop = o.summary(p,[r for r in rows if r["date"] not in p.LINKED_DATES],c,full=False)
    group = o.summary(p,rows,c,linked=True,full=False)
    print("delete min max drop_linked linked_fold", *(f"{v:.9f}" for v in
                                                       (min(omit),max(omit),drop,group)))
    support = discord.sum()>=6 and len(set(dates[discord]))>=3 and len(set(y[discord]))==2
    wins = (support and g>=.002 and lo>0 and min(*omit,drop,group)>0 and
            all(w @ (losses[k]-losses["R"])>0 for k in ("G","prior","reverse")))
    print("supported",bool(support),"passes",bool(wins))
    simple = [dict(r,**{c:dict(r[c],x=[0.]*21+[r["bits"]["R"]])}) for r in rows]
    _,_,a = o.calculate(p,simple,c)
    o.verify(p,simple,c,a)
    print("one-bit A B recent", *(f"{w @ (y-a[k])**2:.9f}" for k in ("R","U","reverse")))


def main(script,csv):
    p,panel = o.load(script,csv)
    calls,_ = p.catalogue(Path(csv))
    for c in "VF":
        all_rows = annotate(p,calls,c,panel[c])
        clean = [r for r in all_rows if r["clean"]]
        print(c,"extra exclusions",len(all_rows)-len(clean))
        compare(p,clean,c,True)
        if len(clean) != len(all_rows):
            print(c,"without extra screen")
            compare(p,all_rows,c,False)
        else:
            print(c,"identical without extra screen")


if __name__ == "__main__":
    main(*sys.argv[1:])
