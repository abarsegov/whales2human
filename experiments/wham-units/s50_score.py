"""S50. Displacement effects with matched and distant preceding pulse groups."""
import sys,json,csv,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import predict,MODEL,sha,code,z
from s50_source import POLICIES,STATES
SEAL=ROOT/'s50-seal.json'
LEDGER=ROOT/'s50-ledger.json'
DATA=ROOT/'s50-tracks.npz'
GATES=ROOT/'s50-gates.json'
PAIRS=(('Solo','Local'),('Solo','Early'),('Solo','Late'),('Early','Local'),('Late','Local'),('Early','Late'))
FACTORS=STATES+('LocalGap','EarlyGap','LateGap','LEarly','LLate','Remote')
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
    assert len(m['ids'])==len(set(r['input'] for r in m['ids']))==768
    with np.load(DATA,allow_pickle=False) as f:
        return f['tracks'],f['ticks'],f['targets']


def quantities(t):
    assert t.shape==(24,2,8,2,6,459) and np.isfinite(t).all()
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
        info[key]={}
        for d,j in np.ndindex(24,8):
            a,b=m[d,i,j],r[d,i,j]
            rows.append(dict(draw=d,policy=key,edit=j,matched=a,rotated=b,gap=a-b))
        for j,state in enumerate(STATES):
            x,y=[w[:,i,2*j:2*j+2].mean(1) for w in (m,r)]
            wins=int((x-y>=.40).sum())
            ma,ro,gap=map(lambda v:float(np.median(v)),[x,y,x-y])
            info[key][state]=dict(matched=ma,rotated=ro,gap=gap,wins=wins,
                                  passed=ma>=.50 and abs(ro)<=.10 and wins>=20)
    return rows,info


def edits(x):
    simple=x[1::2]-x[::2]
    gaps=(simple[:3]-simple[3])/2
    contrasts=(simple[[0,0,1]]-simple[[1,2,2]])/2
    return np.concatenate((simple,gaps,contrasts))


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


def forecast(x,src,offset):
    y=src[::-1]
    gain=1-np.sum((x-y)**2,axis=1)/np.maximum(np.sum(x*x,axis=1),1.e-12)
    a=np.linalg.norm(x,axis=1)
    b=np.linalg.norm(y,axis=1)
    excess=np.sum(x*(y-np.roll(y,offset,axis=1)),axis=1)/np.maximum(a*b,1.e-20)
    excess[np.minimum(a,b)<1.e-10]=0.
    shared=np.mean(x[0]*x[1])
    q=1-np.mean(np.prod(x-src,axis=0))/shared if shared>=.01 else 0.
    return dict(gain_B=gain[0],gain_E=gain[1],excess_B=excess[0],excess_E=excess[1],
                shared=shared,q=q,forecast=int(gain.min()>0 and excess.min()>=.30))


def score(arms,ticks,targets):
    assert np.all(ticks[0]-ticks[1]==3000000)
    allrows,comparisons=[],[]
    hits,flags={},{}
    for d in range(24):
        diff=abs(targets[d,:,None]*176400-ticks.sum(0))
        frame=diff.argmin(1)
        assert np.max(diff.min(1))<=24576000
        idx=(frame[:,None]-12+np.arange(15)).ravel()
        assert len(set(idx))==75 and idx.min()>=0 and idx.max()<435
        for i,policy in enumerate(POLICIES):
            for key in AXES:
                delta=edits(arms[key][d,i])
                for region in REGIONS:
                    data=delta if region=='Full' else delta[:,:,idx]
                    for effect,x in zip(FACTORS,data):
                        result=measure(x,217 if region=='Full' else 30)
                        if ((key=='A' and region=='Tail') or (key in ('L','A') and effect not in STATES)):
                            assert max(result['rms_B'],result['rms_E'])<1.e-10
                        hits[d,policy,key,effect,region]=result['hit']
                        allrows.append(dict(draw=d,policy=policy,axis=key,effect=effect,region=region,**result))
                    if key in ('C','R','O'):
                        for src,state in PAIRS:
                            stats=forecast(data[STATES.index(state)],data[STATES.index(src)],
                                           217 if region=='Full' else 30)
                            flags[d,policy,key,src,state,region]=stats['forecast']
                            comparisons.append(dict(draw=d,policy=policy,axis=key,source=src,
                                                    state=state,region=region,**stats))
    return allrows,hits,comparisons,flags


def decide(info,hits,flags):
    local=sum(all(hits[d,p,'A',e,'Full'] for p in POLICIES for e in STATES) for d in range(24))
    valid=local>=20 and all(item['passed'] for v in info.values() for item in v.values())
    individual=tuple(a+'_'+s+'_'+t for s,t in PAIRS for a in ('C','R','O','Joint'))
    names=FACTORS+('Persistence','Proximity','Omission')+individual
    series={e:np.zeros((24,2),np.int64) for e in names}
    for d in range(24):
        for r,region in enumerate(REGIONS):
            for e in FACTORS:
                series[e][d,r]=all(hits[d,p,k,e,region] for p in POLICIES for k in ('R','O'))
            series['Persistence'][d,r]=all(series[e][d,r] for e in STATES)
            series['Proximity'][d,r]=series['LEarly'][d,r] and series['LLate'][d,r]
            series['Omission'][d,r]=series['EarlyGap'][d,r] and series['LateGap'][d,r]
            for s,t in PAIRS:
                tag='_'+s+'_'+t
                for a in 'CRO':
                    series[a+tag][d,r]=all(flags[d,p,a,s,t,region] and hits[d,p,a,t,region] and
                                           hits[d,p,a,s,region] for p in POLICIES)
                series['Joint'+tag][d,r]=all(series[a+tag][d,r] for a in 'CRO')
    counts={}
    per=[]
    for e,t in series.items():
        counts[e]=dict(Full=int(t[:,0].sum()),Tail=int(t[:,1].sum()),Both=int(t.prod(1).sum()))
        for d,(full,tail) in enumerate(t):
            per.append(dict(draw=d,effect=e,Full=full,Tail=tail,Both=full*tail))
    passes={e:(local>=20 if e.startswith('C_') else valid) and row['Both']>=20 for e,row in counts.items()}
    for e in ('Proximity','Omission'):
        passes[e] &= counts['Remote']['Both']<=3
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
    metrics,hits,preds,flags=score(arms,ticks,targets)
    gates,per=decide(info,hits,flags)
    tables=dict(measures=metrics,transfer=trans,draws=per,summary=summarize(metrics),predictions=preds)
    assert list(map(len,tables.values()))==[5760,384,888,240,1728]
    with GATES.open('x') as f:
        json.dump(gates,f,indent=2,allow_nan=False)
    files={GATES.name:sha(GATES)}
    for name,table in tables.items():
        path=ROOT/('s50-'+name+'.csv')
        with path.open('x',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(table)
        files[path.name]=sha(path)
    with LEDGER.open('x') as f:
        json.dump(dict(seal=sha(SEAL),files=files,cpu=time.process_time()-start),f,indent=2)
    print('Sealed S50 outcomes',sha(LEDGER),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
