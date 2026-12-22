"""Check which timing interpretation is compatible with the role forecast."""
from pathlib import Path
import sys
from collections import Counter
import importlib.util
import numpy as np


spec = importlib.util.spec_from_file_location("n",Path(__file__).with_name("role_next.py"))
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)


def assemble(seqs,from_end):
    origins,dates,X,y = [],[],[],[]
    for seq in seqs:
        for i,(a,b) in enumerate(zip(seq,seq[1:])):
            delay = b.length+250000000 if from_end else n.NS
            features = n.issue(seq,i,delay)
            if features is None:
                continue
            assert n.issue(seq[:i+2],i,delay)==features
            missing = i+2>=len(seq) or not seq[i+2].role or (
                i+3<len(seq) and seq[i+3].t==seq[i+2].t)
            origins.append((a.file,a.number,b.number))
            dates.append(a.file[:5])
            X.append(features)
            y.append(np.nan if missing else int(a.role==seq[i+2].role))
    assert len(set(origins))==len(origins)
    return origins,np.array(dates),np.array(X),np.array(y)


def held(d,x,y,equivalence=False):
    p = np.full((len(d),4),np.nan)
    for t in np.unique(d):
        test = d==t
        train = ~test & np.isfinite(y)
        assert train.any()
        p[test] = n.predict(x[train],y[train],x[test],False)
        if equivalence:
            Z = x[:,:-1].copy()
            Z[:,-1] = 1-Z[:,-1]
            alt = n.fit(Z[train],y[train],Z[test],True)
            assert max(abs(alt-p[test,2]))<.00001
    return p


def avg(v,d):
    return np.stack([v[t==d].mean(axis=0) for t in np.unique(d)])


def gains(v):
    return v[:,[0]]-v[:,[1,2]]


def format_vals(v):
    return " ".join("%.7f"%a for a in v)


def summary(d,y,p,transfer=False):
    k = np.isfinite(y)
    days = np.unique(d[k])
    scores = avg((y[k,None]-p[k])**2,d[k])
    z = gains(scores)
    gain = z.mean(axis=0)
    wins = (z>0).sum(axis=0)
    worst = (z.sum(axis=0)-z.max(axis=0))/(len(days)-1)
    groups = min(sum(y[k]==0),sum(y[k]==1))
    print("issued, scored, A, dates",len(y),k.sum(),int(y[k].sum()),len(days))
    print("history,+rank,+duration,+both", format_vals(scores.mean(axis=0)))
    print("rank/duration gains",format_vals(gain),"wins",*wins,"min delete",format_vals(worst))
    print("duration gain by date",format_vals(z[:,1]))
    if transfer:
        support = k.sum()>=20 and groups>=5 and len(days)>=2
        flag = wins==len(days)
    else:
        support = k.sum()>=100 and groups>=20 and len(days)>=6
        flag = (wins>len(days)/2)&(gain>=.002)&(worst>0)
    print("support",bool(support),"rank,duration pass",
          tuple(map(bool,flag)) if support else "unresolved")
    return scores.mean(axis=0)


def sensitivity(d,x,y,p):
    k = np.isfinite(y)
    limits = []
    for v in (0,1):
        label = np.where(k,y,v)
        limits.append(gains((label[:,None]-p)**2))
    print("unknown targets bounds, rank/duration",
          format_vals(avg(np.minimum(*limits),d).mean(axis=0)),
          "to",format_vals(avg(np.maximum(*limits),d).mean(axis=0)))
    obs = gains((y[k,None]-p[k])**2)
    single = [avg(np.delete(obs,i,axis=0),np.delete(d[k],i)).mean(axis=0)
              for i in range(len(obs))]
    print("deleting one scored case, minimum",format_vals(np.min(single,axis=0)))
    refits = []
    for t in sorted(set(d[k])):
        keep = k & (d!=t)
        vals = held(d[keep],x[keep],y[keep])
        delta = gains((y[keep,None]-vals)**2)
        refits.append(avg(delta,d[keep]).mean(axis=0))
    print("whole-date deletion with refit, min/max",format_vals(np.min(refits,axis=0)),
          format_vals(np.max(refits,axis=0)))

def run(csvpath,folder):
    files = n.m.read(csvpath,folder)
    seqs = [seq for name,seq in files["S01"].items() if name[2:6] in n.PRIMARY]
    ids,d,x,y = assemble(seqs,False)
    k = np.isfinite(y)
    assert (len(y),k.sum(),y[k].sum(),len(set(d[k])))==(343,334,180,11)
    assert Counter(x[~k,-1])=={-1:2,1:7}
    p = held(d,x,y,True)
    val = avg((y[k,None]-p[k])**2,d[k]).mean(axis=0)
    assert np.allclose(val,[.2290470,.2326373,.2261940,.2272684],rtol=0,atol=1e-6)
    print("Fixed from B onset, original matched and elapsed-time probability equivalence verified")
    summary(d,y,p)
    sensitivity(d,x,y,p)
    keys,days,Z,out = assemble(seqs,True)
    q = held(days,Z,out)
    print("Fixed from B end")
    summary(days,out,q)
    lookup = {key:j for j,key in enumerate(keys)}
    common = [(i,lookup[o]) for i,o in enumerate(ids) if o in lookup]
    observed = [(i,j) for i,j in common if k[i] and np.isfinite(out[j])]
    print("common, scored both, targets changed",len(common),len(observed),
          sum(int(y[i]!=out[j]) for i,j in observed))
    a,b = map(np.array,zip(*observed))
    assert np.array_equal(d[a],days[b])
    for which,labels,probs,ix in (("onset",y,p,a),("end",out,q,b)):
        g = gains((labels[ix,None]-probs[ix])**2)
        print("common "+which+" rank,duration gains",format_vals(avg(g,d[a]).mean(axis=0)))
    print("S04 from B end with S01 parameters")
    _,dates,X,Y = assemble(files["S04"].values(),True)
    train = np.isfinite(out)
    pred = n.predict(Z[train],out[train],X,True)
    summary(dates,Y,pred,True)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
