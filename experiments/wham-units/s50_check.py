"""S50. Verify integrity, summaries, joint decisions and zero-support conditions."""
import numpy as np
from pathlib import Path
import csv,sys,json,math,statistics as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s50_score import load,score,decide,transfer,quantities,measure,edits,forecast,LEDGER,SEAL,GATES,sha
from s50_replay import grid
from s50_source import render,STATES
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
    rows,hits,comparisons,flags=score(arms,ticks,np.repeat(centers[None,:],24,axis=0))
    trans,info=transfer(m,r)
    result,per=decide(info,hits,flags)
    assert len(rows)==len(hits)==5760 and len(trans)==384 and len(per)==888
    assert len(comparisons)==len(flags)==1728
    assert all(hits[0,p,'A',e,'Full'] for e in STATES for p in ('Matched','Raw'))
    # A response shared across all contexts predicts perfectly on identical receivers.
    rng=np.random.default_rng(50)
    trial=rng.normal(size=(8,2,435))
    effect=np.tile(rng.normal(size=435),(2,1))
    trial[1::2]=trial[::2]+effect
    delta=edits(trial)
    assert abs(delta[4:]).max()<1e-12
    success=forecast(delta[0],delta[3],217)
    assert success['forecast'] and success['gain_B']>.999999 and success['q']>.999999
    assert not forecast(effect,-effect,217)['forecast']
    assert not forecast(effect,2*effect,217)['forecast']
    assert not forecast(effect,np.roll(effect,217,axis=1),217)['forecast']
    trial[1]+=effect
    delta=edits(trial)
    assert abs(delta[4]-effect/2).max()<1e-12 and abs(delta[5:7]).max()<1e-12
    assert abs(delta[7:9]-effect/2).max()<1e-12 and abs(delta[9]).max()<1e-12
    assert measure(np.zeros((2,435)),217)['hit']==0
    print('PASS engineering support, cross prediction and matched shifts')


def read(name):
    with (ROOT/('s50-'+name+'.csv')).open(newline='') as f:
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
    assert (len(source),len(draws),len(summary))==(5760,888,240)
    key=lambda r:(r['policy'],r['axis'],r['effect'],r['region'])
    assert len(set(map(key,summary)))==240 and len(set((r['draw'],r['effect']) for r in draws))==888
    for r in summary:
        policy,axis,effect,region=key(r)
        rows=[q for q in source if key(q)==key(r)]
        assert len(rows)==24
        for field in ('rms_B','rms_E','sync','shift','excess'):
            assert math.isclose(float(r[field]),st.median(float(q[field]) for q in rows),abs_tol=1e-12)
        assert int(r['hits'])==sum(int(q['hit']) for q in rows)
        if (axis=='A' and region=='Tail') or (axis in ('A','L') and effect not in STATES):
            assert all(max(float(q['rms_B']),float(q['rms_E']))<1e-10 for q in rows)
    preds={(q['draw'],q['policy'],q['axis'],q['source'],q['state'],q['region']):int(q['forecast'])
           for q in read('predictions')}
    hits={(q['draw'],q['policy'],q['axis'],q['effect'],q['region']):int(q['hit']) for q in source}
    pairs=[('Solo',s) for s in STATES[:3]]+[('Early','Local'),('Late','Local'),('Early','Late')]
    expected=set(STATES)|{'LocalGap','EarlyGap','LateGap','LEarly','LLate','Remote',
                          'Persistence','Proximity','Omission'}|{a+'_'+s+'_'+t for a in ('C','R','O','Joint') for s,t in pairs}
    assert {(r['draw'],r['effect']) for r in draws}=={(str(i),e) for i in range(24) for e in expected}
    def passed(e,d,p,r):
        if e=='Persistence':
            return min(passed(s,d,p,r) for s in STATES)
        if e in ('Proximity','Omission'):
            return min(passed(s,d,p,r) for s in (('LEarly','LLate') if e=='Proximity' else ('EarlyGap','LateGap')))
        if '_' in e:
            a,s,t=e.split('_')
            if a=='Joint':
                return min(passed(k+'_'+s+'_'+t,d,p,r) for k in 'CRO')
            return min(hits[d,p,a,t,r],hits[d,p,a,s,r],preds[d,p,a,s,t,r])
        return min(hits[d,p,a,e,r] for a in 'RO')
    for row in draws:
        for field in ('Full','Tail','Both'):
            regions=('Full','Tail') if field=='Both' else (field,)
            assert int(row[field])==min(passed(row['effect'],row['draw'],p,r)
                                         for p in ('Matched','Raw') for r in regions)
    print('PASS 240 summaries, 888 draw decisions, physical nulls and file identities')


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
