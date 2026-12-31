"""Calibration fixtures only, no archive or physical paths opened."""
from pathlib import Path
import numpy as np
import sys
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s139_fit import P,CODE,cycle,constant,regression,standard
from s139_score import flags,score
from s139_verify import event,optimum,solve,kernel


def main():
    for n in CODE:
        if n.endswith('.py'):
            compile((P/n).read_bytes(),n,'exec')
    target=np.array([0.,.125,.125,.125,.125,.125])
    pred=np.array([[0,0,0,0],[0,0,0,0],[.375,.125,.125,.125],
                   [.125,-.125,.125,.375],[.125,.125,.125,.125],[.1,.1,.1,.3749999]])
    bits,worst,err=flags(pred,target)
    assert bits['ok'].tolist()==[True,True,False,False,True,True]
    assert bits['signed'].tolist()==[False,False,False,False,True,True]
    assert bits['conflict'].sum()==1 and bits['short_miss'].sum()==1 and bits['rendering'][3]
    for i,t in enumerate(target):
        assert event(pred[i],t)[0]=={k:v[i] for k,v in bits.items()}
    seq=cycle()
    assert len({int(i) for i in seq})==12
    j=0
    for i in range(12):
        j=seq[j]
        assert (j==0)==(i==11)
    for v,w in [([0,.5],0.),([5,1,1.25,4.875],1.125),([2,0,.1,.4,.5],.2)]:
        assert constant(np.array(v))==optimum(np.array(v))==w
    y=np.ones((12,2,2,30))
    data=np.ones((8,12,2,2,30,4))
    data[0,0,1,1,17,2]=1.25
    rows=score(data,y)
    s=rows['summary'][1]
    assert s['ok']==719 and s['paths']==23 and s['A']==720 and s['F']==719 and s['short_miss']==1
    assert rows['gates']==dict(usable=True,H=dict(B=True,I=False),passed=False)
    data.fill(1.)
    data[5,0,0,:,:18,0]=0
    assert score(data,y)['gates']['passed']
    data[5,0,0,0,18,0]=0
    assert not score(data,y)['gates']['usable']
    # Both training columns of labels, repeated rows and a held-only shift.
    x=np.array([[1.,2.],[3.,0.],[1.,2.],[0.,0.],[1.,0.],[11.,1.]])
    train=standard(x,4)
    y=np.array([[1.,2.],[0.,3.],[1.,2.],[-1.,0.]])
    first=regression(train,y)
    off,w=solve(train[:4],y)
    assert np.max(abs(first-(kernel(train[4:],train[:4])@w+off)))<1.e-11
    x[-1]*=10
    assert np.array_equal(standard(x,4)[:-1],train[:-1])
    assert np.max(abs(regression(standard(x,4),y)[0]-first[0]))<1.e-12
    print('PASS S139 strict tolerance, signs, views, paths, gates, constants, cycle and independent kernel fixtures')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
