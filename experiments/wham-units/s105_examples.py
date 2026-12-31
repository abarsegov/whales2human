"""S105 deterministic tests only. No study seed is drawn."""
from pathlib import Path
import itertools,math,sys
import numpy as np
from scipy.integrate import quad
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s105_oracle as s


def main():
    assert abs(quad(s.smooth,0,1)[0]-1)<1.e-11
    assert abs(quad(lambda x:x*s.smooth(x),0,1)[0]-.5)<1.e-11
    q=quad(lambda x:s.smooth(x)**2,0,1)[0]
    assert 1.00979<q<1.00980
    assert np.array_equal(s.observe(np.array([-1.,-.025,-.01,.01,.025,1.]),'F'),[0,1,1,2,2,3])
    assert np.array_equal(s.observe(np.array([-1.,-.025,0.,.025,1.]),'Z'),[0,1,1,1,2])
    assert np.array_equal(s.observe(np.array([-1.,-.00625,-.003,.003,.00625,1.]),'R'),[0,79,80,80,81,160])
    assert np.array_equal(s.MOM['R'][0,:,80],[0,1])
    for c in 'FZB':
        mass=np.diff(s.EDGES[c])/2
        ids=np.array(list(itertools.product(range(len(mass)),repeat=3))).T
        for j in (0,1):
            p=np.exp(s.logprob(c,ids,j))*np.prod(mass[ids],axis=0)
            assert min(p)>0 and abs(sum(p)-1)<1.e-11
            if c=='B':
                a,b,d=ids*2-1
                assert abs(p@(a*b)+.8)<1.e-11
                assert abs(p@(a*d)-.64*[1,q][j])<1.e-11
                assert np.allclose(p,(1-.8*b*(a+d)+.64*[1,q][j]*a*d)/8,atol=1.e-12,rtol=0)
    assert np.max(abs(s.llr(np.array(list(itertools.product([-.35,.7],repeat=2))).T,'B')))<1.e-11
    x=np.linspace(-1.,1.,30).reshape(6,5)
    for c in s.CHANNELS:
        for y in (-x,x[::-1]):
            assert np.max(abs(s.llr(x,c)-s.llr(y,c)))<1.e-11
        assert np.max(abs(s.llr(x[:1],c)))<1.e-12
    # With a flat score the NP bracket remains conservative even with an atom at the cutoff.
    v=np.ones(100)
    assert s.detection(v,v,0)==(0,1)
    assert s.detection(2*v,v,0)==(1,1)
    assert s.detection(-v,v,0)==(0,0)
    assert s.detection(np.arange(100.),np.arange(100.),0,0)==(.05,.06)
    assert s.null(np.array([1,2,2,1,3,3]))==.5
    assert s.label(.8,.9)=='achievable' and s.label(.6,.8)=='unresolved'
    assert s.label(.5,.79)=='excluded'
    mock=np.zeros((2,5,4,200))
    mock[0,0]=math.log(3)
    mock[1,0]=-math.log(3)
    data,nulls=s.analyze(mock)
    assert abs(data[0]['single']-.75)<1.e-12 and abs(data[0]['pair']-.9)<1.e-12
    assert data[-1]['pair']==.5 and len(data)==20 and len(nulls)==10
    print('PASS S105 analytic fixtures, likelihood, quantization and tie checks')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
