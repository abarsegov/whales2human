"""S118. Replicate S117 on three panels, then evaluate a separate lag endpoint."""
from pathlib import Path
from math import comb
import io,sys,csv,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,ARMS,read,index,tab,encode,output,digest
from s114_score import load
from s118_lock import pins,lag
import s117_score as scan

PANELS=[('G12',0,12),('I00',3,0),('G00',0,0)]
PAIRS=['GI','CI','SI','GC','GS']
LAWS='GCSI'


def panel(bank,y,c,start):
    sl=slice(start,start+12)
    v=y[sl,:,c].ravel()
    m=abs(v)
    order=np.argsort(m)
    assert len(order)==720 and (np.diff(m[order])>0).all() and (m>0).all()
    group=2*(order//30)+(v[order]>0).astype(int)
    slot=order%30
    values=[bank[a][sl,:,c].swapaxes(-1,-2).reshape(720,2) for a in 'HBDT']
    for q in (m,np.digitize(m,[1250.,3750.]),np.digitize(m,[5000/6,2500,25000/6])):
        values.append(np.repeat(q[:,None],2,axis=1))
    return np.stack(values)[:,order,:],group,slot


def contrast(z):
    assert z.shape==(24,2) and np.isfinite(z).all()
    pos=int((z.min(1)>1.e-12).sum())
    neg=int((z.max(1)<-1.e-12).sum())
    p=min(1.,sum(comb(24,j) for j in range(max(pos,neg),25))/2**23)
    med=np.median(z,axis=0)
    dr=1 if pos>neg else -1
    flag=dr if p<=0.01 and (dr*med>=0.1).all() else 0
    return dict(positive=pos,negative=neg,other=24-pos-neg,p=p,
                median0=float(med[0]),median30=float(med[1]),flag=flag)


def temporal(values):
    means=[]
    draws=[]
    contrasts=[]
    flags={}
    for a,raw in values.items():
        x=raw.mean(1)
        assert x.shape==(24,4,2)
        for j,c in enumerate(LAWS):
            avg=x[:,j].mean(0)
            means.append(dict(arm=a,law=c,mean0=avg[0],mean30=avg[1]))
            for d,(u,v) in enumerate(x[:,j]):
                draws.append(dict(arm=a,law=c,draw=d,lag0=u,lag30=v))
        flags[a]={}
        for pair in PAIRS:
            delta=x[:,LAWS.index(pair[0])]-x[:,LAWS.index(pair[1])]
            r=contrast(delta)
            flags[a][pair]=r['flag']
            contrasts.append(dict(arm=a,pair=pair,**r))
    controls=flags['Y']['GI']==-1 and not any(flags['T'].values())
    alternating=controls and flags['H']['GI']==-1
    specific=alternating and flags['H']['GC']==flags['H']['GS']==-1
    result=dict(flags=flags,controls=controls,alternation=alternating,separation=specific)
    return means,draws,contrasts,result


def record(label,c,start,y,arms,rows):
    sign=np.sign(y[start:start+12,:,c])
    flips=int((sign[...,1:]!=sign[...,:-1]).sum())
    controls=arms['M']['passes'] and not arms['K']['passes'] and not arms['T']['passes']
    h=[r for r in rows if r['arm']=='H']
    assert len(h)==6
    negative=all(int(r['negative'])==int(r['partitions']) for r in h)
    row=dict(panel=label,flips=flips,edges=696,controls=controls,negative=negative,
             passed=controls and negative and arms['H']['passes'])
    for a in scan.ARMS:
        row[a+'_max']=arms[a]['max_p']
        row[a+'_both']=arms[a]['both']
    return row


def main(check):
    start_cpu=time.process_time()
    log=read('s118-lock.json')
    assert log==dict(**pins(),lag=digest('s118-lag.npy'),eligible=384)
    lags=np.load(ROOT/'s118-lag.npy',allow_pickle=False)
    load()
    truth=read('s99-truth.json')
    ids=index(99)
    assert np.array_equal(ids.ravel(),np.ravel(truth['index']))
    ix=ids[:,:4].transpose(0,3,1,2)
    y=np.array([[truth['settings'][d][r]['delays'] for r in range(2)] for d in range(24)])*1000
    assert y.shape==(24,2,4,30) and np.isfinite(y).all() and (abs(y)<5000).all()
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        bank={a:p[a][ix] for a in 'HBDT'}
    prior=read('s117-gates.json')
    with (ROOT/'s117-summary.csv').open(newline='') as f:
        rec=record('I12',3,12,y,prior['arms'],list(csv.DictReader(f)))
    assert rec['passed'] and prior['reject_two_common_cuts']
    records=[rec]
    rows=[]
    total=[]
    status={}
    part,dist=scan.cuts(720),scan.tails(720)
    assert len(part[0])==258841
    for label,c,start in PANELS:
        data,group,slot=panel(bank,y,c,start)
        counts=[]
        sub=[]
        arms={}
        for a,x in zip(scan.ARMS,data):
            info,arms[a],votes=scan.analyze(a,x,group,slot,part,dist)
            sub.extend(dict(panel=label,**r) for r in info)
            counts.append(votes)
        rows.extend(sub)
        total.append(counts)
        records.append(record(label,c,start,y,arms,sub))
        status[label]=arms
    values={a:lags[i][ix] for i,a in enumerate(ARMS)}
    for a,x in [('Y',y),('M',abs(y))]:
        values[a]=np.repeat(lag(x)[...,None],2,axis=-1)
    means,draws,contrasts,result=temporal(values)
    verdict=dict(partitions=len(part[0]),panels=status,controls=all(r['controls'] for r in records),
                 transfer=all(r['passed'] for r in records),temporal=result,unit_claim=False)
    buf=io.BytesIO()
    np.save(buf,np.asarray(total,dtype='<u2'),allow_pickle=False)
    files={'s118-scan.csv':tab(rows),'s118-transfer.csv':tab(records),'s118-votes.npy':buf.getvalue(),
           's118-means.csv':tab(means),'s118-draws.csv':tab(draws),'s118-contrasts.csv':tab(contrasts),
           's118-gates.json':encode(verdict)}
    for n,b in files.items():
        output(n,b,check)
    ledger=dict(lock=digest('s118-lock.json'),outputs={n:digest(n) for n in files})
    output('s118-ledger.json',encode(ledger),check)
    cpu=time.process_time()-start_cpu
    assert cpu<1000
    print('PASS S118 evaluation',digest('s118-ledger.json'),'CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
