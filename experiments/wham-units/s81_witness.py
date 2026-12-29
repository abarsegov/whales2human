"""S81. Pre-panel witnesses for local geometry, orientation, identity and thresholds."""
import sys,itertools,copy
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s81_source import parameters
from s81_distance import choose,choices
from s81_compare import (consistency,align,score_one,improvement,qualify,TRI,LINEAR,
                          NULL,ARMS,MODES,CASES,middle,compare)
from s81_reference_middle import quartets,farthest


def gram(x):
    y=x-x.mean(0)
    g=y@y.T
    return g/np.linalg.norm(g)


def main():
    ids=np.arange(30)
    rng=np.random.default_rng(8100)
    u=parameters(24,0)[1][2]
    rev=np.sign(u)-u
    a=choose(gram(u[:,None]))
    b=choose(gram(rev[:,None]))
    assert np.array_equal(a,middle(-u)) and np.array_equal(b,middle(rev))
    assert (a!=b).sum()==3150 and consistency(a)==quartets(a)==(27405,27405)
    for c,x in [('Rank',a),('Reverse',b),('RBack',a),('RPhase',a)]:
        v=dict(case=c,complete=1)
        score_one(v,x,x,ids,u)
        assert (v['pure'],v['mixed'],v['opposite'],v['total'],v['ordered'])==(910,3150,0,4060,1)
        v=dict(case=c,complete=1)
        score_one(v,b if x is a else a,x,ids,u)
        assert (v['pure'],v['mixed'],v['opposite'],v['ordered'])==(910,0,3150,0)
    for x in [rng.normal(size=(30,7)),np.eye(30),np.sign(u)[:,None],u[:,None]]:
        g=gram(x)
        v=choose(g)
        assert np.array_equal(v,farthest(g))
        assert consistency(v)==quartets(v)
        order=rng.permutation(30)
        assert np.array_equal(v,align(choose(gram(x[order])),order))
        if x.shape[1]==7:
            assert 0<consistency(v)[1]<27405
        if x.shape[1]==30 or len(np.unique(x))==2:
            assert np.all(v==-1) and consistency(v)==(0,0)
    assert choose(gram(np.array([[1.],[4.],[2.]]))).tolist()==[2]
    assert choose(gram(np.array([[1.],[1.],[2.]]))).tolist()==[-1]
    assert choose(gram(np.array([[1.],[1.+1.e-12],[2.]]))).tolist()==[-1]
    assert choose(gram(np.array([[1.],[1.+1.e-6],[2.]]))).tolist()==[1]
    raw=choices(dict(ptr=np.r_[0,9,9,np.full(8062,909)],g=np.r_[gram(np.array([[1.],[4.],[2.]])).ravel(),gram(u[:,None]).ravel()]))
    assert len(raw['ptr'])==8065 and tuple(raw['ptr'][:4])==(0,1,1,4061)
    assert np.array_equal(raw['values'][1:],a)
    for ok,w,c,t in itertools.product([0,1],[0,1],[202.875,203],[202.75,203]):
        assert improvement(ok,w,c,t)==int(ok+w==2 and min(c,t)>=203)
    sample=dict(control=True)
    xx={a:{'V4':dict(order=20,direct=20,both=20)} for a in ARMS}
    ts={a:{'V4':{c:dict(complete=20,ordered=1) for c in NULL}} for a in ARMS}
    report=dict(cross=xx,totals=ts,gates=sample)
    axis=copy.deepcopy(report)
    axis['cross']['H']['V4']['both']=19
    stats={a:{'V4':dict(margin=20)} for a in ARMS}
    out=qualify(report,axis,stats)
    assert out['H']['loss'] and not out['D']['loss'] and not out['shared']['loss']
    stats['H']['V4']['margin']=19
    assert not qualify(report,axis,stats)['H']['loss']
    report['totals']['U']['V4']['Flat']['ordered']=2
    assert not qualify(report,axis,stats)['control']
    print('PASS S81 local, near tie, permutation, quartet and decision witnesses')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
