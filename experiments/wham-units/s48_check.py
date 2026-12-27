"""S48. Verify integrity, summaries, joint decisions and zero-support conditions."""
import numpy as np
from pathlib import Path
import csv,sys,json,math,statistics as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s48_score import load,score,decide,transfer,quantities,measure,edits,LEDGER,SEAL,GATES,sha
from s48_replay import grid
from s48_source import render,STATES
from threadpoolctl import threadpool_limits


def toy():
    ticks=grid()
    waves,centers,_=render(24)
    x=np.zeros((1,2,8,2,6,459))
    for p,j,v in np.ndindex(2,8,2):
        idx=np.rint(ticks[v]/88200).astype(int)
        ac=waves[p,j,v,idx[:,None]+np.arange(-256,256)]
        x[0,p,j,v,5]=np.sum(ac*ac,axis=-1)
        x[0,p,j,v,4]=x[0,p,j,v,5]
        x[0,p,j,v,0]=np.roll(x[0,p,j,v,5],7)
    t=np.repeat(x,24,axis=0)
    arms,m,r=quantities(t)
    rows,hits,comparisons,stable=score(arms,ticks,np.repeat(centers[None,:],24,axis=0))
    trans,info=transfer(m,r)
    result,per=decide(info,hits,stable)
    assert len(rows)==len(hits)==4608 and len(trans)==384 and len(per)==264
    assert len(comparisons)==len(stable)==1152
    assert all(hits[0,p,'A',e,'Full'] for e in STATES for p in ('Matched','Raw'))
    # A repeatable shift need not interact with the terminal.
    rng=np.random.default_rng(48)
    trial=rng.normal(size=(8,2,435))
    effect=rng.normal(size=(2,435))
    trial[1::2]=trial[::2]+effect
    assert abs(edits(trial)[4:]).max()<1e-12
    trial[1]+=effect
    delta=edits(trial)
    assert abs(delta[4:7]-effect/2).max()<1e-12 and abs(delta[7]).max()<1.e-12
    assert measure(np.zeros((2,435)),217)['hit']==0
    print('PASS engineering support, additive displacement and terminal interaction')


def read(name):
    with (ROOT/('s48-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
        return
    assert not sys.argv[1:]
    led=json.loads(LEDGER.read_text())
    assert sha(SEAL)==led['seal'] and len(led['files'])==6
    assert all(sha(ROOT/name)==value for name,value in led['files'].items())
    load()
    source=read('measures')
    draws=read('draws')
    summary=read('summary')
    assert (len(source),len(draws),len(summary))==(4608,264,192)
    key=lambda r:(r['policy'],r['axis'],r['effect'],r['region'])
    assert len(set(map(key,summary)))==192 and len(set((r['draw'],r['effect']) for r in draws))==264
    for r in summary:
        policy,axis,effect,region=key(r)
        rows=[q for q in source if key(q)==key(r)]
        assert len(rows)==24
        for field in ('rms_B','rms_E','sync','shift','excess'):
            assert math.isclose(float(r[field]),st.median(float(q[field]) for q in rows),abs_tol=1e-12)
        assert int(r['hits'])==sum(int(q['hit']) for q in rows)
        if (axis=='A' and region=='Tail') or (axis in ('A','L') and effect not in STATES):
            assert all(max(float(q['rms_B']),float(q['rms_E']))<1e-10 for q in rows)
    shapes=read('shapes')
    for row in draws:
        e=row['effect']
        d=row['draw']
        for field in ('Full','Tail','Both'):
            if e=='Stability':
                flags=[int(q['stable']) for q in shapes if q['draw']==d and field in (q['region'],'Both')]
                assert len(flags)==(48 if field=='Both' else 24)
            else:
                labels={'Persistence':STATES,'Modulation':('LEarly','LLate','LAbsent')}.get(e,[e])
                flags=[int(q['hit']) for q in source if q['effect'] in labels and q['draw']==d and
                       q['axis'] in ('R','O') and field in (q['region'],'Both')]
                assert len(flags)==len(labels)*(8 if field=='Both' else 4)
            assert min(flags)==int(row[field])
    print('PASS 192 summaries, 264 draw decisions, physical nulls and file identities')


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
