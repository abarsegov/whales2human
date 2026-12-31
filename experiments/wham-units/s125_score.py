"""Score preregistered S125 forecasts. Lower Brier score is better."""
from pathlib import Path
from math import comb
import sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,output,encode,digest,tab
from s125_lock import RULES,SIZES,ARR,labels,halves,pins

PANELS={'I':[3],'GS':[0,2],'G':[0],'S':[2],'C':[1]}
PAIRS=['HK','HT','HD','DK','RK','TK']


def evaluate(err,prob,group,ncells):
    mask=group>=0
    assert np.array_equal(mask,prob>=0)
    x=err[mask].astype(float)
    p=prob[mask]
    c=group[mask]
    assert x.size and np.all((0<p)&(p<1))
    gap=0.
    bybin=[]
    for j in range(ncells):
        ix=c==j
        n=int(ix.sum())
        k=int(x[ix].sum())
        pred=float(p[ix][0]) if n else None
        if n:
            assert (p[ix]==pred).all()
            gap+=abs(k-n*pred)
        bybin.append(dict(cell=j,answers=n,wrong=k,forecast=pred,observed=k/n if n else None))
    brier=(x-p)**2
    loss=-np.log(np.where(x==1,p,1-p))
    counts=mask.reshape(len(mask),-1).sum(1)
    assert counts.min()>0
    per=np.where(mask,(err-prob)**2,0.).reshape(len(mask),-1).sum(1)/counts
    return dict(total=mask.size,answers=x.size,wrong=int(x.sum()),coverage=x.size/mask.size,
                observed=x.mean(),forecast=p.mean(),brier=brier.mean(),nll=loss.mean(),gap=gap/x.size),bybin,per


def compare(x,y,a,b):
    assert len(x)==len(y)==12 and b>0
    win=int((y-x>1e-12).sum())
    tied=int((abs(y-x)<=1e-12).sum())
    p=sum(comb(12,j) for j in range(win,13))/4096
    skill=1-a/b
    return dict(wins=win,losses=12-win-tied,tied=tied,skill=skill,p=p,passed=int(p<=.025 and skill>=.05))


def decide(rows,pairs):
    def passes(key):
        ok=[r['passed'] for r in pairs if r['contrast']==key]
        assert len(ok)==4
        return all(ok)
    outcomes={key:passes(key) for key in PAIRS}
    g=[r['gap'] for r in rows if r['panel'] in ('I','GS') and r['rule']=='H']
    assert len(g)==4
    valid=outcomes['DK'] and not outcomes['RK'] and not outcomes['TK']
    reliable=all(float(v)<=.05 for v in g)
    primary=valid and outcomes['HK'] and outcomes['HT'] and reliable
    return dict(contrasts=outcomes,controls=valid,gap=reliable,primary=primary,
                beats_D=primary and outcomes['HD'],temporal_claim=False,unit_claim=False)


def evaluate_all(call,cell,pred,y):
    rows,checks,draws,detail=[],[],[],[]
    assert np.array_equal(cell>=0,np.broadcast_to(call[:,None]!=0,cell.shape))
    for fold in [0,1]:
        _,test=halves(fold)
        for panel,ids in PANELS.items():
            err=(call[test][:,ids]!=y[test][:,ids]).astype(int)
            pool={}
            series={}
            for j,a in enumerate(RULES):
                prob=pred[test,j][:,ids]
                group=cell[test,j][:,ids]
                scores,bins,loss=evaluate(err,prob,group,SIZES[a])
                prefix=dict(split=fold,panel=panel,rule=a)
                rows.append(dict(**prefix,**scores))
                if a in 'HD':
                    detail.extend(dict(**prefix,**r) for r in bins)
                pool[a]=scores['brier']
                series[a]=loss
            if panel not in ['I','GS']:
                continue
            for key in PAIRS:
                a,b=key
                stats=compare(series[a],series[b],pool[a],pool[b])
                checks.append(dict(split=fold,panel=panel,contrast=key,**stats))
                for d,x,v in zip(test,series[a],series[b]):
                    draws.append(dict(split=fold,panel=panel,contrast=key,draw=int(d),
                                      first=x,second=v,gain=v-x))
    return rows,checks,draws,detail,decide(rows,checks)


def main(check):
    tic=time.process_time()
    lock=read('s125-lock.json')
    assert pins()=={n:lock[n] for n in ('prior','code')}
    assert lock['files']=={n:digest(n) for n in ARR}
    data=[np.load(ROOT/n,allow_pickle=False) for n in ARR]
    rows,tests,draws,bins,gates=evaluate_all(*data,labels())
    out={'s125-summary.csv':tab(rows),'s125-contrasts.csv':tab(tests),'s125-draws.csv':tab(draws),
         's125-bins.csv':tab(bins),'s125-gates.json':encode(gates)}
    for n,t in out.items():
        output(n,t,check)
    ledger=dict(lock=digest('s125-lock.json'),outputs={n:digest(n) for n in out})
    output('s125-ledger.json',encode(ledger),check)
    print('PASS S125 evaluation',digest('s125-ledger.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
