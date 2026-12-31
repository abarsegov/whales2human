"""S124 single evaluation and byte-identical replay."""
from pathlib import Path
import csv,io,sys,time
import numpy as np
from scipy.stats import beta,binom,binomtest
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,tab,encode,output
import s123_score as prev
from s124_channel import ARMS,TESTS,R,DEN,permutations,detect,rates,experiments

PRIOR='880f867d33925cdc390223df3180f6b47019cda696dc39a34fdfd06362c6be2f'
CODE=['s124-plan.md','s124_channel.py','s124_score.py','s124_examples.py']


def sources():
    assert digest('s123-ledger.json')==PRIOR
    pin=read('s123-ledger.json')
    assert pin['prior']==digest('s122-ledger.json')
    for k,v in {**pin['code'],**pin['outputs']}.items():
        assert digest(k)==v,k
    assert read('s123-gates.json')['near']==[False]*3 and read('s123-gates.json')['controls']
    assert digest('s120_core.py')==read('s120-ledger.json')['code']['s120_core.py']
    assert prev.pins()==dict(prior=pin['prior'],code=pin['code'])
    return dict(prior=PRIOR,code={k:digest(k) for k in CODE})


def archived():
    y,c=prev.reconstruct()
    y=y[:,:,3].reshape(48,30)
    z={a:c[a][:,:,3].reshape(48,30)*np.sign(y) for a in ['all','U']}
    records=list(csv.DictReader((ROOT/'s123-ranges.csv').read_text().splitlines()))
    cal,rows=rates(y,z,records)
    perm=permutations(z['all'],y)
    return cal,rows,perm,detect(perm)


def summary(tails,checks):
    vals=tails<=DEN//40
    rows=[]
    ss=[]
    ok=[]
    for i,a in enumerate(ARMS):
        gs,gi,null=vals[:,i].T
        for tag,win in zip(TESTS,[gs,gi,gs&gi,null]):
            n=int(win.sum())
            low=0. if not n else float(beta.ppf(.01/48,n,R-n+1))
            high=1. if n==R else float(beta.isf(.01/48,n+1,R-n))
            rows.append(dict(method=a,target=tag,success=n,repeats=R,rate=n/R,low=low,high=high))
            if tag=='joint':
                ok.append(low>=.8)
            if tag=='SS':
                p=float(binom.sf(n-1,R,.025))
                ss.append(dict(method=a,rejections=n,p=p,alarm=int(p<.01/6)))
    diff=[]
    for x,y in ['MB','FB','MF','BA']:
        b,c=[vals[:,ARMS.index(j),0] for j in (x,y)]
        win=int((b&~c).sum())
        loss=int((c&~b).sum())
        p=float(binomtest(win,win+loss).pvalue) if win+loss else 1.
        diff.append(dict(first=x,second=y,gain=win,loss=loss,change=(win-loss)/R,p=p,
                         reject=int(p<=.01/4)))
    control=bool(ok[0] and not any(r['alarm'] for r in ss))
    gates=dict(archive_rejected=bool(any(r['reject'] for r in checks)),
               blind_zero=True,controls=control,adequate={a:control and v for a,v in zip(ARMS,ok)},
               wham_power_claim=False,unit_claim=False)
    return rows,ss,diff,gates


def array(x):
    z=io.BytesIO()
    np.save(z,x,allow_pickle=False)
    return z.getvalue()


def main(check):
    tic=time.process_time()
    ledger=sources()
    cal,calrows,table,tests=archived()
    dif,tails=experiments(cal)
    rows,ss,diff,gates=summary(tails,tests)
    out={'s124-rates.csv':tab(calrows),'s124-checks.csv':tab(tests),'s124-power.csv':tab(rows),
         's124-null.csv':tab(ss),'s124-contrast.csv':tab(diff),'s124-gates.json':encode(gates),
         's124-stat.npy':array(table),'s124-dif.npy':array(dif),'s124-tails.npy':array(tails)}
    for name,data in out.items():
        output(name,data,check)
    ledger['outputs']={n:digest(n) for n in out}
    output('s124-ledger.json',encode(ledger),check)
    print('PASS S124 evaluation',digest('s124-ledger.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions and optional --check')
    with threadpool_limits(1):
        main('--check' in sys.argv)
