"""S128 archive diagnostics and repeated paired physical-channel evaluation."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.stats import beta,binom,binomtest
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,encode,output,tab
from s125_lock import array
from s127_lock import pins as previous
from s128_core import ARCH,SIM,REPS,DEN,archive,generate,evaluate,integer

PRIOR='f9895544a464c8f2d2ebbbf05b00602ce5091797ff48c1f919378a058f6aefe5'
CODE=['s128-plan.md','s128_core.py','s128_score.py','s128_examples.py']


def pins():
    assert PRIOR==digest('s127-ledger.json')
    base=read('s127-ledger.json')
    assert base['lock']==digest('s127-lock.json')
    lock=read('s127-lock.json')
    assert previous()=={k:lock[k] for k in ['prior','code']}
    for n,h in {**lock['files'],**base['outputs']}.items():
        assert digest(n)==h,n
    gate=read('s127-gates.json')
    assert not gate['primary'] and not gate['methods']['J'][0] and all(gate['methods']['Q'])
    return dict(prior=PRIOR,code={n:digest(n) for n in CODE})


def archival(x):
    tails,raw,half1,half2,hit=evaluate(x)
    rows=[]
    loss=np.logaddexp(0.,-x).mean(1)
    for j,(tag,v) in enumerate(zip(ARCH,x)):
        rows.append(dict(method=tag,first=v[:12].sum(),second=v[12:].sum(),total=v.sum(),
                         wins=int((v>0).sum()),losses=int((v<0).sum()),tail=int(tails[j]),
                         p=tails[j]/DEN,logloss=loss[j],passed=int(hit[j])))
    cond=dict(J_to_A=float(loss[1]-loss[0]),J_to_B=float(loss[2]-loss[0]),
              J_to_Q=float(loss[3]-loss[0]),interaction=float(loss[3]-loss[1]-loss[2]+loss[0]))
    assert not hit[0] and hit[3] and hit[-1]
    return rows,cond


def simulation(x):
    tails,raw,a,b,hit=evaluate(x)
    rows=[]
    adequate={}
    for j,name in enumerate(SIM):
        k=int(hit[:,j].sum())
        lo=float(beta.ppf(.01/14,k,REPS-k+1)) if k else 0.
        hi=float(beta.isf(.01/14,k+1,REPS-k)) if k<REPS else 1.
        rows.append(dict(method=name,repeats=REPS,ungated=int(raw[:,j].sum()),first_positive=int(a[:,j].sum()),
                         second_positive=int(b[:,j].sum()),success=k,rate=k/REPS,low=lo,high=hi,
                         logloss=np.logaddexp(0.,-x[:,j]).mean()))
        if name!='N':
            adequate[name]=lo>=.8
        else:
            alarm=float(binom.sf(k-1,REPS,.025))
    pairs=[]
    for left,right in ['QW','QD','WF','QZ']:
        s,t=[hit[:,SIM.index(key)] for key in (left,right)]
        w=int((s&~t).sum())
        l=int((t&~s).sum())
        p=float(binomtest(w,w+l).pvalue) if w+l else 1.
        pairs.append(dict(first=left,second=right,gain=w,loss=l,delta=(w-l)/REPS,p=p,passed=int(p<=.0025)))
    valid=adequate['E'] and alarm>=.01
    checks=dict(folded_zero=True,null_p=alarm,controls=valid,
                adequate={k:v and valid for k,v in adequate.items()},wham_claim=False,unit_claim=False)
    return tails,rows,pairs,checks


def main(check):
    tic=time.process_time()
    log=pins()
    obs=archive()
    rows,diag=archival(obs)
    draws=generate()
    counts,power,pairs,gates=simulation(draws)
    out={'s128-archive.csv':tab(rows),'s128-loss.json':encode(diag),'s128-simulation.csv':tab(power),
         's128-pairs.csv':tab(pairs),'s128-gates.json':encode(gates),'s128-observed.npy':array(obs),
         's128-draws.npy':array(draws),'s128-counts.npy':array(counts)}
    for name,raw in out.items():
        output(name,raw,check)
    log['outputs']={k:digest(k) for k in out}
    output('s128-ledger.json',encode(log),check)
    print('PASS S128 evaluation',digest('s128-ledger.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
