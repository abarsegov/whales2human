"""S93 unit tests. Artificial moments and scores only."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s93_lock import sd,nearest,S,STEP,K,ARMS,DETECTOR,acoustic
from s93_score import row,gate,DIAG
from s93_verify import independently_count,lower
from s93_raw import edges,wave


def main():
    assert ARMS=='HDJKUEWA' and ''.join('wa'[i] for i in DETECTOR)=='wwaaaawa'
    p=np.array([[0,0,0,0,0],[0,0,1,0,0],[1,0,0,0,1],[1,1,1,1,1]],float)
    np.testing.assert_allclose(sd(p),[0,0,2*768/44.1,np.sqrt(2)*768/44.1])
    np.testing.assert_allclose(sd(p),sd(p*71))
    for k in K:
        t=np.array([(24000-160*k)*S+128*STEP+STEP//2+j for j in (-1,0,1)])
        ix,res=nearest(t,k)
        assert np.array_equal(ix,edges(t,k)[:,:-1])
        assert ix[0,2]==ix[1,2]==ix[2,2]-1 and res[1]==STEP//2
        x=np.cos(np.arange(160000)*1.7)+np.sin(np.arange(160000)*.3)
        tick=np.array([50000,61500])*S
        np.testing.assert_allclose(acoustic(x,tick,k),wave(x,tick,k),atol=1.e-8)
    u=np.r_[np.ones(7)/1024,np.ones(8)/4,-np.ones(7)/1024,-np.ones(8)/4]
    x=np.tile((abs(u)>.01).astype(int),(8,1))
    ids=[np.arange(30),np.arange(29,-1,-1)]
    for y in (x,-x,x*0,x+2*np.arange(8)[:,None]):
        shuffled=np.stack([y[v,ids[v%2]] for v in range(8)])
        assert row(y,u)==independently_count(shuffled,ids,u)
    assert row(x,u)['perfect']==row(x,u)['passed']==row(x,u)['all_signs']==1
    assert row(-x,u)['all']==0 and row(x*0,u)['ties']==7168
    assert row(x*0,u)['min2']==112 and row(x*0,u)['strict']==0
    z=row(x+2*np.arange(8)[:,None],u)
    assert z['diag_pass']==1 and z['passed']==0 and z['strict']==0
    delta=np.zeros((112,8,8),int)
    delta[:56]=1
    assert gate(delta,DIAG)==(1,168,56)
    delta[-1,0,0]=-1
    assert gate(delta,DIAG)==(0,167,56)
    assert lower(20)>.5 and lower(0)==0
    print('PASS S93 fixtures width, phase ties, native, order, shuffle, shift, equality and cutoffs')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
