"""Replay the frozen #1056 decision on distinct rows and both file omissions."""
from collections import Counter
from hashlib import sha256
from math import exp
from pathlib import Path
from statistics import median
import sys

import xlrd

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_overlap import PINS,screen,uncertainty
from remote_repeat import dedup


def raw_check(root,recs):
    first = dedup(recs,False)
    removed = {}
    for name,rows in sorted(recs.items()):
        sheet = xlrd.open_workbook(str(root/"Remote"/(name+".xls"))).sheet_by_index(0)
        cells = {}
        for k in range(sheet.nrows):
            vals = tuple(v for v in sheet.row_values(k) if v!="")
            if len(vals)>=2:
                assert all(isinstance(x,float) for x in vals)
                cells[k+1] = vals
        assert set(cells)=={r["row"] for r in rows}
        by_value = {}
        for k,v in cells.items():
            by_value.setdefault(v,[]).append(k)
        keep = {min(ix) for ix in by_value.values()}
        assert {r["row"] for r in first[name]}==keep
        pairs = [idx for idx in by_value.values() if len(idx)>1]
        if pairs:
            assert all(len(x)==2 for x in pairs)
            removed[name] = len(pairs)
            print("exact numeric copies",name,len(cells),len(keep),pairs)
            print("unpaired",name,[k for k,v in cells.items() if len(by_value[v])==1])
    assert removed=={"CETI23-037":38,"CETI23-224":40}
    return first,set(removed)


def replay(api,oc,recs,name):
    diffs,missing = api.precision(recs)
    errors = [d for g in diffs.values() for d in g]
    precise = bool(errors) and median(errors)<=api.PRECISION
    rows,dates,unknown,found = api.timelines(oc,recs)
    eligible = len(set(dates.values()))
    print("gate",name,len(recs),sum(map(len,recs.values())),len(errors),missing,
          median(errors) if errors else None,len(found),eligible,flush=True)
    if not precise or eligible<api.MIN_ENCOUNTERS:
        print("failed instrument",name)
        return
    iv,why,ctx,causes = api.silences(oc,rows,dates,unknown)
    oth,own = api.clocks(oc,ctx)
    rs = oc.risk_sets(iv)
    def build(v):
        return oc.design(v,oc.risk_sets(v),oth,own)
    D = build(iv)
    tags = [iv[i]["tag"] for i,_,_ in rs]
    flags = screen(api,recs,found) if name=="distinct" else None
    draws,per_event = [],[0]*len(rs)
    for offsets in oc.rotation_shifts(ctx,oc.ROTATIONS):
        moved = {k:sorted(v.values()) for k,v in offsets.items()}
        rotated = oc.design(iv,rs,moved,own)
        draws.append(oc.fit(rotated,oc.FULL)[0])
        for j,((i,R,t),(_,x,k)) in enumerate(zip(rs,rotated,strict=True)):
            now = iv[i]["E"]+t
            active = any(now-2*oc.U<end<=now for end in moved[tags[j]])
            assert x[k][0]==int(active)
            per_event[j] += active
    assert len(draws)==499
    E = sum(u/len(draws) for u in per_event)
    verdict,_ = api.decide(oc,iv,D,build,E,draws)
    beta = oc.fit(D,oc.FULL)[0]
    gain,per = oc.heldout(D)
    eligible_scores = [s for n,s in per.values() if n>=10]
    pos = sum(s>0 for s in eligible_scores)
    p = (1+sum(b<=beta for b in draws))/(1+len(draws))
    dom = Counter(d for d,_,_ in D).most_common(1)[0][0]
    rest = oc.fit([r for r in D if r[0]!=dom],oc.FULL)[0]
    check = (len(D)>=100 and E>=30 and beta<0 and p<=.05 and gain>0 and
             len(eligible_scores)>0 and 2*pos>=len(eligible_scores) and rest<0)
    assert bool(check)==(verdict=="supported")
    print("result",name,verdict,len(iv),len(D),oc.observed(D),oc.e_own(D),E,
          exp(beta),p,gain,pos,len(eligible_scores),dom,rest,flush=True)
    if name=="raw":
        assert (len(D),oc.observed(D),round(oc.e_own(D),2),round(exp(beta),3))==(192,20,33.03,.437)
        assert round(gain,4)==.0203 and p==.002 and (pos,len(eligible_scores))==(5,6)
    if flags is not None:
        for tag in sorted(flags):
            part = [v for v,t in zip(D,tags) if t==tag]
            print("listener",tag,len(part),oc.observed(part),oc.e_own(part))
        for key in ["any","separated"]:
            keep = {t for t,v in flags.items() if key not in v}
            part = [v for v,t in zip(D,tags) if t in keep]
            assert part==build([v for v in iv if v["tag"] in keep])
            rot = sum(x/len(draws) for x,t in zip(per_event,tags) if t in keep)
            b,interval,leave = uncertainty(oc,part)
            omit = (exp(min(leave.values())),exp(max(leave.values()))) if leave else None
            print("remaining",key,len(keep),len({dates[t] for t in keep}),len(part),
                  oc.observed(part),oc.e_own(part),rot,exp(b) if b is not None else None,interval,omit)


def run(source,p465,data):
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage as api
    oc = api.load_t465(p465.resolve())
    recs = api.load(data)
    first,affected = raw_check(data,recs)
    replay(api,oc,recs,"raw")
    replay(api,oc,first,"distinct")
    replay(api,oc,{k:v for k,v in recs.items() if k not in affected},"omit_both")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
