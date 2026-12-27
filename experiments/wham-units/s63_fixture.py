"""S63 engineering fixtures only. The study is generated separately."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_source import render,parameters
from s63_pair_check import verify
from s63_score import diagnostic,targets,scores,grade,blind
from s63_predict import compare,infer,cosine
from s63_check import candidate,margins,paired
from s61_predict import axis


def main():
    wave,info,_=render(24)
    t,z,_,_,_,p=parameters(24)
    check=verify(24,wave,info,p.tolist())
    # A forbidden carrier move must be detected even though it preserves spectra.
    bad=wave.copy()
    k=0
    dst=t[k]
    src=t[p[0,k]]
    bad[3,0,dst-512:dst+512]=wave[2,0,src-512:src+512]
    try:
        verify(24,bad,info,p.tolist())
    except ValueError:
        pass
    else:
        raise AssertionError('wrong carrier accepted')
    for j in (0,1):
        u,v=z[2+2*j:4+2*j]
        q,w=targets(24,j,u,v)
        m,b=candidate(24,j,u,v)
        members=[]
        for side,val in enumerate((u,v)):
            g=np.outer(val,val)
            a=axis(g)
            members.append((side,'-',1,g,a))
            for mat in (g,g+5*np.outer(z[j],z[j]),np.eye(30),np.zeros((30,30))):
                x=axis(mat)
                l=scores(mat,x,u,q,w)*(1-2*side)
                r=margins(mat,x,side,u,v,m,b)
                assert np.max(abs(l-r))<1.e-8
        _,result,_=diagnostic(24,j,u,v,'Z',members)
        assert result['full']==result['first']==1 and not result['residual']
        miss=members.copy()
        miss[0]=(0,'-',0,None,None)
        _,result,panels=diagnostic(24,j,u,v,'Z',miss)
        assert not result['full'] and not panels.any()
    groups=z[0]
    g=np.outer(groups,groups)
    f=g+.10*np.outer(z[2],z[2])
    assert cosine(g,g,groups) is None
    assert cosine(f,f,groups)>.99
    for diff,expected in [(0,1),(1120,1),(1121,0)]:
        rows=[infer(i,'H',(t+diff*(i==3))*88200,f) for i in range(4)]
        compare(rows,[f]*4)
        paired(rows,[f]*4)
        assert rows[0]['veto']==expected
        r=grade(dict(draw=24,case='X',row=0,view='A',**info[0]),rows[0])
        assert r['ok']==1 and r['final']==1-expected
    print('PASS technical draw 24, sources, 200 assignments, missing member, paired veto, 70 ms boundary',check)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
