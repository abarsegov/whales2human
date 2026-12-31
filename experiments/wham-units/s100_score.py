"""S100 paired frame-phase diagnostics after the blind projection lock."""
from pathlib import Path
import sys
from collections import Counter
import numpy as np
from scipy.stats import binomtest
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s100_common import ARMS,COND,TICK,CODE,OLD,h,ident,index,load,matched,tab,put,encode
OMEGA=2*np.pi*147/40960
NAMES='m w shift LB LM LW LA LR contrast fitM fitW fitA fitR'.split()
FLAGS='translation interval transfer joint stable'.split()


def center(x):
    return x-x.mean(axis=0)


def corr(x,y):
    a,b=center(x),center(y)
    div=np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/div) if div>0 else None


def lag(x):
    v=center(x)
    a,b=v[:-1],v[1:]
    denom=a@a+b@b
    return float(-2*(a@b)/denom) if denom>0 else None


def metrics(signals,times):
    m,w=[corr(signals[0],signal) for signal in signals[1:3]]
    l=list(map(lag,signals))
    phi=[center(np.column_stack((np.cos(OMEGA*t),np.sin(OMEGA*t)))) for t in times]
    z,_,rank,_=np.linalg.lstsq(phi[0],center(signals[0]),rcond=None)
    fit=[corr(p@z,s) for p,s in zip(phi[1:],signals[1:])]
    if rank<2 or np.linalg.norm(z)<1e-12 or None in [m,w,*l,*fit]:
        return None
    return dict(zip(NAMES,[m,w,w-m,*l,l[3]-l[4],*fit]))


def flags(v):
    if v is None:
        return {k:0 for k in FLAGS}
    move=v['w']>=.8 and v['m']<=0 and v['shift']>=.5
    time=v['LA']>=.15 and v['LR']<=-.15 and v['contrast']>=.50
    clock=min(v['fit'+c] for c in 'MWAR')>=.5
    stable=min(v['m'],v['w'])>=.9 and abs(v['contrast'])<=.10
    return dict(zip(FLAGS,map(int,[move,time,clock,move and time and clock,stable])))


def result(**ids):
    v=ids.pop('metrics')
    return dict(**ids,defined=int(v is not None),**(v if v is not None else {n:'' for n in NAMES}),**flags(v))


def sign(values,key):
    wins=sum(r[key]>0 for r in values)
    losses=sum(r[key]<0 for r in values)
    p=float(binomtest(wins,wins+losses,alternative='greater').pvalue) if wins+losses else 1.
    return {key+'_wins':wins,key+'_losses':losses,key+'_p':p}


def main(check):
    lock=load('s100-lock.json')
    assert lock==dict(old=ident(OLD),events=h('s100-events.npz'),predictions=h('s100-blind.npz'),
                     seal=h('s100-seal.json'),preflight=h('s100-preflight.json'))
    assert load('s100-preflight.json')['scripts']==ident(CODE)
    seal=load('s100-seal.json')
    assert seal['preflight']==lock['preflight'] and seal['truth']==h('s100-truth.json')
    truth=load('s100-truth.json')
    idx=index()
    assert np.array_equal(idx,truth['index'])
    rows=[]
    noise=[]
    hist={p:Counter() for p in COND[:-1]}
    timing=[]
    with np.load(ROOT/'s100-events.npz',allow_pickle=False) as z,np.load(ROOT/'s100-blind.npz',allow_pickle=False) as pred:
        assert len(pred.files)==288
        for d,r in np.ndindex(24,2):
            data=truth['settings'][d][r]
            times=np.array(data['samples'])
            y=np.asarray(data['delays'])
            a,b=np.diff(times[3:5],axis=1)
            assert a.sum()==b.sum() and a@a==b@b and np.all(times[1]-times[0]==139) and np.all(times[2]-times[0]==279)
            signals=[]
            for c in range(6):
                ids=idx[d,c,:,r]
                t=[z[f'{i}_{det}'] for det in ('wh','ac') for i in ids]
                eligible=matched(*t)
                score=pred[str(ids[0])]
                assert (score.shape[-1]>0)==eligible
                if c==5:
                    noise.append(dict(draw=d,render=r,wh0=len(t[0]),wh3=len(t[1]),ac0=len(t[2]),ac3=len(t[3]),eligible=int(eligible)))
                    continue
                assert eligible and score.shape==(6,2,30)
                assert all(len(v)==30 and np.max(abs(v-times[c]*88200))<=35*TICK for v in t)
                intervals=np.diff(times[c])
                hist[COND[c]].update(map(int,intervals))
                timing.append(dict(draw=d,render=r,panel=COND[c],minimum=min(intervals),maximum=max(intervals),
                      total=int(intervals.sum()),squares=int(intervals@intervals),duration_ms=float(intervals.sum()/16),
                      phase=float(-np.cos(OMEGA*intervals).mean()),marks=lag(y)))
                signals.append(score)
            scores=np.stack(signals)
            for j,arm in enumerate(ARMS):
                for k in (0,1):
                    rows.append(result(draw=d,render=r,arm=arm,axis=k,metrics=metrics(scores[:,j,k],times)))
    draws=[]
    summary=[]
    counts={}
    for arm in ARMS:
        for d in range(24):
            part=[r for r in rows if r['arm']==arm and r['draw']==d]
            assert len(part)==4
            v={k:float(np.mean([x[k] for x in part])) for k in NAMES} if all(r['defined'] for r in part) else None
            out=result(draw=d,arm=arm,metrics=v)
            out.update({k+'_all':int(all(r[k] for r in part)) for k in FLAGS})
            draws.append(out)
        allrows=[v for v in draws if v['arm']==arm]
        group=[v for v in allrows if v['defined']]
        count={k:sum(v[k] for v in allrows) for k in FLAGS+[k+'_all' for k in FLAGS]}
        med={k:float(np.median([r[k] for r in group])) if group else '' for k in NAMES}
        avg=float(np.mean([r['LB'] for r in group])) if group else None
        counts[arm]=dict(defined=len(group),joint=count['joint'],stable=count['stable'],baseline=avg)
        summary.append(dict(arm=arm,defined=len(group),mean_B=avg,**med,**count,**sign(group,'shift'),**sign(group,'contrast')))
    n=len(set(v['draw'] for v in noise if v['eligible']))
    controls=n<=1 and counts['U']['stable']>=20 and counts['T']['joint']<=1
    clear=all(counts[a]['defined']==24 for a in ('H','T','U'))
    base=counts['H']['baseline'] is not None and counts['H']['baseline']>=.10
    gates=dict(counts=counts,eligible_noise=n,controls=controls,complete=clear,replication=base,
               supported=clear and base and controls and counts['H']['joint']>=20)
    histrows=[dict(panel=p,samples=k,n=v) for p,values in hist.items() for k,v in sorted(values.items())]
    files={'records.csv':tab(rows),'draws.csv':tab(draws),'summary.csv':tab(summary),'noise.csv':tab(noise),
           'timing.csv':tab(timing),'hist.csv':tab(histrows),'gates.json':encode(gates)}
    for n,v in files.items():
        put('s100-'+n,v,check)
    put('s100-ledger.json',encode(dict(lock=h('s100-lock.json'),truth=h('s100-truth.json'),
                   files=ident(['s100-'+n for n in files]))),check)
    print('PASS S100 paired tests',h('s100-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
