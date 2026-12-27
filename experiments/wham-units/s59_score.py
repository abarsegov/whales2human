"""S59. Open schedules only after the lock, score all methods per draw."""
import csv,sys,time,json
from pathlib import Path
import numpy as np
from scipy.stats import binom
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s59_predict import summarize,check_versions,LOCK,SEAL,BANK,NATIVE,PROP,sha
from s59_source import CASES,VIEWS,ARMS,code,DEN
from s56_predict import classify
TRUTH=ROOT/'s59-truth.json'
LEDGER=ROOT/'s59-ledger.json'
CONDITIONS=CASES[:4]+CASES[5:6]+CASES[7:]
OUTCOMES=[k.lower() for k in CONDITIONS]+['strict','safe','paired']


def inputs():
    check_versions()
    stamp=json.loads(SEAL.read_text())
    lock=json.loads(LOCK.read_text())
    assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
    assert stamp['bank']==sha(BANK) and stamp['truth']==sha(TRUTH) and stamp['native']==sha(NATIVE)
    assert stamp['seconds']<3600 and stamp['prior']==23986 and stamp['projection_error']<1e-8
    assert all(code(ROOT/n)==v for n,v in stamp['scripts'].items())
    p=json.loads(PROP.read_text())
    t=json.loads(TRUTH.read_text())
    assert len(t)==864 and len(p)==4320
    return t,p


def grade(q,w):
    t=np.array(w['times'],dtype=np.int64)
    x=np.array(q['samples'],dtype=np.int64)*DEN
    complete=(len(x)==len(t) and np.all(abs(t-x)<=560*DEN))
    err=int(abs(np.diff(t)-np.diff(x)).sum()) if complete else -1
    positive=q['case'] in CASES[:2]
    ok=-1 if q['case']=='Permuted' else int(not w['call'] and not positive)
    if positive and w['call']:
        z=classify(t)
        assert z['period'] and z['call']
        a=z['phase']+2*np.arange(z['n'])[:,None]+np.arange(3)
        b=q['offset']+2*np.arange(14)[:,None]+np.arange(3)
        match=np.all(abs(t[a][:,None]-x[b][None,:])<=560*DEN,axis=2)
        assert (match.sum(0)<=1).all() and (match.sum(1)<=1).all()
        same=np.asarray(z['labels'])[:,None]==np.asarray(q['labels'])[None,:]
        ok=int(40*int((match&same).sum())>=17*(14+z['n']))
    return dict(period=w['period'],call=w['call'],score=w['score'],flat=w['flat'],ok=ok,
                events=len(x),peaks=len(t),complete=int(complete),error=err)


def evaluate(truth,props,draws):
    by={(w['row'],w['arm']):w for w in props}
    tr={(q['draw'],q['case'],q['view']):q for q in truth}
    assert len(tr)==len(truth) and len(by)==len(props)
    rows,scenes,errors=[],[],[]
    for d in draws:
        for arm in (*ARMS,'Exact'):
            vv=VIEWS if arm!='Exact' else ('A',)
            group={}
            for case in CASES:
                for v in vv:
                    q=tr[d,case,v]
                    if arm=='Exact':
                        w=summarize(np.array(q['samples'],dtype=np.int64)*DEN)
                    else:
                        w=by[q['row'],arm]
                    r=grade(q,w)
                    group[case,v]=r
                    rows.append(dict(draw=d,arm=arm,case=case,view=v,**r))
            flags={k.lower():int(all(group[k,v]['ok'] for v in vv)) for k in CONDITIONS}
            def paired(v):
                x=group['Oscillator',v]
                y=group['Permuted',v]
                return x['period'] and y['period'] and x['score']-y['score']>=.10
            scenes.append(dict(draw=d,arm=arm,**flags,strict=int(all(flags.values())),
                               safe=int(all(group['Ambiguous',v]['ok'] for v in vv)),
                               paired=int(all(paired(v) for v in vv))))
            if arm!='Exact':
                g=[group[k,v] for k in CASES[:-1] for v in vv]
                complete=all(q['complete'] for q in g)
                n=sum(w['events']-1 for w in g) if complete else -1
                e=sum(w['error'] for w in g) if complete else -1
                quiet=int(not any(group['Noise',v]['peaks'] for v in vv))
                errors.append(dict(draw=d,arm=arm,complete=int(complete),quiet=quiet,n=n,error=e))
    return rows,scenes,errors


def summarize_panel(scenes,errors):
    totals={}
    hits={}
    eligible={}
    times={(w['arm'],w['draw']):w for w in errors}
    timing={}
    for a in (*ARMS,'Exact'):
        group=[r for r in scenes if r['arm']==a]
        assert len(group)==24 and {r['draw'] for r in group}==set(range(24))
        totals[a]={k:sum(r[k] for r in group) for k in OUTCOMES}
        hits[a]={r['draw'] for r in group if r['strict']}
        if a=='Exact':
            continue
        v=[w for w in errors if w['arm']==a]
        ids={w['draw'] for w in v if w['complete']}
        eligible[a]=ids
        n=sum(times[a,d]['n'] for d in ids)
        error=sum(times[a,d]['error'] for d in ids)
        timing[a]=dict(complete=len(ids),quiet=sum(w['quiet'] for w in v),
                       n=n,error=error,mae_ms=error/(16*DEN*n) if n else None)
    timing_pairs={}
    for prefix in ('H','E'):
        x,y=prefix+'0',prefix+'1'
        ids=eligible[x]&eligible[y]
        wins=0
        for d in ids:
            assert times[x,d]['n']==times[y,d]['n']
            wins+=int(times[x,d]['error']>0 and 10*times[y,d]['error']<=9*times[x,d]['error'])
        timing_pairs[prefix]=dict(common=len(ids),success=wins,passed=wins>=20)
    h=hits['H1']
    paired={}
    for a in ('H0','E0','E1','B','Exact'):
        y=hits[a]
        paired[a]=dict(both=len(h&y),only_H1=len(h-y),only_other=len(y-h),neither=24-len(h|y))
    x,y=paired['H0']['only_H1'],paired['H0']['only_other']
    p=float(binom.sf(x-1,x+y,.5)) if x+y else 1.
    z=totals['H1']
    gates=dict(strict=z['strict']>=20,safe=z['safe']==24,paired=z['paired']>=20,
               gain=x-y>=3,tail=p<=.05)
    return dict(totals=totals,timing=timing,timing_pairs=timing_pairs,H1_contrasts=paired,p=p,
                gates=gates,transfer=all(gates.values()))


def main():
    if sys.argv[1:]==['--toy']:
        t=np.r_[0,np.cumsum(np.tile([2200,4800,4800,2200],7))]
        q=dict(samples=t,case='Binary',offset=0,labels=[0,1]*7)
        w=dict(times=t*DEN+560*DEN,period=1,call=1,flat=0,score=0.)
        assert grade(q,w)['ok'] and grade(q,w)['error']==0
        w['times']+=1
        assert not grade(q,w)['ok'] and not grade(q,w)['complete']
        print('PASS manufactured interval and inclusive triple match')
        return
    check=sys.argv[1:]==['--check']
    assert check or (len(sys.argv)==1 and not LEDGER.exists())
    start=time.process_time()
    rows,scenes,errors=evaluate(*inputs(),range(24))
    assert (len(rows),len(scenes),len(errors))==(4536,144,120)
    tables=dict(records=rows,scenes=scenes,intervals=errors)
    files={}
    for name,data in tables.items():
        path=ROOT/('s59-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in data]
        else:
            with path.open('x',newline='') as f:
                out=csv.DictWriter(f,list(data[0]),lineterminator='\n')
                out.writeheader()
                out.writerows(data)
        files[path.name]=sha(path)
    result=summarize_panel(scenes,errors)
    path=ROOT/'s59-results.json'
    if check:
        assert result==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    files[path.name]=sha(path)
    stamp=dict(lock=sha(LOCK),files=files)
    if check:
        assert stamp==json.loads(LEDGER.read_text())
    else:
        with LEDGER.open('x') as f:
            json.dump(stamp,f,indent=2)
    print('PASS S59 structural decisions',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
