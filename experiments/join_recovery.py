"""Leave out each annotated listener train and try to recover it with #1068 J1."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

TOL = .005
SHIFT = .025


def modules(p1068,p737,p1056):
    for f,d in [
        (p1068/"remote_join_posthoc.py","61958ae85e0e41fef05b7d294b5e3323fa9153be00259858d465ef8022347675"),
        (p1068/"remote_join.py","6c5b81f83ceed850d84beae24c7f69e0c42f35aba123949aa2367d97959f7276"),
        (p737/"may_wearer_join.py","410b94fa4df1ff2d9afd832079402e4ed6a2e4ef9bca0e7fb16c2d6b06c013ff"),
        (p1056/"remote_shortage.py","6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"),
        (p1056/"paired-opening.sha256","db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a")]:
        assert sha256(f.read_bytes()).hexdigest()==d,f
    sys.path[:0] = [str(p.resolve()) for p in (p1068,p737,p1056)]
    import remote_join_posthoc as j
    import remote_shortage as rs
    import may_wearer_join as mw
    return j,rs,mw


def events(j,rs,mw,recs):
    sheets = j.rj.listener_sheets(rs,recs,rs.PRIMARY)
    iv,_,ctx,_ = j.rj.cases(mw,sheets)
    exposed = {}
    for v in iv:
        if not v["event"]:
            continue
        key = v["stem"],v["target"]
        assert key not in exposed
        t = v["E"]+v["L"]
        on = mw.lists_for(ctx[v["stem"]])[0]
        delta = min((t-a for a in on if t-1<a<=t),default=None)
        exposed[key] = "outside" if delta is None else ("early" if 5*delta<=1 else "late")
    print("baseline",len(sheets),len(iv),len(exposed),Counter(exposed.values()),flush=True)
    assert (len(sheets),len(iv),len(exposed))==(27,321,192)
    assert sum(x!="outside" for x in exposed.values())==26
    return exposed


def matched(x,y):
    if abs(x[0]-y[0])>TOL:
        return False
    i = k = n = 0
    while i<len(x) and k<len(y):
        d = x[i]-y[k]
        if abs(d)<=TOL:
            n += 1
            i += 1
            k += 1
        elif d<0:
            i += 1
        else:
            k += 1
    best = [0]*(len(y)+1)
    for a in x:
        now = [0]
        for k,b in enumerate(y):
            now.append(max(now[k],best[k+1],best[k]+int(abs(a-b)<=TOL)))
        best = now
    assert best[-1]==n
    return n>=3 and 5*n>=4*max(len(x),len(y))


def times(rows):
    return [float(t) for c in rows for t in c["times"]]


def peak_bank(j,y,hz,rows,targets):
    # Lower peaks cannot eliminate higher ones in distance pruning. Compute
    # once at the lowest threshold, retain >= the per-omission percentile.
    env = np.abs(y)
    peak = j.maximum_filter1d(env,2*round(j.WINDOW*hz)+1)
    at = np.round(np.array(times(rows))*hz).astype(int)
    ids = np.array([q for q,c in enumerate(rows) for _ in c["times"]])
    valid = (at>=0)&(at<len(peak))
    val,ids = peak[at[valid]],ids[valid]
    del peak
    values = {None:np.percentile(val,j.PERCENTILE)}
    for key in targets:
        excluded = [i for i,c in enumerate(rows) if tuple(c["times"])==key]
        values[key] = np.percentile(val[~np.isin(ids,excluded)],j.PERCENTILE)
    index = j.find_peaks(env,height=min(values.values()),distance=round(j.SPACING*hz))[0]
    bank = {k:index[env[index]>=threshold]/hz for k,threshold in values.items()}
    del env
    for k in [None,min(targets,key=values.get)]:
        keep = [c for c in rows if tuple(c["times"])!=k]
        assert np.array_equal(bank[k],j.picks_of(y,hz,times(keep)))
    return bank


def removed(j,rows,picks):
    # Direct independent membership check for the stages before grouping.
    spans = [(float(c["times"][0]),float(c["times"][-1])+j.SPAN_TAIL) for c in rows]
    clicks = np.sort(np.array(times(rows)))
    def inside(t):
        return any(a<=t<=b for a,b in spans)
    def keep(t):
        idx = np.searchsorted(clicks,t-j.NEAR_CLICK)
        return (idx==len(clicks) or clicks[idx]>t+j.NEAR_CLICK) and inside(t)
    return spans,[float(t) for t in picks if keep(float(t))]


def original(j,rs,y,hz,name,rows,centres,picks,total):
    groups = j.overlap_groups(picks,rows)
    total.update(picks=len(picks),groups=len(groups))
    for g in groups:
        c = j.as_coda(rs,y,hz,g,name,0)
        m = j.centre_of(rs,c,centres)
        if m is None:
            continue
        s = float(c["times"][0])
        lag = min((s-float(r["times"][0]) for r in rows
                   if rs.role(r,m,rs.PRIMARY[2])=="cue" and float(r["times"][0])<s),default=10)
        total.update(like=1,within=int(lag<=1),early=int(lag<=.2))
    return groups


def trials(j,rs,name,rows,data,events,total):
    centres = [m for m,_ in rs.listeners(rows)]
    by = defaultdict(list)
    for c in rows:
        by[tuple(c["times"])].append(c)
    targets = {}
    for key,copies in by.items():
        c = copies[0]
        if not c["reliable"]:
            continue
        owner = [m for m in centres if rs.role(c,m,rs.PRIMARY[2])=="own"]
        if not owner and not all(abs(c["ipi"]-m)>=rs.SEP for m in centres):
            continue
        targets[key] = owner or [None]
    assert targets
    y,hz = rs.prep(data/"Remote"/(name+".WAV"))
    bank = peak_bank(j,y,hz,rows,targets)
    background = original(j,rs,y,hz,name,rows,centres,bank[None],total)
    cache = {}
    def measure(g):
        if tuple(g) not in cache:
            cache[tuple(g)] = j.as_coda(rs,y,hz,g,name,0)
        return cache[tuple(g)]
    for key,owners in targets.items():
        remaining = [r for r in rows if tuple(r["times"])!=key]
        assert len(remaining)+len(by[key])==len(rows)
        new = [m for m,_ in rs.listeners(remaining)]
        spans,survivors = removed(j,remaining,bank[key])
        groups = j.overlap_groups(bank[key],remaining)
        assert all(t in survivors for g in groups for t in g)
        x = list(map(float,key))
        inside = any(a<=x[0]+TOL and b>=x[0]-TOL for a,b in spans)
        peak = any(abs(t-x[0])<=TOL for t in bank[key])
        retained = [t for t in survivors if abs(t-x[0])<=TOL]
        starts = [g for g in groups if abs(g[0]-x[0])<=TOL]
        trains = [g for g in starts if matched(x,g)]
        assert len(starts)<=1 and (not starts or retained) and (not retained or (inside and peak))
        for owner in owners:
            if owner is None:
                typ = "nonlistener"
                ref = []
            else:
                tag = f"{name} {owner:.3f}"
                labels = [events.get((tag,c["line"]),"none") for c in by[key]]
                typ = min(labels,key=("early","late","outside","none").index)
                ref = [v for v in new if abs(v-owner)<=rs.PRIMARY[2]]
            def assigns(g):
                return len(ref)==1 and j.centre_of(rs,measure(g),new)==ref[0]
            def fixed(g):
                m = j.centre_of(rs,measure(g),centres)
                return m is not None and (owner is None or m==owner)
            def shifted(dt):
                return any(matched([t+dt for t in x],g) and assigns(g) for g in groups)
            err = (trains[0][0]-x[0])*1000 if trains else None
            result = dict(file=name,enc=rs.encounter(name),row=by[key][0]["row"],kind=typ,
                          copies=len(by[key]),inside=inside,peak=peak,kept=bool(retained),
                          start=bool(starts),pattern=bool(trains),four=any(len(g)>=4 for g in trains),
                          stable=len(ref)==1,fixed=any(map(fixed,trains)),
                          hit=any(map(assigns,trains)),loose=any(abs(g[0]-x[0])<=.030 and
                          assigns(g) for g in groups),before=shifted(-SHIFT),after=shifted(SHIFT),
                          background=any(matched(x,g) and fixed(g) for g in background),ms=err)
            assert not result["hit"] or result["loose"]
            print("case",result)
            yield result

def summarize(allrows):
    def summary(label,v):
        columns = ("inside","peak","kept","start","pattern","four","stable","fixed",
                   "hit","loose","before","after","background")
        print("result",label,len(v),*(sum(int(x[k]) for x in v) for k in columns))
        if label=="primary":
            print("columns",columns)
            print("errors",[(x["file"],x["row"],round(x["ms"],4),x["hit"])
                            for x in v if x["pattern"]])
    own = [x for x in allrows if x["kind"]!="nonlistener"]
    primary = [x for x in own if x["kind"] in ("early","late")]
    summary("primary",primary)
    for label in ("early","late","outside","none","nonlistener"):
        summary(label,[x for x in allrows if x["kind"]==label])
    summary("own",own)
    encs = sorted({x["enc"] for x in primary})
    omit = []
    for e in encs:
        summary(e,[x for x in primary if x["enc"]==e])
        rem = [x["hit"] for x in primary if x["enc"]!=e]
        if rem:
            omit.append(sum(rem)/len(rem))
    kept = sum(x["hit"] for x in primary)
    print("omit",min(omit,default=None),max(omit,default=None))
    passes = (len(primary)>=20 and len(encs)>=3 and 2*kept>=len(primary) and min(omit)>=.5 and
              max(sum(x[k] for x in primary) for k in ("before","after"))<=1)
    print("screen",passes,flush=True)


def run(p1068,p737,p1056,data):
    j,rs,mw = modules(p1068,p737,p1056)
    recs = rs.load(data)
    labels = events(j,rs,mw,recs)
    names = sorted(n for n,v in recs.items() if rs.listeners(v))
    assert (len(recs),len(names))==(33,16)
    total = Counter()
    results = []
    for name in names:
        results.extend(trials(j,rs,name,recs[name],data,labels,total))
        print("file",name,len(results),flush=True)
    print("unmasked",total)
    assert total==dict(picks=7852,groups=184,like=18,within=9,early=4)
    summarize(results)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
