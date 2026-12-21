"""Can #1056's missed-call detector recover an annotated listener call hidden from its mask?"""
from fractions import Fraction as F
from hashlib import sha256
from math import exp
from pathlib import Path
import sys

PINS = {
    "remote_shortage.py":"6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3",
    "paired-opening.sha256":"db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
    "remote_shortage_check.py":"b879e2d0b52abea16cc07899b1c46d3081e9e456a748532b43cb461fdd3e6c96",
    "remote_shortage_posthoc.py":"01820520449e5f02d03317c21c3d8642fae75c2641e7f592533b46b9bb8f03e7",
}


def load(source,p465,data):
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage_posthoc as ph
    oc = ph.rs.load_t465(p465.resolve())
    recs,*_,names = ph.setup(oc,data)
    assert len(names)==16 and sum(len(ph.rs.listeners(recs[n])) for n in names)==27
    return ph,oc,recs,names


def inserted(ph,oc,recs,extra,expected):
    rows,dates,unknown,found = ph.timelines(oc,recs,ph.never,extra)
    iv,_,ctx,_ = ph.rs.silences(oc,rows,dates,unknown)
    D = oc.design(iv,oc.risk_sets(iv),*ph.rs.clocks(oc,ctx))
    gain,_ = oc.heldout(D)
    hr = exp(oc.fit(D,oc.FULL)[0])
    result = (sum(map(len,extra.values())),len(iv),len(D),oc.observed(D),
              round(oc.e_own(D),6),round(hr,6),round(gain,6))
    print("insertion",result,flush=True)
    assert result==expected
    return D


def marked(ph,oc,recs,names,data):
    extra = {}
    line = 1+sum(map(len,recs.values()))
    for name,y,rate,picks,groups,ends,exposure in ph.detected(data,recs,names,ph.loose):
        centres = [m for m,_ in ph.rs.listeners(recs[name])]
        for g in groups:
            if ph.c3_class(y,rate,g,centres)!="listener-like":
                continue
            sec = [float(t) for t in g]
            times = [round(F(repr(t)),12) for t in sec]
            c = ph.rs.coda(y,rate,sec,name=name,row=None,line=line,times=times)
            assert c["reliable"]
            extra.setdefault(name,[]).append(c)
            line += 1
    clean = {n:[c for c in v if not ph.tail(c,recs[n])] for n,v in extra.items()}
    inserted(ph,oc,recs,extra,(25,346,212,32,42.558748,.611317,-.000400))
    inserted(ph,oc,recs,clean,(23,344,210,31,41.662054,.599463,.000515))
    return extra


def matched(x,y):
    if abs(x[0]-y[0])>.005:
        return False
    i = j = n = 0
    while i<len(x) and j<len(y):
        d = x[i]-y[j]
        if abs(d)<=.005:
            n += 1
            i += 1
            j += 1
        elif d<0:
            i += 1
        else:
            j += 1
    best = [0]*(len(y)+1)
    for s in x:
        cur = [0]
        for k,t in enumerate(y):
            cur.append(max(cur[k],best[k+1],best[k]+int(abs(s-t)<=.005)))
        best = cur
    assert n==best[-1]
    return n>=3 and 5*n>=4*max(len(x),len(y))


def trials(ph,oc,rows,name,y,rate,picks):
    rs = ph.rs
    centres = [m for m,_ in rs.listeners(rows)]
    unique = {}
    for r in sorted(rows,key=lambda c:c["row"]):
        unique.setdefault(tuple(r["times"]),r)
    spans = {k:(float(k[0]),float(k[-1])) for k in unique}
    for key,c in unique.items():
        if not c["reliable"]:
            continue
        own = [m for m in centres if rs.role(c,m,rs.PRIMARY[2])=="own"]
        if not own and not all(abs(c["ipi"]-m)>=rs.SEP for m in centres):
            continue
        x = list(map(float,key))
        mask = [span for k,span in spans.items() if k!=key]
        blocked = any(a-ph.WIDEN<=t<=b+ph.WIDEN for a,b in mask for t in x)
        exposed = any(0<=(key[0]-k[-1])*oc.U<oc.CUE for m in own for k,r in unique.items()
                      if k!=key and rs.role(r,m,rs.PRIMARY[2])=="cue" and r["n"]<=40)
        groups = ph.loose(picks,mask)
        before,after = [any(matched([t+s for t in x],g) for g in groups) for s in [-.025,.025]]
        hits = [g for g in groups if matched(x,g)]
        assert len(hits)<=1
        label = "none"
        if hits:
            label = ph.c3_class(y,rate,hits[0],own or centres)
        recovered = label=="listener-like"
        data = dict(file=name,row=c["row"],owner=bool(own),multiple=len(own)>1,blocked=blocked,
                    exposed=exposed,timing=bool(hits),four=any(len(g)>=4 for g in hits),
                    exact=any(len(g)==len(x) for g in hits),before=before,after=after,
                    recovered=recovered)
        print("target",name,c["row"],len(x),len(own),blocked,exposed,
              len(hits[0]) if hits else 0,label)
        yield data


def summarize(cases):
    def report(label,v):
        fields = ["timing","four","exact","recovered","before","after","multiple"]
        counts = [sum(t[k] for t in v) for k in fields]
        drops = []
        for n in sorted({t["file"] for t in v}):
            sel = [t for t in v if t["file"]!=n]
            if sel:
                drops.append(sum(t["recovered"] for t in sel)/len(sel))
        print("score",label,len(v),*counts,(min(drops),max(drops)) if drops else None)
        return F(counts[3],len(v)) if v else None
    print("columns group n timing four exact_length recovered minus25 plus25 multiple leave_file_range")
    owner = [t for t in cases if t["owner"]]
    distant = [t for t in cases if not t["owner"]]
    all_rate = report("own",owner)
    far = report("distant",distant)
    rates = []
    for exposed in (False,True):
        part = [t for t in owner if t["exposed"]==exposed]
        r = report("cue"+str(int(exposed)),part)
        rates.append(r if len(part)>=20 else None)
        for blocked in (False,True):
            report(f"cue{int(exposed)}_blocked{int(blocked)}",[t for t in part if t["blocked"]==blocked])
    for blocked in (False,True):
        report("blocked"+str(int(blocked)),[t for t in owner if t["blocked"]==blocked])
    for name in sorted({t["file"] for t in cases}):
        report(name,[t for t in owner if t["file"]==name])
        report(name+"_far",[t for t in distant if t["file"]==name])
    check = [all_rate>=F(1,2),far<=F(1,20) if far is not None else None]
    check.extend(r>=F(1,2) if r is not None else None for r in rates)
    check.append(abs(rates[0]-rates[1])<=F(1,10) if None not in rates else None)
    print("criteria overall distant no_cue cue gap",check)


def run(source,p465,data):
    ph,oc,recs,names = load(source,p465,data)
    marked(ph,oc,recs,names,data)
    out = []
    for name,y,rate,picks,*_ in ph.detected(data,recs,names,ph.loose):
        out.extend(trials(ph,oc,recs[name],name,y,rate,picks))
    summarize(out)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
