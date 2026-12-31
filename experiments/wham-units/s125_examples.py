"""Small constructed examples, no measurement files."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s125_lock import boundaries,vote,fit,halves,orient
from s125_score import evaluate,compare,decide


def main():
    from s125_lock import grouped
    ids=np.arange(40).reshape(2,5,2,2)
    acc=grouped(np.arange(40).reshape(40,1),ids)
    assert acc[:,1,3,0,0].tolist()==[32,34] and acc[:,1,3,1,0].tolist()==[33,35]
    v=np.array([4,3,1,3,8,7,9])
    cuts=boundaries(v)
    assert cuts.tolist()==[3,4,8]
    assert np.searchsorted(cuts,v).tolist()==[1,0,0,0,2,2,3]
    assert vote(np.array([[1,1,0,-1],[-1,1,1,-2]])).tolist()==[0,1,0,-1]
    assert orient(np.array([1,-1]),np.ones(2))==1
    assert orient(-np.ones(2),np.ones(2))==-1
    x=np.ones((24,4,2,30),dtype=int)
    a=x.copy()
    a[:,:,:,0]=0
    b=x.copy()
    b[12:]=-1
    toy=dict(vote=-a,four=x,H=x,L=x,U=x,R=x,T=x)
    for split in [0,1]:
        train,test=halves(split)
        assert len(set(train)|set(test))==24 and not set(train)&set(test)
        params,call,which,p=fit(toy,b,split)
        assert params['h']==(-1 if split==0 else 1)
        assert params['answered']==696 and params['errors']==0
        assert params['rules']['H']['p'][1:]==[.5]*3
        assert (which[:,:,:,:,0]==-1).all() and (p[:,:,:,:,0]==-1).all()
        assert (which[:,:,:,:,1:]==0).all()
        changed=b.copy()
        changed[test]*=-1
        changed[train,:3]*=-1
        copy=fit(toy,changed,split)
        assert params==copy[0] and all(np.array_equal(i,j) for i,j in zip([call,which,p],copy[1:]))
    scores,detail,draws=evaluate(np.array([[0,1],[0,1]]),np.array([[.25,.75],[.25,-1]]),
                                 np.array([[0,1],[0,-1]]),3)
    assert scores['brier']==.0625 and scores['gap']==.25 and scores['coverage']==.75
    assert abs(scores['nll']+np.log(.75))<1e-14 and detail[-1]['observed'] is None
    assert np.array_equal(draws,[.0625,.0625])
    q=np.array([0]*10+[1]*2)
    z=compare(q,np.ones(12),.2,.4)
    assert z['p']==79/4096 and z['tied']==2 and z['passed']
    assert not compare(q,np.ones(12),.39,.4)['passed']
    rows=[dict(panel='I',rule='H',gap=.05) for _ in range(4)]
    tests=[dict(contrast=k,passed=k in ['HK','HT','DK']) for k in ['HK','HT','HD','DK','TK','RK'] for _ in rows]
    assert decide(rows,tests)['primary'] and not decide(rows,tests)['beats_D']
    rows[0]['gap']=.050001
    assert not decide(rows,tests)['primary']
    print('PASS S125 toys, ties, abstentions, error rates, split isolation and gates')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
