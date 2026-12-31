"""Pure synthetic fixtures. No archive measurements."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s141_extract import grid,align,measure,weights
from s141_raw import clock,resampled
from s141_common import block
from s141_score import terms,stats,labels,gaps,decision
from s141_verify import effects,signs,flags,verify_stats,COUNTS


def exercise(a,b,c,d,expect):
    z=np.broadcast_to(np.array([a,b,c,d,a,d],dtype=float)[None,None,:,None],(12,60,6,1))
    x=stats(terms(z))
    assert all(abs(x[k]-v)<=1.e-12 for k,v in effects(z).items())
    rule=labels(x['values'],x['weights'],x['K'])
    assert rule==signs(x)==expect
    obj=gaps(z[...,0])
    assert [bool(obj[k][0,0]) for k in COUNTS]==flags(z[0,0,:,0])
    group=[dict(draw=12+i,**x,effect=rule[0],direction=rule[1]) for i in range(12)]
    summary=decision({},x,group)
    convert=lambda v:{k:str(a) for k,a in v.items()}
    verify_stats(z,{},convert(summary),[convert(r) for r in group])
    return x


def main():
    assert exercise(0,0,1,1,('values','neutral'))['values']==1
    assert exercise(0,1,0,1,('weights','neutral'))['weights']==1
    assert exercise(1,1,1,1,('zero','neutral'))['K']==0
    assert exercise(1,-1,-1,1,('zero','neutral'))['interaction']==4
    assert exercise(0,1,-1,0,('mixed','cancel'))['K']==1
    assert exercise(0,1,1,2,('mixed','reinforce'))['K']==-1
    assert exercise(0,0,.5,.5,('values','neutral'))['placement']==.5
    assert labels(2,1,.5)==('values','cancel') and labels(1,2,-.5)==('weights','reinforce')
    assert labels(1.e-7,0,0)==('zero','neutral')
    for n in [9,10]:
        group=[dict(effect='values',direction='cancel')]*n+[dict(effect='mixed',direction='neutral')]*(12-n)
        answer=decision({},dict(values=2.,weights=1.,K=.5),group)
        assert (answer['dominant']=='values')==(answer['pattern']=='cancel')==(n==10)
    a=np.broadcast_to(np.array([0,3])[:,None,None],(2,3,2))
    b=np.broadcast_to(np.array([1,2,4,5])[None,:,None],(3,4,2))
    assert np.array_equal(block(a,b,())[...,0],np.tile(np.arange(6),(3,1)))
    for i in range(2):
        dst,src=grid(i)
        assert np.array_equal(dst,clock(3*i))
        t=dst[[11,124,311]]+np.array([0,63504000,-63504000])
        w=weights(i,t)
        mask=w[2]
        assert mask[1,124] and mask[2,311] and np.array_equal(mask,abs(t[:,None]-dst)<=63504000)
        affine=lambda u:np.column_stack([np.ones(len(u)),u/1411200000])
        x,y=affine(src),affine(dst)
        moved=align(x,i,mask)
        assert np.max(abs(moved-resampled(x,src,dst,mask)))<=1.e-12
        assert np.max(abs(measure(moved,w)-measure(y,w)))<=1.e-12
        assert np.max(abs(measure(y,w)[:,[0,2]]-np.array([0,2])))<=1.e-12
        v=weights(1-i,t)
        for xx,yy,ww,vv,loc in [(x,x,w,v,0),(x,y,w,w,1)]:
            cells=np.stack([measure(q,g) for q in (xx,yy) for g in (ww,vv)],axis=1)
            test=terms(np.concatenate([cells,cells[:,:2]],axis=1))
            assert np.max(abs(test[loc]))<=1.e-12
        invalid=mask.copy()
        invalid[0,[0,-1]]=True
        try:
            align(x,i,invalid)
        except AssertionError:
            pass
        else:
            raise AssertionError('extrapolation')
    print('PASS S141 pure factors, cancellation, reinforcement, interaction, ties, clocks, masks, affine interpolation and edges')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    main()
