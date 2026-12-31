"""S127 small constructed cases. No recorded inputs."""
from pathlib import Path
from itertools import product
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s127_lock import encode_view,basis,classes,forward,table
from s127_score import swaps,integer,locality,assessment
from s119_core import f


def main():
    pri,base=basis()
    assert classes(np.array([-.025,-.05,-.20,-.60,-1.,.01,.03,.07,.3,.61])).tolist()==[0,1,2,3,4,5,6,7,8,9]
    code=np.zeros((2,3),int)
    counts,e,p,mu=table(np.array([[0,1,2],[3,4,5]]),code,4,pri,base)
    assert counts.sum()==6 and np.allclose(e[9],.25) and (p>0).all()
    k=table(np.arange(10),np.zeros(10,int),1,pri,base)[3]
    assert abs(forward(np.tile(k,(30,1)))).max()<1e-13
    x=np.array([-.87,-.014,.014,.87])
    likelihood=np.array([[.9,.1],[.5,.5],[.1,.9],[.2,.8]])
    moment=np.stack([np.sign(x),np.ones_like(x),f(x),f(x)**2],axis=1)
    conditional=likelihood.T@moment/likelihood.sum(0)[:,None]
    paths=np.array(list(product(range(4),repeat=4)))
    for word in product(range(2),repeat=4):
        weight=np.prod(likelihood[paths,list(word)],axis=1)
        expect=[]
        for law in [np.sign(x),f(x)]:
            a=law[paths]
            ratio=np.prod(1-.8*a[:,1:]*a[:,:-1],axis=1)
            expect.append(np.log(np.dot(weight,ratio)/weight.sum()))
        seq=conditional[list(word)]
        assert abs(forward(seq)-expect).max()<1e-12 and abs(forward(seq[::-1])-expect).max()<1e-12
    d=np.array([.5,-.5,.49,-.49,1.5,-1.5])*1e-8
    assert integer(d).tolist()==[1,-1,0,0,2,-2]
    for row in [[1,2,-3,0],[-2,0,1,3],[0]*6,[3,3,-1,5,12,4,-1]]:
        value=np.array(row)
        assert swaps(value)==sum(np.dot(v,value)>=sum(row) for v in product([-1,1],repeat=len(row)))
    assert assessment(np.zeros(12))['p']==1 and assessment(np.ones(12))['passed']
    zeros=np.zeros((2,4,2,30),int)
    l=zeros.copy()
    l[0,0,0,:5]=[-46080,-23041,0,23041,46080]
    y=encode_view(zeros+1,l,l,zeros+1,l)
    assert y.shape==(6,2,4,2,30) and y[2,0,0,0,:5].tolist()==[0,1,2,3,3]
    assert y[3,0,0,0,:5].tolist()==[11,8,2,8,11]
    assert all(v['reject'] for v in locality(y,zeros+1))
    print('PASS S127 examples for hidden states, reversal, bins, ties and swap tails')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
