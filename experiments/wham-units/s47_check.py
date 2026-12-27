"""S47. Verify integrity, summaries, joint decisions and zero-support conditions."""
import numpy as np
from pathlib import Path
import csv,sys,json,math,statistics as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s47_score import load,score,decide,transfer,quantities,measure,edits,LEDGER,SEAL,GATES,sha
from s47_replay import grid
from s47_source import render
from threadpoolctl import threadpool_limits


def toy():
    ticks=grid()
    waves,centers,_=render(24)
    x=np.zeros((1,2,4,2,6,459))
    for p,j,v in np.ndindex(2,4,2):
        idx=np.rint(ticks[v]/88200).astype(int)
        ac=waves[p,j,v,idx[:,None]+np.arange(-256,256)]
        x[0,p,j,v,5]=np.sum(ac*ac,axis=-1)
        x[0,p,j,v,4]=x[0,p,j,v,5]
        x[0,p,j,v,0]=np.roll(x[0,p,j,v,5],7)
    t=np.repeat(x,24,axis=0)
    arms,m,r=quantities(t)
    rows,hits=score(arms,ticks,np.repeat(centers[None,:],24,axis=0))
    trans,info=transfer(m,r)
    result,per=decide(info,hits)
    assert len(rows)==1728 and len(hits)==1728 and len(trans)==192 and len(per)==72
    assert all(hits[0,p,'A',e,'Full'] for e in ('Far','Near') for p in ('Matched','Raw'))
    # A non-additive effect must survive the signed second difference.
    rng=np.random.default_rng(47)
    base,far,near,product=rng.normal(size=(4,2,435))
    s=edits([base,base+near,base+far,base+far+near+product])
    assert np.max(abs(s[2]-product/2))<1.e-12
    assert measure(np.zeros((2,435)),217)['hit']==0
    print('PASS engineering support, signed interaction, dimensions and empty contrasts')


def read(name):
    with (ROOT/('s47-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
        return
    assert not sys.argv[1:]
    led=json.loads(LEDGER.read_text())
    assert sha(SEAL)==led['seal'] and len(led['files'])==5
    assert all(sha(ROOT/name)==value for name,value in led['files'].items())
    load()
    source=read('measures')
    draws=read('draws')
    summary=read('summary')
    assert (len(source),len(draws),len(summary))==(1728,72,72)
    key=lambda r:(r['policy'],r['axis'],r['effect'],r['region'])
    assert len(set(map(key,summary)))==72 and len(set((r['draw'],r['effect']) for r in draws))==72
    for r in summary:
        policy,axis,effect,region=key(r)
        rows=[q for q in source if key(q)==key(r)]
        assert len(rows)==24
        for field in ('rms_B','rms_E','sync','shift','excess'):
            assert math.isclose(float(r[field]),st.median(float(q[field]) for q in rows),abs_tol=1e-12)
        assert int(r['hits'])==sum(int(q['hit']) for q in rows)
        if (axis=='A' and region=='Tail') or (axis in ('A','L') and effect=='Joint') or (axis=='L' and region=='Tail' and effect=='Far'):
            assert all(max(float(q['rms_B']),float(q['rms_E']))<1e-10 for q in rows)
    for row in draws:
        current=[q for q in source if (row['effect'],row['draw'])==(q['effect'],q['draw']) and q['axis'] in ('R','O')]
        assert len(current)==8
        for field in ('Full','Tail','Both'):
            selected=[int(q['hit']) for q in current if field=='Both' or field==q['region']]
            assert min(selected)==int(row[field])
    print('PASS 72 summaries, 72 joint draw rows, acoustic nulls and file identities')


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
