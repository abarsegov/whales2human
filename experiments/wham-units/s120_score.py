"""Frozen S120 matched simulation, exact aggregation and retrospective readout."""
from pathlib import Path
import io,sys,time
import numpy as np
from scipy.stats import beta,binom
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,output,encode,tab
from s120_core import TRIALS,N,DEN,THRESH,PAIRS,trial,sample,scores,weight,direction,count,consensus
PRIOR='3d0705de4d887c5480fcefcfff7e3f7d0ce20a74cac212c4a55a72f70b045eb7'
CODE=['s120-plan.md','s120_core.py','s120_score.py','s120_examples.py']


def pins():
    assert digest('s119-ledger.json')==PRIOR
    ledger=read('s119-ledger.json')
    assert digest('s119-lock.json')==ledger['lock']
    for n,h in read('s119-lock.json')['code'].items():
        assert digest(n)==h
    for n in ('s119-gates.json','s119-archive.npy'):
        assert digest(n)==ledger['outputs'][n]
    prior=read('s119-gates.json')
    assert not prior['checks'] and not prior['followup'] and not prior['pilot']['controls']
    assert not prior['pilot']['stable'] and not prior['simulation']['adequate']
    return dict(prior=PRIOR,code={n:digest(n) for n in CODE})


def simulate():
    dif=np.empty((TRIALS,2,2,N))
    values=np.empty((TRIALS,16),np.int64)
    for i in range(TRIALS):
        x,r=sample(i)
        dif[i]=scores(x)
        values[i]=trial(dif[i],r)
        if i%256==255:
            print('Completed',i+1,flush=True)
    assert np.isfinite(dif).all() and values.min()>=0 and values.max()<=DEN
    return dif,values


def row(axis,method,pair,ok):
    k=int(ok.sum())
    a=.01/40
    lo=float(beta.ppf(a,k,TRIALS-k+1)) if k else 0.
    hi=float(beta.ppf(1-a,k+1,TRIALS-k)) if k<TRIALS else 1.
    return dict(axis=axis,method=method,pair=pair,success=k,trials=TRIALS,
                low=lo,rate=k/TRIALS,high=hi)


def summarize(values):
    hit=values<=THRESH
    rows=[]
    for i,axis in enumerate('EA'):
        for j,method in enumerate('WFQ'):
            k=6*i+2*j
            gs=hit[:,k]
            gi=hit[:,k+1]
            rows.extend([row(axis,method,'GS',gs),row(axis,method,'GI',gi),
                         row(axis,method,'joint',gs&gi)])
    enough=rows[-1]['low']>=.8
    assert (values[:,14]>=values[:,15]).all()
    rows.append(row('E','definite','GS',hit[:,14]))
    rows.append(row('E','possible','GS',hit[:,15]))
    f=hit[:,8]
    q=hit[:,10]
    gain=int((q&~f).sum())
    loss=int((f&~q).sum())
    p=float(binom.sf(gain-1,gain+loss,.5)) if gain+loss else 1.
    null={}
    for j,key in enumerate(PAIRS):
        ct=int(hit[:,12+j].sum())
        null[key]=dict(rejections=ct,p=float(binom.sf(ct-1,TRIALS,.025)))
    valid=all(r['p']>.005 for r in null.values())
    status=dict(null=null,controls=valid,adequate=enough,gains=gain,losses=loss,p=p,
                improvement=valid and p<=.025,unit_claim=False,release=False)
    return rows,status


def archive():
    x=np.load(ROOT/'s119-archive.npy',allow_pickle=False)
    assert x.shape==(7,48,4,2,2,2) and np.isfinite(x).all()
    rows=[]
    for name,y in zip('HBDUTYM',x):
        for j,c in enumerate((2,3)):
            d=y[:,0,:,:,j]-y[:,c,:,:,j]
            z=consensus(d)
            assert np.array_equal(consensus(-d),-z)
            f=direction(z)
            q=weight(z)
            nf,nq=count(f),count(q)
            per=[count(weight(consensus(d[:,:,k:k+1]))) for k in (0,1)]
            rows.append(dict(arm=name,pair=PAIRS[j],positive=int((f>0).sum()),negative=int((f<0).sum()),
                             zero=int((f==0).sum()),weighted_pairs=int((q!=0).sum()),
                             qplus=int(q[q>0].sum()),qminus=int(-q[q<0].sum()),
                             f_count=nf,q_count=nq,f_p=nf/DEN,q_p=nq/DEN,
                             rule16=per[0],rule32=per[1]))
    return rows


def pack(a):
    b=io.BytesIO()
    np.save(b,a,allow_pickle=False)
    return b.getvalue()


def main(check):
    start=time.process_time()
    log=pins()
    dif,values=simulate()
    power,gates=summarize(values)
    pilot=archive()
    files={'s120-diffs.npy':pack(dif),'s120-counts.npy':pack(values),
           's120-power.csv':tab(power),'s120-pilot.csv':tab(pilot),'s120-gates.json':encode(gates)}
    for name,data in files.items():
        output(name,data,check)
    log['outputs']={n:digest(n) for n in files}
    output('s120-ledger.json',encode(log),check)
    elapsed=time.process_time()-start
    assert elapsed<2150
    print('PASS S120 evaluation',digest('s120-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
