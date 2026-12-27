"""S46. Locked effects of identical edits and timing prediction across receivers."""
import sys,json,csv,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import predict,NAMES,MODEL,sha,code,z
from s46_source import CONTEXTS
AXES='CZSUHA'
LAGS=np.arange(-5,15)
SEAL=ROOT/'s46-seal.json'
LEDGER=ROOT/'s46-ledger.json'
DATA=ROOT/'s46-tracks.npz'


def load():
    m=json.loads(SEAL.read_text())
    assert sha(DATA)==m['tracks'] and m['energy_error']<1.e-12 and m['projection_error']<1.e-8
    assert m['fit']=='33d1525cd73b173a1cf9506c09687d35a7a26b8e8bb4d7a16531182d163ecef6'
    assert sha(MODEL)=='1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea'
    assert code(ROOT/'s45_fit.py')=='9898d5259f7cc1539ede56b9865f5e9804587ebe48979836d6eea267fdcf2834'
    assert all(code(ROOT/k)==v for k,v in m['sources'].items())
    assert len(m['ids'])==len(set(r['input'] for r in m['ids']))==480
    with np.load(DATA,allow_pickle=False) as f:
        return f['tracks'],f['ticks'],f['targets']


def effects(t,clock,targets):
    curves=np.empty((24,5,2,6,20))
    assert np.all(clock[0]-clock[1]==3000000)
    for d in range(24):
        for v in range(2):
            distance=abs(targets[d,:,None]*88200-clock[v][None,:])
            j=distance.argmin(1)
            assert np.max(distance.min(1))<=12288000
            offsets=j[:,None]+LAGS
            assert offsets.min()>=0 and offsets.max()<459
            delta=t[d,:,1,v]-t[d,:,0,v]
            curves[d,:,v]=delta[:,:,offsets].mean(-2)
    assert np.isfinite(curves).all()
    return curves


def analyze(x):
    peak=LAGS[np.argmax(x,-1)]
    amp=np.max(x,-1)
    ref=np.sqrt(np.mean(x[...,:4]**2,axis=-1))
    prom=amp/np.maximum(1.e-12,ref)
    dev=np.linalg.norm(x-x[:,:1],axis=-1)/np.maximum(np.linalg.norm(x[:,:1],axis=-1),1.e-12)
    def hits(a,pos):
        return (abs(peak[...,a]-pos)<=1)&(prom[...,a]>=3)
    # Joint requirements for each draw, both receivers.
    control=hits(4,0)&hits(5,0)
    fixed=hits(0,7)
    follow=hits(0,np.array([0,4,7,10,0])[:,None])[:,1:4]
    stable=dev[:,1:,:,0]<=.30
    accept=[test.all((1,2)) for test in (control,fixed,follow,stable)]
    assert not np.any(accept[1]&accept[2])
    per=[dict(draw=d,localization=int(a),fixed=int(b),following=int(c),stable=int(e))
         for d,(a,b,c,e) in enumerate(zip(*accept))]
    totals={k:sum(row[k] for row in per) for k in list(per[0])[1:]}
    gates={k:totals['localization']>=20 and n>=20 for k,n in totals.items()}
    raw=[]
    summary=[]
    for d,c,v,a in np.ndindex(24,5,2,6):
        i=(d,c,v,a)
        left=dict(draw=d,context=CONTEXTS[c],view='BE'[v],axis=AXES[a])
        for lag,y in zip(LAGS,x[i]):
            raw.append(dict(**left,lag=lag,delta=y))
        summary.append(dict(**left,peak=peak[i],amplitude=amp[i],amplitude7=x[i][12],
                            reference=ref[i],prominence=prom[i],difference=dev[i]))
    results=[]
    medians=[]
    for c,label in enumerate(CONTEXTS):
        for a,key in enumerate(AXES):
            data=x[:,c,:,a]
            cor=np.mean(z(data[:,0])*z(data[:,1]),axis=1)
            for v,view in enumerate('BE'):
                for lag,val in zip(LAGS,np.median(data[:,v],axis=0)):
                    medians.append(dict(context=label,axis=key,view=view,lag=lag,delta=val))
            both=lambda pos:int(hits(a,pos)[:,c,:].all(1).sum())
            at_gap=both([0,4,7,10,0][c]) if 1<=c<=3 else ''
            results.append(dict(context=label,axis=key,B=float(np.median(peak[:,c,0,a])),
                E=float(np.median(peak[:,c,1,a])),zero=both(0),seven=both(7),interval=at_gap,
                stable=int((dev[:,c,:,a]<=.30).all(1).sum()),similarity=float(np.median(cor)),
                height0=float(np.median(data[:,:,5].mean(1))),height7=float(np.median(data[:,:,12].mean(1))),
                max_difference=float(np.median(dev[:,c,:,a].max(1)))))
    return dict(profiles=raw,peaks=summary,draws=per,summary=results,curves=medians),dict(counts=totals,gates=gates)


def regress(t):
    model=json.loads(MODEL.read_text())
    source=t[:,:,1,0,5]
    target=z(t[:,:,1,1,0,12:-12])
    assert source.shape==(24,5,459) and target.shape==(24,5,435)
    shifted=np.roll(target,217,axis=-1)
    details=[]
    overall=[]
    for name in NAMES:
        predicted=z(predict(source,name,model))
        for c,label in enumerate(CONTEXTS):
            r=np.mean(predicted[:,c]*target[:,c],axis=1)
            q=np.mean(predicted[:,c]*shifted[:,c],axis=1)
            for d in range(24):
                details.append(dict(draw=d,context=label,model=name,matched=r[d],rotated=q[d],gap=r[d]-q[d]))
            m,b=np.median(r),np.median(q)
            wins=int(np.sum(r-q>=.40))
            overall.append(dict(context=label,model=name,matched=m,rotated=b,gap=np.median(r-q),
                                wins=wins,passed=int(m>=.50 and abs(b)<=.10 and wins>=20)))
    across={name:all(bool(row['passed']) for row in overall if row['model']==name) for name in NAMES}
    return details,overall,across


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    start=time.process_time()
    t,ticks,targets=load()
    predictions,transfer,across=regress(t)
    rows,result=analyze(effects(t,ticks,targets))
    rows.update(predictions=predictions,transfer=transfer)
    result['transfer']=across
    assert list(map(len,rows.values()))==[28800,1440,24,30,1200,360,15]
    files={}
    for name,table in rows.items():
        path=ROOT/('s46-'+name+'.csv')
        with path.open('x',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(table)
        files[path.name]=sha(path)
    stamp=dict(seal=sha(SEAL),files=files,results=result,cpu=time.process_time()-start)
    with LEDGER.open('x') as f:
        json.dump(stamp,f,indent=2,allow_nan=False)
    print('Sealed S46 outcomes',sha(LEDGER),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
