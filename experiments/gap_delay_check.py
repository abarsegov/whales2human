"""GP-07. python -IB gap_delay_check.py CU_INPUTS MAY_INPUTS"""
from itertools import permutations, product
from collections import defaultdict
from pathlib import Path
from math import log
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0,str(Path(__file__).resolve().parent))
import two_click_transfer as ct


def recode(may):
    for k,n,rs in ct.recordings(may):
        outside = [r for r in rs if not r.wearer]
        onset = np.array([r.start for r in outside],int)
        waits = np.array([np.diff(r.marks)[0] if len(r.marks)>1 else ct.HZ for r in outside],int)
        own = [r for r in rs if r.wearer]
        times,truth = [],[]
        for i,r in enumerate(own):
            if r.end>n-30*ct.HZ:
                continue
            limit = own[i+1].start if i+1<len(own) else n+1
            grid = int(r.end)+ct.STEP*np.arange(1,99)
            use = grid[grid<limit]
            times.extend(use)
            truth.extend(limit-use<=ct.STEP)
        age = np.asarray(times,int)[:,None]-onset
        age[(age<=0)|(age>ct.HZ)] = 0
        yield k,waits,age,np.asarray(truth,int)


def assignments(waits,age,slope):
    n = len(waits)
    mask = age>0
    # Each tick's mean is over uniformly drawn, distinct donor slots.
    prob = np.zeros(len(age))
    cost = np.zeros((n,n))
    many = []
    for i in np.flatnonzero(mask.any(1)):
        idx = np.flatnonzero(mask[i])
        values = age[i,idx].tolist()
        if len(idx)==1:
            a = waits<values[0]
            cost[idx[0]] += a*slope[i]
            prob[i] = a.mean()
        else:
            many.append((i,idx))
            outcomes = (any(w<d for w,d in zip(donors,values,strict=True))
                        for donors in permutations(waits.tolist(),len(idx)))
            prob[i] = np.fromiter(outcomes,bool).mean()
    # Split by the first triggering outside row, or all failing.
    # The assignment cost of multi-opening bins is constant in a branch.
    extrema = [np.inf,-np.inf]
    possible = 0
    for choices in product(*(range(len(idx)+1) for _,idx in many)):
        valid = np.ones_like(cost,bool)
        fixed = 0.
        for (i,idx),j in zip(many,choices,strict=True):
            for a in idx[:j]:
                valid[a] &= waits>=age[i,a]
            if j<len(idx):
                a = idx[j]
                valid[a] &= waits<age[i,a]
                fixed += slope[i]
        for sign in [1,-1]:
            try:
                rows,order = linear_sum_assignment(np.where(valid,sign*cost,np.inf))
            except ValueError as e:
                if 'infeasible' not in str(e):
                    raise
                break
            assert np.array_equal(rows,np.arange(n)) and valid[rows,order].all()
            value = fixed+cost[rows,order].sum()
            replay = slope@np.any(age>waits[order],axis=1)
            assert abs(value-replay)<1e-9
            if sign==1:
                extrema[0] = min(extrema[0],value)
            else:
                extrema[1] = max(extrema[1],value)
                possible += 1
    assert possible
    return np.array([prob@slope,*extrema]),prob,possible


def gain(x,z,tr,y,extra):
    cols = [*range(10),*extra]
    b = ct.cu.fit(tr[:,cols],y)
    def ll(t):
        return z*t-np.logaddexp(0,t)
    if extra==[10]:
        v = x[:,:10]@b[:10]
        return ll(v),ll(v+log(2)*b[-1])-ll(v)
    return ll(x[:,cols]@b)


def relaxed(age,limits,zero,slope):
    oldest = np.max(age,axis=1,initial=0)
    optional = (oldest>limits[0]) & (oldest<=limits[1])
    forced = oldest>limits[1]
    base = zero.sum()+slope[forced].sum()
    return np.array([base+np.minimum(slope[optional],0).sum(),
                     base+np.maximum(slope[optional],0).sum()])


def original(label,records):
    rows = (Path(__file__).resolve().parent/'gp6.txt').read_text(encoding='utf8')
    target = {}
    active = False
    for ln in rows.splitlines():
        p = ln.split()
        if not p:
            continue
        if p[0]=='fit':
            active = p[1]==label
        if active and p[0]=='file':
            target[p[1]] = np.array(p[-10:],float)
    assert records.keys()==target.keys()
    error = max(np.max(abs(v[:10]-target[k])) for k,v in records.items())
    assert error<1e-7
    print('check',label,'files max_error',len(target),f'{error:.4g}')


def verify(label,inputs,x,z,files,tr,y):
    baseline = gain(x,z,tr,y,[])
    off,slope = gain(x,z,tr,y,[10])
    off -= baseline
    older = gain(x,z,tr,y,[11])-baseline
    onset = gain(x,z,tr,y,[12])-baseline
    results,work = {},{}
    count = 0
    for k,wait,age,truth in inputs:
        ix = files==k
        np.testing.assert_array_equal(z[ix],truth)
        observed = (age>wait).any(1)
        np.testing.assert_array_equal(observed,x[ix,10]>0)
        np.testing.assert_array_equal((age>0).any(1),x[ix,12]>0)
        bounds,p,branches = assignments(wait,age,slope[ix])
        count += branches
        change = (p>0)&(p<1)
        b = off[ix].sum()
        results[k] = np.array([len(truth),sum(truth),sum(change),sum(truth[change]),
                               b+slope[ix]@observed,*(b+bounds),older[ix].sum(),onset[ix].sum()])
        work[k] = (wait,age,off[ix],slope[ix])
    original(label,results)
    print('check',label,'feasible branches',count)
    return results,work


def report(label,pair):
    results,work = pair
    full = np.concatenate([w[0] for w in work.values()])
    common = min(full),max(full)
    parts = {}
    for k,(wait,age,b,s) in work.items():
        local = (min(wait),max(wait)) if len(wait) else (ct.HZ,ct.HZ)
        a = relaxed(age,local,b,s)
        u = relaxed(age,common,b,s)
        v = results[k]
        assert u[0]-1e-8<=a[0]<=v[6]+1e-8 and v[7]-1e-8<=a[1]<=u[1]+1e-8
        parts[k] = np.r_[v[1],v[8],a,v[9],u]
    dates = defaultdict(lambda:np.zeros(7))
    for k,v in parts.items():
        dates[ct.DATES[k[:6]]] += v
    total = sum(parts.values())
    tests = [('pool',total),*sorted(dates.items())]
    tests.extend(('omit_'+k,total-v) for k,v in parts.items())
    print('support',label,'May wait limits samples',*common)
    for name,v in tests:
        print('score',label,name,int(v[0]),*(f'{a/v[0]:.8f}' for a in v[1:]))
    print('decision',label,'local_D',bool(total[2]>total[1]),'local_P',bool(total[3]<total[4]),
          'wider_D',bool(total[5]>total[1]),'wider_P',bool(total[6]<total[4]),
          'both_loo',sum(bool(v[2]>v[1] and v[3]<v[4]) for k,v in tests[3:]))


def main(cu,may):
    inputs = list(recode(may))
    x,y,files,_ = ct.transfer(may)
    tr,out,dates = ct.training(cu)
    audited = {}
    for label,ix in [('full',np.ones(len(tr),bool)),('noMarch2',dates!=ct.cu.BIG)]:
        audited[label] = verify(label,inputs,x,y[:,0],files,tr[ix],out[ix,0])
    print('score columns hits D file_low file_high P May_low May_high')
    for label,pair in audited.items():
        report(label,pair)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
