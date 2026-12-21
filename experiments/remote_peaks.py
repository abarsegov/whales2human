"""Pre-grouping acoustic support for C3 click groups and annotated controls."""
from bisect import bisect_left,bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_concordance import SEARCHES,controls,count,load,marked,score

FLIPS = {"CETI23-222":{18.073,29.426,147.337,163.825,182.108,215.402,277.818},
         "CETI23-223":{12.943,21.342}}


def matching(x,events,centre):
    times,lags = events
    used = set()
    hit,agree = set(),set()
    for i,t in enumerate(x):
        a,b = bisect_left(times,t-.005),bisect_right(times,t+.005)
        choices = [(abs(times[j]-t),times[j],j) for j in range(a,b) if j not in used]
        if choices:
            delta,time,k = min(choices)
            used.add(k)
            hit.add(i)
            if abs(lags[k]-centre)<=.05:
                agree.add(i)
    block = times[bisect_left(times,x[0]-.006):bisect_right(times,x[-1]+.006)]
    assert count(x,block)==len(hit)
    return hit,agree


def tracks(source,data,names):
    for name,d in SEARCHES.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import quiet_detect as a,quiet_spectral as b
    assert a.FS==b.FS==96000
    found = {}
    for path in a.files(data/"Remote",".WAV"):
        if path.stem not in names:
            continue
        y = a.audio(path)
        A = [(p.t/a.FS,p.lag) for p in a.pulses(y)]
        B = [(t/b.FS,lag) for t,_,lag,*_ in b.events(y)]
        assert all(v==sorted(v) for v in (A,B))
        found[path.stem] = tuple(tuple(zip(*v)) if v else ((),()) for v in [A,B])
        print("peaks",path.stem,len(A),len(B),flush=True)
    assert set(found)==set(names)
    return found


def passes(hit,n):
    return 0 in hit and len(hit)>=4 and 5*len(hit)>=4*n


def tally(ph,recs,found,targets,title):
    result = {}
    totals = Counter()
    for name,c in targets:
        centres = [m for m,w in ph.rs.listeners(recs[name]) if ph.rs.role(c,m,ph.rs.PRIMARY[2])=="own"]
        assert len(centres)==1
        centre = centres[0]
        n = len(c["times"])
        t = tuple(map(float,c["times"]))
        totals.update(calls=1,clicks=n)
        methods = set()
        for shift in [0,-25,25]:
            x = tuple(u+shift/1000 for u in t)
            (ha,la),(hb,lb) = (matching(x,v,centre) for v in found[name])
            methods0 = set()
            for key,h,l in [("A",ha,la),("B",hb,lb),("joint",ha&hb,la&lb)]:
                if passes(h,n):
                    methods0.add(key)
                    if len(l)*5>=3*n:
                        methods0.add(key+"_lag")
                totals[key+"_pulses"+str(shift)] += len(h)
                if not shift:
                    totals[key+"_lags"] += len(l)
            if methods0 & {"A","B"}:
                methods0.add("either")
            if shift==0:
                methods = methods0
                if title=="unmarked":
                    print("target",name,round(t[0],3),n,len(ha),len(hb),len(ha&hb),
                          len(la),len(lb),len(la&lb),sorted(methods))
            totals.update(k+str(shift) for k in methods0)
        result[c["line"]] = methods
    print("timing",title,totals["calls"],totals["clicks"],
          *(totals[k+"0"] for k in ["A_pulses","B_pulses","joint_pulses","A","B","either","joint"]))
    print("lag",title,*(totals[k] for k in ["A_lags","B_lags","joint_lags","A_lag0","B_lag0","joint_lag0"]))
    for s in ["-25","25"]:
        print("shift",title,s,*(totals[k+s] for k in ["A_pulses","B_pulses","joint_pulses","A","B","either","joint"]))
    return result


def run(source,p465,data,search):
    ph,oc,recs,names = load(source,p465,data)
    extra = marked(ph,oc,recs,names,data)
    tests = [(n,c) for n,cs in extra.items() for c in cs]
    active = [(n,c) for n,c in tests if round(float(c["times"][0]),3) in FLIPS.get(n,set())]
    assert len(active)==9
    found = tracks(search,data,names)
    methods = tally(ph,recs,found,tests,"unmarked")
    tally(ph,recs,found,active,"flips")
    for k,v in controls(ph,recs,names).items():
        tally(ph,recs,found,v,"masked" if k else "clear")
    for kind in ["joint","either","joint_lag","joint_clean"]:
        subset = []
        for name,c in tests:
            keep = methods[c["line"]]
            if kind=="joint_clean":
                excluded = ph.tail(c,recs[name]) or (name=="CETI23-222" and round(float(c["times"][0]),3)==182.108)
                if "joint" in keep and not excluded:
                    subset.append((name,c))
            elif kind in keep:
                subset.append((name,c))
        score(ph,oc,recs,subset,kind,True)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
