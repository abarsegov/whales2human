"""S121 coordinate and order diagnostics after the rank lock."""
from pathlib import Path
from math import comb
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,ARMS,index,read,digest,tab,encode,output
from s119_core import exact
from s120_core import weight,count
from s121_lock import MODES,pins
LAWS='GCSI'


def assess(z,t):
    assert z.shape==t.shape==(24,2,4,2,30)
    energy=(t*t).sum((1,2,4))
    assert energy.min()>0
    losses=np.stack([((z-t)**2).sum((1,2,4)),((z+t)**2).sum((1,2,4))])
    victories=(losses<energy).all(2).sum(1)
    best=int(victories.argmax())
    polarity=1-2*best
    k=int(victories[best])
    p=min(1.,sum(comb(24,j) for j in range(k,25))/2**23)
    diff=polarity*z-t
    pooled=1-losses[best].sum(0)/energy.sum(0)
    mae=abs(diff).mean((0,1,2,4))
    bylaw=1-(diff*diff).sum((0,1,4))/(t*t).sum((0,1,4))
    agreement=np.mean(np.sign(z[:,:,:,0])==np.sign(z[:,:,:,1]))
    ok=p<=.025 and pooled.min()>=.25 and bylaw.min()>0.
    summary=dict(plus=int(victories[0]),minus=int(victories[1]),polarity=polarity,p=p,
                 skill0=pooled[0],skill30=pooled[1],mae0=mae[0],mae30=mae[1],
                 sign_agreement=agreement,passed=int(ok))
    for c,values in zip(LAWS,bylaw):
        summary[c+'0'],summary[c+'30']=values
    rows=[]
    skills=1-losses/energy
    for d in range(24):
        rows.append(dict(draw=d,plus0=skills[0,d,0],plus30=skills[0,d,1],
                         minus0=skills[1,d,0],minus30=skills[1,d,1]))
    return summary,rows


def combine(d):
    assert d.shape==(24,2,2)
    low=d.min((1,2))
    high=d.max((1,2))
    return np.where(low>0,low,np.where(high<0,high,0.))


def timing(z):
    scores=exact(z)
    assert np.isfinite(scores).all()
    rows=[]
    for j,c in enumerate([2,3]):
        q=weight(combine(scores[:,:,0,:,j]-scores[:,:,c,:,j]))
        n=count(q)
        rows.append(dict(pair=['GS','GI'][j],plus=int((q>0).sum()),minus=int((q<0).sum()),
                         zero=int((q==0).sum()),positive=int(q[q>0].sum()),negative=int(-q[q<0].sum()),
                         assignments=n,p=n/2**24,passed=int(n*40<=2**24)))
    return rows


def decisions(targets,temporal):
    controls=(targets['Y']==[True,False] and targets['M']==[False,True] and
              targets['U'][0] and not any(targets['T']))
    checks=all(temporal['Y']) and not any(temporal['M']+temporal['T'])
    signed=controls and targets['H'][0]
    return dict(coordinates=targets,temporal=temporal,controls=controls,time_controls=checks,
                signed=signed,folded=controls and targets['H'][1],
                mechanism=signed and checks and all(temporal['H']),unit_claim=False)


def main(check):
    start=time.process_time()
    lock=read('s121-lock.json')
    assert all(lock[k]==v for k,v in pins(False).items())
    for key,name in [('raw','s121-raw.npy'),('ranks','s121-ranks.npy'),('scales','s121-scales.csv')]:
        assert lock[key]==digest(name)
    ranks=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    ids=index(99)
    truth=read('s99-truth.json')
    assert np.array_equal(ids.ravel(),np.ravel(truth['index']))
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        for b in [102,99]:
            ix=index(b)
            k=p['keep'+str(b)]
            assert k[ix[:,:4]].all() and not k[ix[:,4]].any()
            assert (p['counts'+str(b)][ix[:,:4]]==30).all()
    y=np.array([[truth['settings'][d][r]['delays'] for r in range(2)] for d in range(24)])/5
    y=np.repeat(y[:,:,:,None,:],2,axis=3)
    m=2*abs(y)-1
    assert y.shape==(24,2,4,2,30) and abs(y).max()<1
    loc=ids[:,:4].transpose(0,3,1,2)
    inputs=[(a,mode,ranks[i,j][loc]/23041.) for i,a in enumerate(ARMS) for j,mode in enumerate(MODES)]
    inputs.extend([('Y','G',y),('M','G',m)])
    summaries=[]
    draws=[]
    series=[]
    labels={}
    switches={}
    for a,mode,z in inputs:
        ok=[]
        for name,t in [('signed',y),('folded',m)]:
            row,records=assess(z,t)
            summaries.append(dict(arm=a,mode=mode,target=name,**row))
            draws.extend(dict(arm=a,mode=mode,target=name,**v) for v in records)
            ok.append(bool(row['passed']))
        timing_rows=timing(z)
        series.extend(dict(arm=a,mode=mode,**v) for v in timing_rows)
        if mode=='G':
            labels[a]=ok
            switches[a]=[bool(r['passed']) for r in timing_rows]
    gates=decisions(labels,switches)
    files={'s121-skills.csv':tab(summaries),'s121-draws.csv':tab(draws),
           's121-temporal.csv':tab(series),'s121-gates.json':encode(gates)}
    for n,b in files.items():
        output(n,b,check)
    ledger=dict(lock=digest('s121-lock.json'),outputs={n:digest(n) for n in files})
    output('s121-ledger.json',encode(ledger),check)
    print('PASS S121 evaluation',digest('s121-ledger.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
