"""Analytic fixtures and artificial signals only. No S108 data access."""
from pathlib import Path
import sys,math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s109_score as s

def main():
    x=np.linspace(-.91,.96,30)
    z=np.sign(x)
    t=np.tanh(40*x)
    h=.7*x-1.3*t
    levels=np.array([x,t,h,z,x,x,t,z,h])
    matrices=levels[:,:,None]*levels[:,None,:]
    nuisance=x[:,None]+x[None,:]+np.eye(30)
    batch=np.stack([matrices,matrices+nuisance])
    batch=np.stack([batch,batch*3])
    score,f=s.evaluate(batch,x)
    assert score.shape==(2,13,5)
    assert np.max(abs(score[0]-score[1]))<1.e-10
    assert np.max(abs(score[:,[0,1,2,4,5,6,8],3]))<1.e-10
    assert score[0,3,3]>0 and abs(score[0,3,4]-f['res_bound']/f['s_norm'])<1.e-10
    assert abs(score[0,0,0]-score[0,0,1])<1.e-10 and score[0,0,0]>.5
    reversed_score,_=s.evaluate(batch[::-1,:,:,::-1,::-1],x[::-1])
    assert abs(reversed_score-score).max()<1.e-10
    a,_,_=s.parts(x)
    assert abs(a[0]@s.unit(s.center(matrices[3]))-score[0,3,0])<1.e-10
    sample=np.zeros((24,5))
    sample[:18,3]=.007
    assert s.record(sample)['flag']
    sample[17,3]=0.
    assert not s.record(sample)['flag']
    sample[:,3]=.00499
    assert not s.record(sample)['flag']
    for bad in [np.ones(30),np.zeros(30)]:
        try:
            s.parts(bad)
        except AssertionError:
            continue
        raise ValueError('degeneracy accepted')
    assert .98<s.reference()<1.
    rows=s.oracle(0,[dict(cosine=0.) for i in range(48)])
    assert abs(rows[0]['separation']/rows[3]['separation']-math.sqrt(2))<1.e-10
    print('PASS S109 continuous, step, permutation, thresholds, power and degeneracy fixtures')

if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
