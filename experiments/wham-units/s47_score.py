"""S47. Fixed order contrasts, transfer and within-draw decisions."""
import sys,json,csv,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import predict,MODEL,sha,code,z
from s47_source import POLICIES
SEAL=ROOT/'s47-seal.json'
LEDGER=ROOT/'s47-ledger.json'
DATA=ROOT/'s47-tracks.npz'
GATES=ROOT/'s47-gates.json'
FACTORS=('Far','Near','Joint')
REGIONS=('Full','Tail')
AXES=('C','A','H','L','R','O')


def load():
    m=json.loads(SEAL.read_text())
    assert sha(DATA)==m['tracks'] and m['projection_error']<1e-8
    assert all(r['pulse']<1e-12 and r['matched']<1e-10 for r in m['energy_error'])
    assert m['fit']=='33d1525cd73b173a1cf9506c09687d35a7a26b8e8bb4d7a16531182d163ecef6'
    assert sha(MODEL)=='1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea'
    assert code(ROOT/'s45_fit.py')=='9898d5259f7cc1539ede56b9865f5e9804587ebe48979836d6eea267fdcf2834'
    assert all(code(ROOT/k)==v for k,v in m['sources'].items())
    assert len(m['ids'])==len(set(r['input'] for r in m['ids']))==384
    with np.load(DATA,allow_pickle=False) as f:
        return f['tracks'],f['ticks'],f['targets']


def quantities(t):
    assert t.shape==(24,2,4,2,6,459) and np.isfinite(t).all()
    model=json.loads(MODEL.read_text())
    # No edit labels or terminal times enter the ordinary S45 prediction.
    old=predict(t[...,5,:],'L12',model)
    target=z(t[...,0,12:-12])
    pred=z(old[:,:,:,0])
    y=target[:,:,:,1]
    matched=(pred*y).mean(-1)
    rotated=(pred*np.roll(y,217,axis=-1)).mean(-1)
    orig=z(t[...,0,:])[...,12:-12]-old
    def pool(x):
        sd=x.std((2,4),keepdims=True)
        assert sd.min()>1e-12
        return (x-x.mean((2,4),keepdims=True))/sd
    a=pool(t[...,5,:])
    h=pool(t[...,4,:])[...,12:-12]
    c=pool(t[...,0,:])[...,12:-12]
    block=np.lib.stride_tricks.sliding_window_view(a,25,axis=-1)
    m=model['L12']
    linear=((block-m['mean'])/m['sd'])@m['beta']+m['intercept']
    arms=dict(C=c,A=a[...,12:-12],H=h,L=linear,R=c-linear,O=orig)
    return arms,matched,rotated


def transfer(m,r):
    rows=[]
    info={}
    for i,key in enumerate(POLICIES):
        for d,j in np.ndindex(24,4):
            a,b=m[d,i,j],r[d,i,j]
            rows.append(dict(draw=d,policy=key,edit=j,matched=a,rotated=b,gap=a-b))
        x,y=m[:,i].mean(1),r[:,i].mean(1)
        wins=int((x-y>=.40).sum())
        ma,ro,gap=map(lambda v:float(np.median(v)),[x,y,x-y])
        info[key]=dict(matched=ma,rotated=ro,gap=gap,wins=wins,
                       passed=ma>=.50 and abs(ro)<=.10 and wins>=20)
    return rows,info


def edits(x):
    x0,x1,x2,x3=x
    return (x2+x3-x0-x1)/2,(x1+x3-x0-x2)/2,(x3-x2-x1+x0)/2


def measure(x,offset):
    a,b=np.sqrt(np.mean(x*x,axis=1))
    sync=shift=0.
    if min(a,b)>=1.e-10:
        norm=np.linalg.norm(x,axis=1)
        left,right=x/norm[:,None]
        sync=left@right
        shift=left@np.roll(right,offset)
    return dict(rms_B=a,rms_E=b,sync=sync,shift=shift,excess=sync-shift,
                hit=int(min(a,b)>=.10 and sync-shift>=.30))


def score(arms,ticks,targets):
    assert np.all(ticks[0]-ticks[1]==3000000)
    allrows=[]
    hits={}
    for d in range(24):
        diff=abs(targets[d,:,None]*176400-ticks.sum(0))
        frame=diff.argmin(1)
        assert np.max(diff.min(1))<=24576000
        idx=(frame[:,None]-12+np.arange(15)).ravel()
        assert len(set(idx))==75 and idx.min()>=0 and idx.max()<435
        for i,policy in enumerate(POLICIES):
            for key in AXES:
                for effect,x in zip(FACTORS,edits(arms[key][d,i])):
                    for region in REGIONS:
                        result=measure(x if region=='Full' else x[:,idx],217 if region=='Full' else 30)
                        if ((key=='A' and region=='Tail') or (key=='L' and region=='Tail' and effect=='Far')
                            or (key in ('L','A') and effect=='Joint')):
                            assert max(result['rms_B'],result['rms_E'])<1.e-10
                        hits[d,policy,key,effect,region]=result['hit']
                        allrows.append(dict(draw=d,policy=policy,axis=key,effect=effect,region=region,**result))
    return allrows,hits


def decide(info,hits):
    local=sum(all(hits[d,p,'A',e,'Full'] for p in POLICIES for e in ('Far','Near')) for d in range(24))
    valid=local>=20 and all(z['passed'] for z in info.values())
    counts={}
    per=[]
    for e in FACTORS:
        table=[]
        for d in range(24):
            flags={r:int(all(hits[d,p,k,e,r] for p in POLICIES for k in ('R','O'))) for r in REGIONS}
            flags['Both']=flags['Full']*flags['Tail']
            table.append(flags)
            per.append(dict(draw=d,effect=e,**flags))
        counts[e]={r:sum(t[r] for t in table) for r in ('Full','Tail','Both')}
    passes={e:valid and counts[e]['Both']>=20 for e in FACTORS}
    return dict(transfer=info,local=local,valid=valid,counts=counts,passes=passes),per


def summarize(rows):
    data=[]
    for p in POLICIES:
        for axis in AXES:
            for effect in FACTORS:
                for region in REGIONS:
                    z=[r for r in rows if (r['policy'],r['axis'],r['effect'],r['region'])==(p,axis,effect,region)]
                    assert len(z)==24
                    result={k:np.median([t[k] for t in z]) for k in ('rms_B','rms_E','sync','shift','excess')}
                    data.append(dict(policy=p,axis=axis,effect=effect,region=region,**result,hits=sum(t['hit'] for t in z)))
    return data


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    start=time.process_time()
    t,ticks,targets=load()
    arms,m,r=quantities(t)
    trans,info=transfer(m,r)
    metrics,hits=score(arms,ticks,targets)
    gates,per=decide(info,hits)
    tables=dict(measures=metrics,transfer=trans,draws=per,summary=summarize(metrics))
    assert list(map(len,tables.values()))==[1728,192,72,72]
    with GATES.open('x') as f:
        json.dump(gates,f,indent=2,allow_nan=False)
    files={GATES.name:sha(GATES)}
    for name,table in tables.items():
        path=ROOT/('s47-'+name+'.csv')
        with path.open('x',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(table)
        files[path.name]=sha(path)
    with LEDGER.open('x') as f:
        json.dump(dict(seal=sha(SEAL),files=files,cpu=time.process_time()-start),f,indent=2)
    print('Sealed S47 outcomes',sha(LEDGER),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
