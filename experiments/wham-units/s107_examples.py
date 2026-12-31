"""S107 deterministic pre-run fixtures, no archive input."""
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s107_common import K,ARMS,encode,tab
from s107_lock import fit,perm,maps
from s107_extract import weights,grid
from s107_score import interval
from s107_score import metrics,tests,analysis,consistent,tail


def main():
    x=np.arange(30,dtype=float)[:,None]
    y=32*x[:,0]+7
    w,b,z=fit(x,y,1)
    assert abs(w[0]-32/1.01)<1.e-12 and abs(b+w[0]*14.5-y.mean())<1.e-10
    assert abs(z[0]-.01*np.sum((x-14.5)**2))<1.e-12
    for r in (0,1):
        j=perm(0,r)
        assert sorted(j)==list(range(30)) and (j!=np.arange(30)).all()
    for bank in K:
        perms=maps(bank)
        assert (perms!=np.arange(30)).all()
        assert (np.sort(perms,axis=1)==np.arange(30)).all()
        for k in K[bank]:
            ticks=grid(k)
            peaks=ticks[[10,70,400]]+2314321
            d,s=weights(ticks,peaks)
            assert np.max(abs(d.sum(1)))<1.e-13 and np.max(abs(s.sum(1)-2))<1.e-13
            assert abs((s@np.ones(459))[0]-2)<1.e-13
            assert min((s+d).min(),(s-d).min())>=-1.e-14
    u=(x-x.mean())**2
    xy=np.hstack([x,u])
    v,inter,lam=fit(xy,y,1)
    assert abs(v[0]-w[0])<1.e-12 and abs(v[1])<1.e-12 and lam[0]==z[0]
    v2,c,_=fit(xy*[1,17],y,1)
    assert np.allclose(v2*[1,17],v) and abs(c-inter)<1.e-10
    assert interval(list(range(24)))==(7,6.,17.)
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
    p={(a,k):y*dict(H=1.,B=1.2,M=1.2,P=1.3,V=0.,D=2.,E=.5,U=.999,T=0.)[a] for a in ARMS for k in K[99]}
    rows,gates=analysis(y,p,[])
    assert gates['central_transfer'] and gates['codec_advantage'] and gates['fine_increment'] and gates['broad_gain']
    assert len(rows['tests'])==36 and len(rows['summary'])==270 and len(rows['stability'])==27
    assert encode(gates) and all(tab(rows[name]) for name in rows if name!='noise')
    assert not analysis(y,p,[dict(eligible=1)])[1]['central_transfer']
    p['H',3]=-y
    assert not analysis(y,p,[])[1]['central_transfer']
    print('PASS S107 regression, complementary windows, permutation, signed flags and sharp-null fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
