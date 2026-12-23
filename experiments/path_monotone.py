"""PS-02. Same arguments as path_strength.py."""
from path_strength import reconstruct,load,check,Path,sys
from scipy.optimize import linprog
import numpy as np

def ceiling(rows,x):
    # Group positive duration changes. Inactive cases still count in denominators.
    day = np.array([r.day for r in rows])
    days = np.unique(day)
    weights = np.array([(day==d)/sum(day==d) for d in days])
    pos = x>0
    values,ix = np.unique(x[pos],return_inverse=True)
    w = weights[:,pos]
    mean = w.mean(axis=0)
    omit = (w.sum(axis=0)-w)/(len(days)-1)
    b = np.array([r.y-r.m for r in rows])[pos]
    a = np.array([1-r.m for r in rows])[pos]
    assert min(a)>0
    k,n = len(values),len(a)
    # Independent DP and single threshold envelope.
    grid = np.unique(np.clip(np.r_[0,1,b/a],0,1))
    gain = mean[:,None]*(abs(b[:,None])-abs(b[:,None]-a[:,None]*grid))
    by = np.zeros((k,len(grid)))
    np.add.at(by,ix,gain)
    threshold = by[::-1].cumsum(axis=0).max()
    dp = np.zeros(len(grid))
    for row in by: dp = row+np.maximum.accumulate(dp)

    # Variables f at unique positive durations, absolute errors, minimum omission gain.
    F,E,Z = np.split(np.eye(k+n+1),[k,k+n])
    update = F[ix]*a[:,None]
    lhs = np.vstack([F[:-1]-F[1:],update-E,-update-E,omit@E+Z])
    rhs = np.r_[np.zeros(k-1),b,-b,omit@abs(b)]
    box = [(0,1)]*k+[(0,None)]*n+[(None,None)]
    def solve(obj,require=False):
        lim = box[:-1]+[(1e-8,None)] if require else box
        fit = linprog(obj,A_ub=lhs,b_ub=rhs,bounds=lim,method='highs',
                      options={'primal_feasibility_tolerance':1e-10,'dual_feasibility_tolerance':1e-10})
        if require and fit.status==2: return None
        assert fit.success,fit.message
        frac = fit.x[ix]
        diff = abs(b)-abs(b-a*frac)
        return float(mean@diff),float(min(omit@diff)),frac
    top,_,frac = solve(mean@E)
    assert abs(top-dp.max())<1e-8 and threshold<=top+1e-8
    worst = solve(-Z[0])[1]
    joint = solve(mean@E,True)
    print('eligible',n,'threshold %.10f DP %.10f LP %.10f worst %.10f'%(threshold,dp.max(),top,worst),
          'joint ceiling',None if joint is None else round(joint[0],10),
          'positive at LP',sum(frac>1e-8),len(set(day[pos][frac>1e-8])))
    return top

if __name__=='__main__':
    file,*dirs = map(Path,sys.argv[1:])
    rows = reconstruct(*load(file,dirs))
    check(rows)
    a,b = [np.array([getattr(r,field) for r in rows]) for field in ('da','db')]
    for label,x in [('A',a),('B',b),('ms',np.round(a,3)),('deadband',np.where(a>.01600001,a,0))]:
        print(label,end=' ')
        ceiling(rows,x)
