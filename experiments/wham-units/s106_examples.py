"""S106 deterministic pre-run fixtures, no archive input."""
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s106_common import K,ARMS,encode,tab
from s106_lock import fit,perm
from s106_score import metrics,tests,analysis,consistent,tail


def main():
    x=np.arange(30,dtype=float)[:,None]
    y=32*x[:,0]+7
    w,b,z=fit(x,y)
    assert abs(w[0]-32/1.01)<1.e-12 and abs(b+w[0]*14.5-y.mean())<1.e-10
    assert abs(z-.01*np.sum((x-14.5)**2))<1.e-12
    for r in (0,1):
        j=perm(0,r)
        assert sorted(j)==list(range(30)) and (j!=np.arange(30)).all()
    t=np.array([-250.,-125.,-50.,25.,125.,500.])
    good=metrics(t,t)
    assert good['central']==4 and good['signed_hit']==4 and good['auc']==1
    assert metrics(t,-t)['auc']==0 and metrics(t,np.ones(6))['auc']==.5
    assert metrics(t,np.ones(6)*126)['signed_precision'] is None
    assert consistent(t,t,-t)['both']==0
    assert tail(3,4)==.3125
    y=np.tile([-62.,50.,-176.,182.,-2300.,1200.],(24,2,4,5))
    s,f=tests(y[:,:,3],y[:,:,3])
    assert s['n']==480 and f['n']==960 and s['passed']==f['passed']==1
    p={(a,k):y*dict(H=1.,D=2.,J=1.1,K=.5,U=.999,T=0.,V=0.)[a] for a in ARMS for k in K[99]}
    rows,gates=analysis(y,p,[])
    assert gates['central_transfer'] and gates['increment']
    assert len(rows['tests'])==28 and len(rows['summary'])==210 and len(rows['stability'])==21
    assert encode(gates) and all(tab(rows[name]) for name in rows if name!='noise')
    assert not analysis(y,p,[dict(eligible=1)])[1]['central_transfer']
    p['H',3]=-y
    assert not analysis(y,p,[])[1]['central_transfer']
    print('PASS S106 regression, permutation, signed flags and sharp-null fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
