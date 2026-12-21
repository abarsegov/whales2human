"""Three-way wearer forecasts, evaluated one date at a time."""
from collections import defaultdict
from math import log1p
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize

fp = runpy.run_path(str(Path(__file__).with_name("forward_pause.py")))


def soft(eta):
    z = np.column_stack([eta,np.zeros(len(eta))])
    z -= z.max(axis=1,keepdims=True)
    z = np.exp(z)
    return z/z.sum(axis=1,keepdims=True)


def fit(x,y,w,test):
    mu = np.average(x,weights=w,axis=0)
    sd = np.sqrt(np.average((x-mu)**2,weights=w,axis=0))
    def design(raw):
        return np.column_stack([np.ones(len(raw)),(raw[:,sd>1e-10]-mu[sd>1e-10])/sd[sd>1e-10]])
    A,V = design(x),design(test)
    p = A.shape[1]
    lam = np.r_[0,np.ones(p-1)]
    W = w[:,None]
    def evaluate(b):
        prob = soft(A@b)
        loss = .5*(lam[:,None]*b*b).sum()-(W*y*np.log(np.maximum(prob,1e-250))).sum()
        grad = A.T@(W*(prob-y)[:,:2])+lam[:,None]*b
        return loss,grad,prob
    b = np.zeros((p,2))
    for _ in range(45):
        f,g,P = evaluate(b)
        if abs(g).max()<2e-8:
            break
        blocks = [[A.T@((w*P[:,i]*((i==j)-P[:,j]))[:,None]*A)
                   for j in range(2)] for i in range(2)]
        h = np.block(blocks)+np.diag(np.tile(lam,2))
        step = np.linalg.solve(h,g.T.ravel()).reshape(2,p).T
        alpha = 1.
        while evaluate(b-alpha*step)[0]>f+1e-11:
            alpha /= 2
            assert alpha>1e-7
        b -= alpha*step
    assert abs(evaluate(b)[1]).max()<1e-6
    # Independently minimize the two-logit objective with BFGS.
    def alt(z):
        coef = z.reshape(p,2)
        eta = A@coef
        den = np.logaddexp(np.logaddexp(eta[:,0],eta[:,1]),0.)
        val = w@(den-(y[:,:2]*eta).sum(axis=1))+.5*np.sum(coef[1:]**2)
        g = A.T@(W*(np.exp(eta-den[:,None])-y[:,:2]))
        g[1:] += coef[1:]
        return val,g.ravel()
    q = minimize(alt,np.zeros(2*p),method="BFGS",jac=True,options={"gtol":1e-8})
    other = soft(V@q.x.reshape(p,2))
    pred = soft(V@b)
    assert abs(q.jac).max()<2e-5
    np.testing.assert_allclose(other,pred,rtol=0,atol=5e-6)
    np.testing.assert_allclose(pred.sum(axis=1),1.)
    return pred


def history(ctx,ivs,U):
    prev,span = {},{}
    for tag,c in ctx.items():
        wear = sorted([r for r in c["group"] if r["focal"]==1],
                      key=lambda r:(r["start"],r["line"]))
        for i,r in enumerate(wear):
            k = tag,r["line"]
            if r["complete"]:
                span[k] = (r["end"]-r["start"])/U
            if i and wear[i-1]["complete"] and r["start"]>wear[i-1]["end"]:
                prev[k] = min(60,(r["start"]-wear[i-1]["end"])/U)
    return [(prev.get((v["tag"],v["line"])),span[v["tag"],v["line"]]) for v in ivs]


def outcome(t,a,b):
    return int(t>a)+int(t>b)


def data(oc,ivs,tags,ctx):
    roles,anchors = fp["ledger"](oc,ivs,tags,True)
    assert len(anchors)==497 and sum(len(js) for _,js in anchors)==7091
    old = history(ctx,ivs,oc.U)
    X,meta,events = [],[],[]
    use = defaultdict(list)
    for i,assignments in roles.items():
        v = ivs[i]
        T = tags[v["tag"]]
        E,L = v["E"],v["L"]
        gap,dur = old[i]
        own,other = [log1p(oc.count_in(x,E-60*oc.U,E)) for x in [T.own,T.ends]]
        for t,a,b,w in assignments:
            age = log1p(t/oc.U)
            cov = T.cov(E+t,E)
            assert t<L and (cov[0]==1)==(w>0)
            use[i].append((len(X),a,b))
            X.append([age,age*age,log1p(gap or 0.),int(gap is None),log1p(dur),
                      own,other,*cov[4:],int(w>0)])
            meta.append((v["date"],v["cohort"],abs(w)*.5,w>0,
                         bool(v["event"]) or L>b))
            events.append(outcome(L,a,b) if v["event"] else 2)
    d,s,w,role,known = map(np.asarray,zip(*meta))
    assert len(set(d))==15
    np.testing.assert_allclose([w[role].sum(),w[~role].sum()],[248.5,248.5])
    return np.array(X),np.eye(3)[events],d,s,w,role,known,use


def range_loss(indices,L,diffs):
    # Unobserved restart ages must agree across every use of the same pause.
    cuts = {L}|{edge+1 for _,a,b in indices for edge in (a,b) if edge>=L}
    values = [sum(diffs[j,outcome(t,a,b)] for j,a,b in indices) for t in cuts]
    return min(values),max(values)


def score(cu,ivs,table,older):
    X,Y,d,s,w,role,known,use = table
    if older:
        X = X[:,[0,1,2,3,4,5,6,-1]]
    baseline,larger,constant = [np.zeros_like(Y) for _ in range(3)]
    days = sorted(set(d))
    for day in days:
        held = d==day
        train = (~held)&known
        assert set(d[held]).isdisjoint(d[train])
        constant[held] = np.average(Y[train],axis=0,weights=w[train])
        for target,x in [(baseline,X[:,:-1]),(larger,X)]:
            target[held] = fit(x[train],Y[train],w[train],x[held])
    losses = np.stack([np.sum((pred-Y)**2,axis=1) for pred in [constant,baseline,larger]])
    diff = (np.sum(baseline**2-larger**2,axis=1)[:,None]+2*(larger-baseline))*w[:,None]
    observed = (losses[1]-losses[2])*w
    np.testing.assert_allclose((diff*Y).sum(axis=1),observed,atol=1e-12)
    print("older terms only" if older else "primary")
    print("known weight",round(w[known].sum(),6),"total",w.sum())
    print("loss constant base enlarged",*np.average(losses,axis=1,weights=w).round(8))
    print("gain anchors, comparisons",*(round(observed[k].sum()/w[k].sum(),8)
          for k in [role,~role]))
    rate = np.average((larger-baseline)[role],axis=0,weights=w[role])
    print("anchor change early, late, neither",*rate.round(7))
    by_date = defaultdict(lambda:np.zeros(3))
    for i,entries in use.items():
        row = ivs[i]
        ix = [j for j,_,_ in entries]
        assert len(set(d[ix]))==1
        value = observed[ix].sum()
        if row["event"]:
            lo = hi = value
        else:
            lo,hi = range_loss(entries,row["L"],diff)
            assert lo-1e-11<=value<=hi+1e-11
        by_date[row["date"]] += [value,lo,hi]
    z = np.stack([by_date[k] for k in days])
    denom = np.array([w[d==k].sum() for k in days])
    overall = z.sum(axis=0)/w.sum()
    np.testing.assert_allclose(overall[0],observed.sum()/w.sum(),atol=1e-11)
    equal = np.mean(z/denom[:,None],axis=0)
    print("gain observed min max pooled",*overall.round(8),"equal date",*equal.round(8))
    per = z[:,0]/denom
    print("date range",round(min(per),8),round(max(per),8),"positive",sum(per>0),len(days))
    passed = overall[1]>0 and equal[1]>0 and rate[0]<0<rate[1]
    for sample in sorted(set(s)):
        mask = np.array([set(s[d==k])=={sample} for k in days])
        result = z[mask].sum(axis=0)/denom[mask].sum()
        print(sample,*result.round(8))
        passed &= result[1]>0
    leave = (z[:,1].sum()-z[:,1])/(w.sum()-denom)
    lo,hi = cu["jack"](leave,overall[1])
    print("lower gain jackknife",round(lo,8),round(hi,8),"directional gate",bool(passed),
          "stable",bool(passed and lo>0),flush=True)


if __name__=="__main__":
    assert [outcome(t,2,4) for t in (1,2,3,4,5)]==[0,0,1,1,2]
    fake = np.array([[0.,3.,-1.],[-2.,-3.,7.]])
    assert range_loss([(0,2,5),(1,4,7)],2,fake)==(-4.,6.)
    cu,oc,ivs,tags,ctx = fp["load"](*map(Path,sys.argv[1:]),return_ctx=True)
    table = data(oc,ivs,tags,ctx)
    for older in (False,True):
        score(cu,ivs,table,older)
