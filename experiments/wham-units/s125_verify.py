"""Independent S125 audit from physical path indices and sorted training events."""
from pathlib import Path
from bisect import bisect_left
from math import fsum,log,ceil
from statistics import mean
from itertools import product
import sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s112_verify as old
from s124_verify import sources as earlier
from s125_lock import fit as perturb_fit

P=Path(__file__).resolve().parent
RULES='KHLTRUD'
PANELS={'I':[3],'GS':[0,2],'G':[0],'S':[2],'C':[1]}
TESTS=['HK','HT','HD','DK','RK','TK']
PRIOR='c7cb765d813d736361be4242f65587b02b7e9de9d6815396a58c1994d0d4da7e'


def load(n):
    return np.load(P/n,allow_pickle=False)


def retrieve():
    ledger=old.read('s125-ledger.json')
    assert ledger['lock']==old.sha('s125-lock.json')
    lock=old.read('s125-lock.json')
    assert lock['prior']==PRIOR==old.sha('s124-ledger.json')
    assert len(ledger['outputs'])==5 and len(lock['files'])==3 and len(lock['code'])==4
    for files in [ledger['outputs'],lock['files'],lock['code']]:
        for n,v in files.items():
            assert old.sha(n)==v
    previous,values,_,_=earlier()
    with np.load(P/'s112-blind.npz',allow_pickle=False) as obj:
        y,indices=old.verify_paths(obj)
    assert np.array_equal(y[:,3].ravel(),previous)
    x=load('s122-ranks.npy')
    u=load('s121-ranks.npy')
    table={n:np.zeros((24,4,2,30),dtype=np.int64) for n in ['vote','four','H','T','L','U','R']}
    truth=np.sign(y).reshape(24,2,4,30).swapaxes(1,2).astype(int)

    def sign(a):
        direction=np.sign(a[0])
        return np.where(np.all(np.sign(a)==direction,axis=0),direction,0)
    for i,paths in enumerate(indices):
        d,r=divmod(i,2)
        for c,places in enumerate(paths):
            at=d,c,r
            h=np.vstack([x[j,places].astype(np.int64)*(11521 if j==1 else 23041) for j in [1,2,3]])
            a=u[3,0,places].astype(np.int64)
            table['vote'][at]=sign(h)
            table['four'][at]=sign(a)
            table['H'][at]=np.minimum.reduce(abs(h))
            table['R'][at]=table['H'][at][(np.arange(30)+15)%30]
            table['L'][at]=x[0,places[0]]+x[0,places[1]]
            table['T'][at]=u[4,0,places[0]]+u[4,0,places[1]]
            table['U'][at]=np.minimum(abs(a[0]),abs(a[1]))
    got=table['vote'][:,3].ravel()*np.sign(previous)
    assert np.array_equal(got if got.sum()>=0 else -got,values)
    assert [(values==s).sum() for s in [1,-1,0]]==[853,90,497]
    return table,truth,lock


def recover(z,y,lock):
    call=load('s125-call.npy')
    assignment=load('s125-bin.npy')
    prob=load('s125-prob.npy')
    assert call.shape==(24,4,2,30) and assignment.shape==prob.shape==(24,7,4,2,30)
    for split,param in enumerate(lock['splits']):
        tr=[i for i in range(24) if i//12==split]
        te=[i for i in range(24) if i not in tr]
        assert param['train']==tr and param['test']==te
        rows=[(d,3,r,j) for d in tr for r in range(2) for j in range(30) if z['vote'][d,3,r,j]]
        def majority(k):
            return 1 if sum(int(z[k][at]*y[at]) for at in rows)>=0 else -1
        h,u=majority('vote'),majority('four')
        assert (h,u)==(param['h'],param['u'])
        errors=[int(h*z['vote'][at]!=y[at]) for at in rows]
        assert param['answered']==len(rows) and param['errors']==sum(errors)
        assert np.array_equal(call[te],h*z['vote'][te])
        for j,name in enumerate(RULES):
            meta=param['rules'][name]
            cuts=[]
            if name not in 'KD':
                sorted_values=sorted(int(z[name][at]) for at in rows)
                cuts=[sorted_values[ceil(q*len(rows)/4)-1] for q in [1,2,3]]
            assert meta['cuts']==cuts
            def group(at):
                if name=='K':
                    return 0
                if name=='D':
                    if z['four'][at]==0:
                        return 1
                    return 0 if h*z['vote'][at]==u*z['four'][at] else 2
                return bisect_left(cuts,z[name][at])
            bins=[[] for _ in range({'K':1,'D':3}.get(name,4))]
            for pos,err in zip(rows,errors):
                bins[group(pos)].append(err)
            pred=[(1+2*sum(b))/(2+2*len(b)) for b in bins]
            assert [len(b) for b in bins]==meta['n'] and [sum(b) for b in bins]==meta['wrong']
            assert pred==meta['p']
            for at in product(te,range(4),range(2),range(30)):
                ix=(at[0],j,*at[1:])
                g=group(at) if call[at] else -1
                assert assignment[ix]==g and prob[ix]==(pred[g] if g>=0 else -1)
        # Exercise original fitter with every held label and every non-I training label inverted.
        fake=-y.copy()
        fake[tr,3]=y[tr,3]
        p,q,b,r=perturb_fit(z,fake,split)
        assert p==param and all(np.array_equal(a[te],f) for a,f in zip([call,assignment,prob],[q,b,r]))
    return call,assignment,prob


def grade(y,call,assignment,prob):
    totals,details,pairs,draws=[iter(old.get('s125-'+s+'.csv')) for s in ['summary','bins','contrasts','draws']]
    decisions={k:[] for k in TESTS}
    calibration=[]
    for fold in range(2):
        te=list(range(12,24) if fold==0 else range(12))
        for panel,laws in PANELS.items():
            slots=[t for t in product(te,laws,range(2),range(30)) if call[t]]
            total=len(te)*len(laws)*60
            nw=sum(int(call[t]!=y[t]) for t in slots)
            per={}
            pooled={}
            for j,a in enumerate(RULES):
                grouped=[[] for _ in range({'D':3,'K':1}.get(a,4))]
                bydraw={i:[] for i in te}
                losses=[]
                for t in slots:
                    q=(t[0],j,*t[1:])
                    o=int(call[t]!=y[t])
                    p=float(prob[q])
                    grouped[assignment[q]].append((o,p))
                    bydraw[t[0]].append((p-o)**2)
                    losses.append(-log(p if o else 1-p))
                per[a]=[mean(r) for r in bydraw.values()]
                pooled[a]=mean(v for row in bydraw.values() for v in row)
                head=dict(split=fold,panel=panel,rule=a)
                deviation=0.
                for i,cell in enumerate(grouped):
                    n=len(cell)
                    wrong=sum(o for o,p in cell)
                    deviation+=abs(fsum(o-p for o,p in cell))
                    if a in 'HD':
                        old.verify(next(details),**head,cell=i,answers=n,wrong=wrong,
                                   forecast=cell[0][1] if n else None,observed=wrong/n if n else None)
                gap=deviation/len(slots)
                if a=='H' and panel in ('I','GS'):
                    calibration.append(gap)
                old.verify(next(totals),**head,total=total,answers=len(slots),wrong=nw,coverage=len(slots)/total,
                           observed=nw/len(slots),forecast=mean(p for cell in grouped for o,p in cell),
                           brier=pooled[a],nll=mean(losses),gap=gap)
            if panel in ('I','GS'):
                for key in TESTS:
                    first,second=key
                    wins=losses=0
                    for i,x,v in zip(te,per[first],per[second]):
                        wins+=int(v-x>1e-12)
                        losses+=int(x-v>1e-12)
                        old.verify(next(draws),split=fold,panel=panel,contrast=key,draw=i,
                                   first=x,second=v,gain=v-x)
                    tail=sum(sum(z)>=wins for z in product((0,1),repeat=12))
                    skill=(pooled[second]-pooled[first])/pooled[second]
                    result=tail*40<=4096 and skill>=.05
                    decisions[key].append(result)
                    old.verify(next(pairs),split=fold,panel=panel,contrast=key,wins=wins,losses=losses,
                               tied=12-wins-losses,p=tail/4096,skill=skill,passed=int(result))
    assert all(next(it,None) is None for it in (totals,details,pairs,draws))
    accept={k:all(v) for k,v in decisions.items()}
    controls=accept['DK'] and not accept['RK'] and not accept['TK']
    gap=max(calibration)<=.05
    primary=controls and gap and accept['HK'] and accept['HT']
    assert old.read('s125-gates.json')==dict(contrasts=accept,controls=controls,gap=gap,primary=primary,
        beats_D=primary and accept['HD'],temporal_claim=False,unit_claim=False)


def main():
    tic=time.process_time()
    z,y,lock=retrieve()
    grade(y,*recover(z,y,lock))
    assert old.MAXERR<=1.e-8
    print('PASS S125 audit of grouping, labels, fit, forecasts and decisions. Worst',old.MAXERR,
          'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
