"""S96 engineering examples only. No study generation."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s96_gap import decision,center,view,TICK,indices
from s96_score import planning,interval,latent_probe


def main():
    x=np.repeat([-1.,1.],15)[:,None]
    a=center(x)
    b=center(-x)
    full=decision(a,b)
    assert full['call'] and full['agree']==60 and full['labels'][0]==full['labels'][1]
    assert decision(a,center(100*x+17))['call']
    three=center(np.repeat([-1.,0.,1.],10)[:,None])
    dense=center(np.linspace(-1,1,30)[:,None])
    assert decision(three,a)['candidates']==[2,1]
    assert not decision(a,dense)['call'] and not decision(three,three)['call']
    assert not decision(a,None)['call'] and center(x*0) is None
    xy=np.column_stack([x,x*0])
    assert not decision(center(xy),center(xy[:,::-1]))['call']
    t=np.arange(30)*200*TICK
    assert view([(t,x),(t+70*TICK,x)],0) is not None
    assert view([(t,x),(t+71*TICK,x)],0) is None
    assert view([(t,x),(t[:-1],x[:-1])],0) is None
    assert view([(t[:9],x[:9])],1) is None
    assert len(np.unique(indices()))==384
    bridge=next(v for v in planning() if v['p']==.01 and v['n']==60)
    assert bridge['necessary_n']==276 and bridge['n_miss_05']==299
    obs=next(v for v in planning() if v['p']==.05 and v['n']==60)
    assert obs['necessary_n']==55 and obs['n_miss_05']==59
    m=[dict(delays=[(4.5*x[:,0]).tolist(),(4.5*x[:,0]).tolist(),np.linspace(-5,5,30).tolist()])]*2
    assert latent_probe(m,0)['recovery'] and not latent_probe(m,2)['call']
    assert interval(0)[0]==0 and interval(24)[1]==1
    print('PASS S96 fixtures two groups, ambiguous, dense, orthogonal, clocks, missing and bound')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
