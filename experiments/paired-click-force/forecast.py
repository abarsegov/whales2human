"""Test the other tag's listed clicks against an own-history and motion baseline."""
from collections import Counter
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fit
import panel

PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
NS = 10**9


def lists(path):
    offsets = {a:0 for a,b,o,n in panel.PAIRS}
    offsets.update({b:o for a,b,o,n in panel.PAIRS})
    wanted = {b'"'+k.encode()+b'"':k for k in offsets}
    tags = {name:[] for name in offsets}
    digest = hashlib.sha256()
    with open(path,"rb") as f:
        header = f.readline()
        digest.update(header)
        assert header.split()==[b'"sss"',b'"tag"',b'"z"']
        for line in f:
            digest.update(line)
            if b'"sw1' not in line:
                continue
            idx,seconds,raw,z = line.split()
            tag = wanted.get(raw)
            if tag:
                tags[tag].append(float(seconds))
    assert digest.hexdigest()==PIN
    result = {}
    for name,values in tags.items():
        if values:
            values = np.unique(values)
            assert np.isfinite(values).all()
            result[name] = np.rint((values+offsets[name]/100)*NS).astype(np.int64)
    return result


def counts(stream,c):
    edges = np.arange(c-100,c+1,20,dtype=np.int64)*NS
    return np.diff(stream.searchsorted(edges,side="left"))


def mark_control(stream,c):
    measured = counts(stream,c)
    before = stream[:stream.searchsorted(c*NS)]
    edited = np.r_[before,np.int64(c*NS),np.int64(c*NS+1)]
    assert np.array_equal(counts(edited,c),measured)
    return measured


def observed(rows,streams):
    cached = {}
    examples = []
    for d,(a,b,offset,n) in enumerate(panel.PAIRS):
        print(d,"list sizes",a,len(streams.get(a,[])),b,len(streams.get(b,[])))
        if a not in streams or b not in streams:
            print("  no paired lists, date omitted")
            continue
        joint = 0
        times = [r.t for r in rows if r.day==d and r.side==0]
        for t in times:
            for tag in (a,b):
                for s in (-2,0,2):
                    c = t-4+s
                    cached[tag,t,s] = mark_control(streams[tag],c)
            if all(cached[tag,t,0][-3:].sum()>0 for tag in (a,b)):
                joint += 1
        print("  paired times",len(times),"both active",joint)
        if len(times)>=20:
            examples.extend(r for r in rows if r.day==d)
    return examples,cached


def dataset(rows,cache,s=0):
    history,changes,target,active,days = [],[],[],[],[]
    for v in rows:
        tags = panel.PAIRS[v.day]
        a,b = tags[v.side],tags[1-v.side]
        ac = cache[a,v.t,s]
        bc = cache[b,v.t,0]
        active.append(ac[-3:].sum()>0 and bc[-3:].sum()>0)
        ca,cb = np.log1p(ac),np.log1p(bc)
        history.append(np.r_[v.b.signal[2:5].ravel(),v.a.signal[2:5].ravel(),
                             v.pressure(), cb[-3:],ca[-3:-1]])
        changes.append([ca[4]-ca[3],ca[1]-ca[0]])
        target.append(v.outcome())
        days.append(v.day)
    return tuple(map(np.asarray,(history,changes,target,active,days)))


def calibration(x,cue,days):
    rng = np.random.Generator(np.random.PCG64(4916))
    w = fit.weights(days,False)
    if np.ptp(cue[:,0])==0:
        print("No cue variation for positive control")
        return
    signal = (cue[:,0]-cue[:,0].mean())/cue[:,0].std()
    for size in (0.,0.5):
        y = rng.standard_normal((199,len(days))).T + size*signal[:,None]
        results = []
        for m in (x,np.column_stack((x,cue[:,0])),np.column_stack((x,cue[:,1]))):
            allpred = fit.predict(m,y,days,verify=False)
            check = fit.predict(m,y[:,0],days)
            np.testing.assert_allclose(check,allpred[:,0],atol=1e-9,rtol=1e-9)
            results.append(w@np.square(y-allpred))
        base,new,old = results
        gain = 100*(1-new/base)
        print("sim effect",size,"size + delayed",int(np.sum((gain>=5)&(new<old))),"/199",
              "median gain %.4f"%np.median(gain))


def report(rows,cache):
    if len(set(r.day for r in rows))<3:
        print("Fewer than three dates. No acoustic fit.")
        return
    x,cue,targets,active,days = dataset(rows,cache)
    assert x.shape==(len(days),30)
    assert all(np.all(np.isfinite(v)) for v in (x,cue,targets))
    assert np.array_equal(active[::2],active[1::2])
    print("Forecasts",len(days),"nonzero A changes",np.sum(cue[:,0]!=0),
          "active forecasts",active.sum())
    print("MSE order: history, recent, delayed. Gains in percent against history.")
    def score(which=0, mask=None, joint=False, k=1, label="primary", detail=False):
        select = np.ones(len(days),dtype=bool) if mask is None else mask
        xx,cc,yy,_,dd = dataset(rows,cache,which)
        assert np.array_equal(days,dd) and np.array_equal(targets,yy)
        d = days[select]
        assert np.array_equal(d[0::2],d[1::2])
        scores,loss = fit.estimate(xx[select],cc[select,0],cc[select,1],yy[select,k],d,joint)
        fit.show(label,scores)
        if detail:
            for v in sorted(set(d)):
                fit.show("  date "+str(v),loss[d==v].mean(axis=0))
            print("  better / worse than history",np.sum(loss[:,1]<loss[:,0]),
                  np.sum(loss[:,1]>loss[:,0]))
        return scores
    def both(m):
        return bool(m[1]<min(m[0],m[2]))
    main = score(detail=True)
    flags = {"primary":bool(main[1]<=.95*main[0] and main[1]<main[2])}
    for d in sorted(set(days)):
        key = "omit "+str(d)
        flags[key] = both(score(mask=days!=d,label=key))
    ng = len(set(fit.bins(days,True)))
    print("linked group count",ng,*(["weak support"] if ng<3 else []))
    if ng>=2:
        flags["joint"] = both(score(joint=True,label="linked dates"))
    else:
        flags["joint"] = False
    for v in (-2,2):
        key = "A cutoff shift "+str(v)
        flags[key] = both(score(which=v,label=key))
    usable = sorted(k for k,n in Counter(days[active]).items() if n>=40)
    if len(usable)>=3:
        flags["active"] = both(score(mask=active & np.isin(days,usable),label="both active"))
    else:
        flags["active"] = False
        print("insufficient both-active dates",list(map(int,usable)))
    score(k=0,label="raw log RMS diagnostic",detail=True)
    print("gates",flags,"success",all(flags.values()))
    calibration(x,cue,days)


def main(folder,path):
    rows = panel.observations(folder,False)
    panel.parent(rows,False)
    streams = lists(path)
    # Boundary at cutoff excluded, boundary at the left included.
    assert counts(np.array([0,20,40,60,80,100])*NS,100).tolist()==[1]*5
    report(*observed(rows,streams))
    print("Source pins, clock boundaries, parent panel and held fits checked.")


if __name__=="__main__":
    main(*sys.argv[1:])
