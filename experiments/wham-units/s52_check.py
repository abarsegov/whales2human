"""Manufactured arrays only. Check S52 contrasts, frame crossing and decisions."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s52_replay import grid
from s52_score import score, responses, decide, summarize, FACTORS, STATES, POLICIES
from s52_verify import effects
from s52_masks import expected_masks,digest
from threadpoolctl import threadpool_limits


def check():
    gen=np.random.default_rng(52)
    ticks=grid()
    refs=np.tile(48000+24000*np.arange(5),(24,1))
    t=gen.normal(size=(24,2,8,2,6,459))
    patches=gen.normal(size=(24,2,2,2,2,2,459))
    for i in range(24):
        raw=t[i,i%2]
        p=patches[i,i%2]
        vec=responses(raw,p)
        other=effects(raw,p)
        for j,e in enumerate(FACTORS):
            for v in range(2):
                assert abs(vec[j,v]-other[v][e]).max()<1e-12
    blank=np.zeros((24,2,8,2,435))
    rows,n,m=score(t,ticks,refs,patches,dict(A=blank,L=blank))
    assert len(summarize(rows))==72 and n==m==0
    good=[dict(state='Early',context=15,moved=5,overlap=0,inside=0,outside=0) for _ in range(192)]
    info={p:{s:dict(passed=True) for s in STATES} for p in POLICIES}
    for row in rows:
        row['aligned']=int(row['draw']<20)
        row['large']=0
    def gates():
        return decide(rows,info,20,0.,good)[0]
    a=gates()
    assert a['primary'] and a['secondary'] and a['counts']['RemoteContext']['joint']==0
    for e in ('CoreWithIn','LateGap','Solo'):
        w=next(r for r in rows if r['effect']==e and r['region']=='Tail' and r['policy']=='Raw')
        w['aligned']=0
        a=gates()
        assert a['primary']==(e=='CoreWithIn') and a['secondary']==(e=='LateGap')
        w['aligned']=1
    good[0]['inside']=1
    assert not gates()['primary']
    print('PASS manufactured curves, rankings, same-draw decisions and vetoes')


def donors():
    # Requires the pinned upstream scripts but does not instantiate the encoder.
    from s52_collect import crossed, fingerprints, prepare
    import hashlib
    prior,_,_=prepare()
    assert len(prior)==20530
    targets=(48000+np.arange(5)*24000)[None]
    up=np.zeros((1,1,8,2,575,32),np.uint8)
    for v in (0,1):
        x=np.ones((2,575,32),np.float32).transpose(0,2,1)
        if v:
            x=x.copy(order='C')
        b=np.zeros_like(x)
        b[1,:,200]=1.
        x[1,:,350]=0.
        for j,row in zip((0,1,6,7),[*x,*b]):
            up[0,0,j,v]=fingerprints(row.T)
        expected=expected_masks(up,targets,0,0,v)
        for m,a,keep,y in crossed(x,b,v,targets[0]):
            assert np.array_equal(keep,expected[m])
            for e in (0,1):
                assert hashlib.sha256(fingerprints(y[e].T).tobytes()).digest()==digest(
                    up,0,0,v,keep,a,e).tobytes()
    print('PASS two layouts, both clocks, input inventory and 16 assignments')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        check()
        if sys.argv[1:]==['--donors']:
            donors()
