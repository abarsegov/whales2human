"""CT-02. python -IB two_click_age.py CU_DATA MAY_DATA."""
from bisect import bisect_left
from math import log
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0,str(Path(__file__).resolve().parent))
from two_click_transfer import cu, recordings, transfer, DATES, STEP, HZ, LIMIT


def history(starts, pulses, c, unit, x):
    """Age index 0 if absent, otherwise 1..20 at 50 ms resolution."""
    a,b,d = [bisect_left(starts, c-u*unit) for u in (0,1,2)]
    def visible(i,j,cut):
        return any(len(r)>1 and r[1]<cut for r in pulses[i:j])
    check_flags = (visible(b,a,c),visible(d,b,c-unit),a>b)
    np.testing.assert_array_equal(x[10:]>0,check_flags)
    age = 0 if a==b else 1+(20*(c-int(starts[a-1]))-1)//unit
    assert 0<=age<=20 and (age>0)==(a>b)
    return [a-b,b-d,age]


def development(root):
    detail = []
    features,late,dates,full = cu.grid(root,detail)
    line,early = np.array(detail,int).T
    ticks = np.rint(np.expm1(features[:,14])/.3).astype(int)
    keep = full & (ticks<=98)
    x = features[keep][:,[13,14,15,0,1,2,3,5,6,7,10,11,12]]
    y = early[keep].astype(float)
    waits,idx,targets,streams = cu.roster(root)
    by_line = {w['line']:w for w in waits}
    h = []
    for row,j,k,e,l in zip(x,line[keep],ticks[keep],y,late[keep],strict=True):
        w = by_line[j]
        s = streams[w['tag']]
        c = idx[j]['end']+int(k)*cu.LAG
        gap = targets[j]-c if w['event'] else 100*cu.U
        assert gap>0 and (gap<=cu.LAG)==e and (cu.LAG<gap<=2*cu.LAG)==l
        h.append(history(s.other,s.pulses,c,cu.U,row))
    assert (len(x),sum(y),sum(late[keep]))==(15724,847,857)
    return x,y,dates[keep],np.array(h,int)


def may(root):
    x,z,files,_ = transfer(root)
    h = []
    for key,frames,rows in recordings(root):
        own = [r for r in rows if r.wearer]
        pulses = [r.marks for r in rows if not r.wearer]
        starts = [int(p[0]) for p in pulses]
        for j,p in enumerate(own):
            if frames<p.end+LIMIT:
                continue
            gap = own[j+1].start-p.end if j+1<len(own) else LIMIT+1
            n = min(98,(gap-1)//STEP)
            for k in range(1,n+1):
                i = len(h)
                assert key==files[i] and abs(x[i,1]-np.log1p(.3*k))<1e-12
                assert (gap<=(k+1)*STEP)==z[i,0] and ((k+1)*STEP<gap<=(k+2)*STEP)==z[i,1]
                h.append(history(starts,pulses,p.end+k*STEP,HZ,x[i]))
    assert len(h)==len(x)==3466 and tuple(z.sum(0))==(166,164)
    return x,z[:,0],files,np.array(h,int)


def matrix(x,h,res):
    if res=='P':
        return np.column_stack([x[:,:10],x[:,12]])
    m = 1000//res
    age = (h[:,2]+res//50-1)//(res//50)
    return np.column_stack([x[:,:10],np.log1p(h[:,:2]),age[:,None]==np.arange(1,m+1)])


def ll(a,y,b,z):
    v = cu.fit(a,y)
    # Independent objective and general numerical optimizer with analytic gradient.
    def loss(w):
        r = a@w
        signed = 1-2*y
        return (np.logaddexp(0,r*signed).sum()+w[1:]@w[1:]/2,
                a.T@(signed*expit(signed*r))+np.r_[0.,w[1:]])
    result = minimize(loss,np.zeros(a.shape[1]),jac=True,method='BFGS',
                      options={'gtol':1e-7,'maxiter':500})
    err = np.max(abs(expit(b@v)-expit(b@result.x)))
    grad = np.max(abs(result.jac))
    assert grad<1e-4 and err<1e-5,(result.message,grad,err)
    score = -np.logaddexp(0,(1-2*z)*(b@v))
    return score,v[-1]*log(2),err,grad


def overlap_rows(dates,z,h,q):
    ages = (h[:,2]+1)//2
    overlap = np.zeros(len(q),bool)
    for d in sorted(set(dates)):
        for age in range(1,11):
            rows = (dates==d)&(ages==age)
            cells = [rows&~q,rows&q]
            active = all(m.any() for m in cells)
            if active:
                overlap |= rows
            print('cell',d,age*100,'rows',*[m.sum() for m in cells],
                  'hits',*[int(z[m].sum()) for m in cells],'overlap',active)
    return overlap


def main(train_root,may_root):
    x,y,day,h = development(train_root)
    t,z,files,u = may(may_root)
    dates = np.array([DATES[key[:6]] for key in files])
    groups = {'pooled':np.ones(len(z),bool)}
    groups.update({d:dates==d for d in sorted(set(dates))})
    q = t[:,10]>0
    overlap = overlap_rows(dates,z,u,q)
    support = True
    for name,m in groups.items():
        counts = [int(z[overlap&m&flag].sum()) for flag in (~q,q)]
        print('support',name,'overlap bins',(m&overlap).sum(),'hits Q absent present',*counts)
        support &= min(counts)>=(10 if name=='pooled' else 1)
    passed = True
    comparison = {}
    maxerr = maxgrad = 0
    for res,omit,col in [(100,None,10),(100,None,11),(50,None,10),
                         (100,cu.BIG,10),('P',None,10)]:
        a,b = matrix(x,h,res),matrix(t,u,res)
        keep = day!=omit
        base,_,err1,g1 = ll(a[keep],y[keep],b,z)
        add,coef,err2,g2 = ll(np.column_stack([a,x[:,col]])[keep],y[keep],
                             np.column_stack([b,t[:,col]]),z)
        maxerr,maxgrad = max(maxerr,err1,err2),max(maxgrad,g1,g2)
        diff = add-base
        arm = {10:'Q',11:'D'}[col]
        print('coef',res,omit,arm,f'{coef:.8f}')
        gains = {}
        for name,m in groups.items():
            gains[name] = diff[m].sum()/z[m].sum()
            print('gain',res,omit,arm,name,f'{gains[name]:.8f}',
                  'nats overlap other',f'{diff[m&overlap].sum():.8f}',f'{diff[m&~overlap].sum():.8f}')
        if res==100 and omit is None:
            comparison[arm] = gains['pooled']
            if arm=='Q':
                loo = [(diff[files!=f].sum()/z[files!=f].sum(),f) for f in sorted(set(files))]
                print('range drop one',*min(loo),*max(loo))
                passed &= min(gains.values())>0 and min(loo)[0]>0
        elif res!='P':
            passed &= gains['pooled']>0
    passed &= comparison['Q']>=.005 and comparison['Q']>comparison['D']
    print('check max probability difference, BFGS gradient',maxerr,maxgrad)
    print('decision overlap',support,'score rule',bool(passed),'pass',bool(passed and support))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
