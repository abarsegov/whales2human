"""GP-06. python -IB gap_delay.py CU_INPUTS MAY_INPUTS"""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

sys.path.insert(0,str(Path(__file__).resolve().parent))
import two_click_transfer as ct


def rebuild(root):
    for key,frames,rows in ct.recordings(root):
        starts = [r for r in rows if r.wearer]
        outside = [r for r in rows if not r.wearer]
        # One second is equivalent to infinite here since the test is strict.
        waits = [int(r.marks[1])-int(r.start) if len(r.marks)>1 else ct.HZ for r in outside]
        ticks,hits = [],[]
        for i,r in enumerate(starts):
            end = int(r.end)
            if end+ct.LIMIT>frames:
                continue
            returning = int(starts[i+1].start) if i+1<len(starts) else frames+1
            for c in range(end+ct.STEP,min(returning,end+99*ct.STEP),ct.STEP):
                ticks.append([(j,c-int(o.start)) for j,o in enumerate(outside)
                              if 0<c-int(o.start)<=ct.HZ])
                hits.append(int(returning<=c+ct.STEP))
        yield key,waits,ticks,np.array(hits,int)


def flags(waits,ticks,order):
    return np.array([any(waits[order[j]]<age for j,age in active)
                     for active in ticks],int)


def probability(waits,active):
    survive = Fraction(1)
    for i,age in enumerate(sorted((a for j,a in active),reverse=True)):
        available = sum(w>=age for w in waits)-i
        if available<=0:
            return Fraction(1)
        survive *= Fraction(available,len(waits)-i)
    return 1-survive


def interval(waits,ticks,prob,coef):
    n = len(waits)
    ix = np.array([i for i,p in enumerate(prob) if 0<p<1],int)
    if not len(ix):
        obs = flags(waits,ticks,range(n))
        np.testing.assert_array_equal(obs,np.array(prob,float))
        return np.array([obs,obs]),0.
    # Assign duplicate values as separate columns. Include unused rows.
    dim = n*n+len(ix)
    mat = np.zeros((2*n+2*len(ix),dim))
    for j in range(n):
        mat[j,j*n:(j+1)*n] = 1
        mat[n+j,j:n*n:n] = 1
    for k,b in enumerate(ix):
        a = 2*n+2*k
        for j,age in ticks[b]:
            for l,wait in enumerate(waits):
                if wait<age:
                    mat[a:a+2,j*n+l] = 1
        mat[a,n*n+k] = -1
        mat[a+1,n*n+k] = -len(ticks[b])
    eq = np.ones(2*n)
    limits = LinearConstraint(mat,np.r_[eq,np.tile([0,-np.inf],len(ix))],
                              np.r_[eq,np.tile([np.inf,0],len(ix))])
    solutions,err = [],0.
    for direction in [1,-1]:
        cost = np.r_[np.zeros(n*n),coef[ix]*direction]
        opt = milp(cost,integrality=np.ones(dim),bounds=Bounds(0,1),
                   constraints=limits,options={'mip_rel_gap':0.0})
        assert opt.success,opt.message
        sol = np.rint(opt.x).astype(int)
        assert max(abs(opt.x-sol))<1e-6
        order = sol[:n*n].reshape((n,n))
        assert (order.sum(0)==1).all() and (order.sum(1)==1).all()
        chosen = flags(waits,ticks,np.argmax(order,axis=1))
        np.testing.assert_array_equal(chosen[ix],sol[n*n:])
        assert all(0<p<1 or c==p for p,c in zip(prob,chosen,strict=True))
        attained = direction*(chosen[ix]@coef[ix])
        err = max(err,abs(attained-opt.fun),abs(attained-opt.mip_dual_bound))
        assert err<1e-7
        solutions.append(chosen)
    return np.array(solutions),err


def check():
    for n in range(7):
        # Ties, equality at the cutoff, empty windows, repeated appearances
        # and overlapping warning windows, with both signs in the score.
        waits = [1,2,2,4,7,1][:n]
        ticks = [[(j,age-j) for j in range(n) if 0<age-j<=7] for age in range(14)]
        scores = np.array([(-1)**i*(i+1)/10 for i in range(len(ticks))])
        probs = [probability(waits,active) for active in ticks]
        brute = np.array([flags(waits,ticks,p) for p in permutations(range(n))])
        np.testing.assert_allclose(np.array(probs,float),brute.mean(0),atol=1e-14,rtol=0)
        bounds,_ = interval(waits,ticks,probs,scores)
        values = brute@scores
        np.testing.assert_allclose(bounds@scores,[values.min(),values.max()],atol=1e-12,rtol=0)
    print('check exhaustive n=0..6 on 14 clocks each')


def data(root):
    x,y,clips,absent = ct.transfer(root)
    z = y[:,0]
    batches = {}
    total = 0
    for key,waits,ticks,hits in rebuild(root):
        loc = np.flatnonzero(clips==key)
        np.testing.assert_array_equal(hits,z[loc])
        original = flags(waits,ticks,range(len(waits)))
        np.testing.assert_array_equal(original,x[loc,10]>0)
        np.testing.assert_array_equal([bool(t) for t in ticks],x[loc,12]>0)
        probs = [probability(waits,tick) for tick in ticks]
        batches[key] = loc,waits,ticks,probs
        total += len(loc)
    assert len(batches)==17 and total==len(z)==3466 and absent.sum()==784
    assert z.sum()==166 and z@(x[:,10]>0)==28
    print('check original flags outcomes bins no-return hits warned',total,absent.sum(),
          int(z.sum()),int(z@(x[:,10]>0)))
    return x,z,batches


def evaluate(label,train,y,x,z,batches):
    gains,beta = ct.scores(train,y,x,z)
    w = ct.cu.fit(train[:,:11],y)
    ref = ct.cu.fit(train[:,:10],y)
    def ll(pred):
        return -np.logaddexp(0,(1-2*z)*pred)
    baseline = ll(x[:,:10]@ref)
    zero = ll(x[:,:10]@w[:10])-baseline
    coef = ll(x[:,:10]@w[:10]+w[10]*log(2))-baseline-zero
    np.testing.assert_allclose(zero+coef*(x[:,10]>0),gains['Q'],rtol=0,atol=1e-11)
    assert np.isfinite(coef).all() and abs(beta['Q']-w[10]*log(2))<1e-10
    if label=='full':
        np.testing.assert_allclose([gains[a].sum()/len(z[z>0]) for a in ('Q','D','P')],
                                   [.03876,.00700,.07012],rtol=0,atol=5.1e-6)
    print('fit',label,'bins',len(y),'step',f"{beta['Q']:.9f}")
    files = {}
    error = 0.
    for key,(loc,waits,ticks,probs) in batches.items():
        sol,err = interval(waits,ticks,probs,coef[loc])
        error += err
        p = np.array(probs,float)
        vary = np.array([0<q<1 for q in probs],bool)
        actual = gains['Q'][loc].sum()
        mean = zero[loc].sum()+p@coef[loc]
        low,high = zero[loc].sum()+sol@coef[loc]
        assert low-1e-8<=min(actual,mean)<=max(actual,mean)<=high+1e-8
        files[key] = np.array([len(loc),z[loc].sum(),vary.sum(),z[loc][vary].sum(),
                              actual,mean,low,high,gains['D'][loc].sum(),gains['P'][loc].sum()])
        print('file',key,'rows',len(waits),'ticks with multiple openings',
              sum(len(t)>1 for t in ticks),'raw',*(f'{v:.8f}' for v in files[key]))
    print('check',label,'summed_solver_error',f'{error:.3g}')
    assert error<1e-6
    by_date = defaultdict(lambda:np.zeros(10))
    for key,a in files.items():
        by_date[ct.DATES[key[:6]]] += a
    total = sum(files.values())
    for name,v in [('pool',total),*sorted(by_date.items())]:
        print('gains',label,name,*map(int,v[:4]),*(f'{s/v[1]:.8f}' for s in v[4:]))
    loo = [((total[5]-v[5])/(total[1]-v[1]),key) for key,v in files.items()]
    print('omit',label,'min max',*min(loo),*max(loo))
    support = total[3]>=10 and len(by_date)==2 and min(a[3] for a in by_date.values())>=3
    ratio = total[5]/total[4]
    kept = ratio>=.8 and min(a[5] for a in by_date.values())>0 and min(loo)[0]>0
    print('bounds',label,'worst_above_base',bool(total[6]>0),'worst_above_D',
          bool(total[6]>total[8]),'best_reaches_P',bool(total[7]>=total[9]))
    print('decision',label,'fraction',f'{ratio:.6f}','support',bool(support),
          'prediction',bool(kept),'inconclusive' if not support else ('pass' if kept else 'failed'))


def main(folder,may):
    check()
    x,z,batches = data(may)
    train,y,days = ct.training(folder)
    print('columns bins hits variable_bins variable_hits Q mean min max D P')
    for key,keep in [('full',np.ones(len(y),bool)),('noMarch2',days!=ct.cu.BIG)]:
        evaluate(key,train[keep],y[keep,0],x,z,batches)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
