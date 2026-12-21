"""Check every reference interval and robust Cox bounds. See signature-bounds-plan.md."""
from fractions import Fraction
from math import exp, log
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize

sig = runpy.run_path(str(Path(__file__).with_name("paired_signatures.py")))
A,CUT = sig["A"],sig["CUT"]


def arrays(oc,ivs,flags,ctx):
    rs = oc["risk_sets"](ivs)
    oth = {k:oc["ends_index"](c["group"]) for k,c in ctx.items()}
    own = {k:sorted(r["end"] for r in c["group"] if r["focal"]==1
                    and r["complete"] and r["line"] not in flags) for k,c in ctx.items()}
    D = oc["design"](ivs,rs,oth,own)
    times,ix = {},{}
    end = []
    pos = []
    for (i,indices,e),(_,x,j) in zip(rs,D,strict=True):
        assert i==indices[j] and len(indices)==len(x)
        tag = ivs[i]["tag"]
        ix.setdefault(tag,[]).extend(range(len(end),len(end)+len(x)))
        pos.append(len(end)+j)
        end.extend(ivs[k]["E"]+e for k in indices)
    # Original absolute timestamps exceed int64. Preserve exact Python integers.
    end = np.asarray(end,dtype=object)
    start = end-oc["CUE"]
    for tag,indices in ix.items():
        where = np.asarray(indices,dtype=int)
        times[tag] = where,start[where],end[where]
    assert len(pos)==959 and "sw119b" not in times
    return D,times,np.asarray(pos),len(end)


def references(ctx,times,n):
    refs = sig["references"]({k:[r["ipi"] for r in c["group"]
                                  if r["focal"]==1 and r["ipi"] is not None]
                              for k,c in ctx.items()})
    fixed = np.zeros(n,bool)
    border,tag_rows = [],[]
    for tag,(positions,lo,hi) in times.items():
        for r in ctx[tag]["group"]:
            if r["focal"]!=0 or not r["complete"]:
                continue
            # #465 counts ends in the open-left, closed-right window.
            indices = positions[(lo<r["end"])&(r["end"]<=hi)]
            val = r["ipi"]
            if tag==A:
                tag_rows.append((val,r["end"],indices))
            if tag not in refs or val is None or abs(val-refs[tag])>CUT:
                fixed[indices] = True
            elif abs(val-refs[tag])==CUT:
                border.append(indices)
    return refs,fixed,border,tag_rows


def test_reference(choices,ref,times,records,fixed):
    scores = [v[A] for _,_,v in choices if A in v]
    lower,upper = min(scores),max(scores)
    cuts = sorted({lower,upper}|{v+s for v,_,_ in records if v is not None
                                  for s in (-CUT,CUT) if lower<=v+s<=upper})
    probes = cuts+[(a+b)/2 for a,b in zip(cuts,cuts[1:])]
    idx,lo,hi = times[A]
    old = {i for i,(v,_,_) in enumerate(records) if v is not None and abs(v-ref)<=CUT}
    changed,flags,near_sizes = [],[],[]
    for s in probes:
        near = {i for i,(v,_,_) in enumerate(records) if v is not None and abs(v-s)<=CUT}
        flags.append(len(near^old))
        near_sizes.append(len(near))
        keep = np.array([e for i,(_,e,_) in enumerate(records) if i not in near],dtype=object)
        active = ((lo[:,None]<keep)&(keep<=hi[:,None])).any(axis=1)
        changed.append(int(np.sum(active!=fixed[idx])))
    print("sw119a risk entries",len(idx),"ever eligible endings",sum(bool(len(ids)) for _,_,ids in records))
    print("endpoints, probes",len(cuts),len(probes),"near range",min(near_sizes),max(near_sizes),
          "max relabelled",max(flags),"max changed entries",max(changed))


def direct(D,oc,ctx,ivs,refs,inclusive):
    rs = oc["risk_sets"](ivs)
    pool = {}
    for tag,c in ctx.items():
        def kept(v):
            if v is None or tag not in refs:
                return True
            delta = abs(v-refs[tag])
            return delta>CUT if inclusive else delta>=CUT
        pool[tag] = sorted(r["end"] for r in c["group"]
                           if r["focal"]==0 and r["complete"] and kept(r["ipi"]))
    z = []
    for (i,indices,e),(_,X,k) in zip(rs,D,strict=True):
        assert len(indices)==len(X) and indices[k]==i
        for j in indices:
            t = ivs[j]["E"]+e
            z.append(oc["count_in"](pool[ivs[j]["tag"]],t-oc["CUE"],t)>0)
    return np.asarray(z)


def upstream(oc,D,z):
    data = []
    k = 0
    for date,x,j in D:
        rows = [(int(z[k+i]),a,w) for i,(_,a,w) in enumerate(x)]
        k += len(x)
        data.append((date,rows,j))
    assert k==len(z)
    return np.array(oc["fit_w"](oc["compress"](data)))


class Fit:
    """Minimize the negative conditional log likelihood plus half the squared slopes."""
    def __init__(self,D,event):
        self.event = event
        self.offset = np.cumsum([0]+[len(x) for _,x,_ in D][:-1])
        self.x = np.asarray([row[1:] for _,x,_ in D for row in x])
        self.risk_id = np.repeat(np.arange(len(D)),[len(x) for _,x,_ in D])
        # Within each risk set, group equal nuisance columns once for all cue masks.
        a = np.column_stack([self.risk_id,self.x])
        unique,idx = np.unique(a,axis=0,return_inverse=True)
        self.idx = idx.ravel()
        self.group = unique[:,0].astype(int)
        self.xg = unique[:,1:]
        self.count = np.bincount(self.idx)
        self.cuts = np.r_[0,1+np.flatnonzero(np.diff(self.group))]
        self.observed = self.x[event].sum(axis=0)

    def solve(self,z,fixed=None):
        ones = np.bincount(self.idx,weights=z,minlength=len(self.count))
        hits = z[self.event].sum()
        def loss(p):
            b = p if fixed is None else np.r_[fixed,p]
            u = np.exp(self.xg@b[1:])
            high = u*ones*exp(b[0])
            total = u*(self.count-ones)+high
            den = np.add.reduceat(total,self.cuts)
            inverse = 1/den[self.group]
            val = np.log(den).sum()-hits*b[0]-self.observed@b[1:]+.5*b@b
            g = np.r_[high@inverse-hits,self.xg.T@(total*inverse)-self.observed]+b
            return val,g if fixed is None else g[1:]
        start = np.zeros(3 if fixed is None else 2)
        res = minimize(loss,start,jac=True,method="BFGS",options={"gtol":1e-8})
        if max(abs(res.jac))>=1e-6:
            # Resolve precision loss in the line search by solving the same score equations.
            from scipy.optimize import root
            v = root(lambda p:loss(p)[1],res.x).x
        else:
            v = res.x
        cost,grad = loss(v)
        assert np.isfinite(cost) and max(abs(grad))<1e-6
        return v,cost

    def score(self,nuisance,z):
        weights = np.exp(self.x@nuisance)
        return z[self.event].sum()-np.sum(np.add.reduceat(weights*z,self.offset)/
                                              np.add.reduceat(weights,self.offset))


def assess(D,oc,pos,z0,border):
    z1 = z0.copy()
    active = []
    for ids in border:
        z1[ids] = True
        free = ids[~z0[ids]]
        if len(free):
            active.append(frozenset(free.tolist()))
    assert len(border)==29 and sum(z1!=z0)==330 and sum(z1[pos]!=z0[pos])==1
    print("boundary rows, influential, unique footprints",len(border),len(active),len(set(active)))
    print("affected risk entries, events",sum(z1!=z0),sum(z1[pos]!=z0[pos]))
    model = Fit(D,pos)
    def verify_fit(z):
        b = upstream(oc,D,z)
        v,_ = model.solve(z)
        np.testing.assert_allclose(b,v,rtol=0,atol=1e-6)
        return exp(b[0])
    original = np.array([x[0] for _,X,_ in D for x in X],bool)
    actual = verify_fit(original)
    inclusive,strict = verify_fit(z0),verify_fit(z1)
    print("original, inclusive, strict HR",actual,inclusive,strict)
    assert round(actual,3)==.781 and abs(inclusive-.94615265)<1e-8 and abs(strict-.94101697)<1e-8
    # Lower score: turn on ambiguous non-events only. Upper: turn on ambiguous events only.
    low,high = z1.copy(),z0.copy()
    low[pos],high[pos] = z0[pos],z1[pos]
    beta,c0 = model.solve(z0,0.)
    _,c1 = model.solve(low,log(.781))
    scores = np.array([model.score(beta,z) for z in [low,high]])
    # Unit ridge implies distance to the nuisance optimum <= gradient norm.
    # For each risk set the gradient of E(z) has norm at most max ||x||.
    eps = np.sqrt(2)*1e-6
    pad = len(pos)*np.linalg.norm(model.x,axis=1).max()*eps
    print("score bounds at zero",scores,"optimization allowance",pad)
    print("penalized log likelihood at 0, relaxed at .781, difference",-c0,-c1,c1-c0)
    print("all HR below one",bool(scores[1]+pad < -1e-5),
          "all HR above .781",bool(c1-c0-eps**2/2 > 1e-5))
    masks = {frozenset()}
    for ids in active:
        masks |= {m|ids for m in masks}
        if len(masks)>1024:
            print("more than 1024 patterns, only bounds reported")
            return
    estimates = []
    for m in sorted(masks,key=lambda x:(len(x),sorted(x))):
        z = z0.copy()
        z[list(m)] = True
        theta,_ = model.solve(z)
        estimates.append((exp(theta[0]),m))
    endpoints = []
    for find in (min,max):
        h,m = find(estimates,key=lambda x:x[0])
        z = z0.copy()
        z[list(m)] = True
        assert abs(h-verify_fit(z))<1e-6
        endpoints.append(h)
    print("unique arrays",len(masks),"HR range",endpoints)


def run(*paths):
    oc,_,flags,ivs,ctx,conflicts = sig["inputs"](*paths)
    assert oc["LAM"]==1.
    D,times,pos,n = arrays(oc,ivs,flags,ctx)
    refs,z,border,records = references(ctx,times,n)
    choices = sig["candidate_sets"](ctx,conflicts)
    test_reference(choices,refs[A],times,records,z)
    np.testing.assert_array_equal(direct(D,oc,ctx,ivs,refs,True),z)
    all_far = z.copy()
    for ids in border:
        all_far[ids] = True
    np.testing.assert_array_equal(direct(D,oc,ctx,ivs,refs,False),all_far)
    assess(D,oc,pos,z,border)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
