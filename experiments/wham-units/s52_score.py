"""S52. Displacement effects with matched and distant preceding pulse groups."""
import sys,json,csv,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import predict,MODEL,sha,code,z
from s52_source import POLICIES,STATES
SEAL=ROOT/'s52-seal.json'
LEDGER=ROOT/'s52-ledger.json'
DATA=ROOT/'s52-tracks.npz'
GATES=ROOT/'s52-gates.json'
FACTORS=STATES+('LocalGap','EarlyGap','LateGap','Remote')+tuple(
    m+k for m in ('Core','Wide') for k in ('In','Out','WithIn','WithOut','Cross'))
GROUPS=dict(Persistence=STATES,RemoteContext=('EarlyGap','LateGap'),
            Exterior=('CoreOut','CoreWithIn','WideOut','WideWithIn'))
REGIONS=('Full','Tail')



def load():
    m=json.loads(SEAL.read_text())
    assert sha(DATA)==m['tracks'] and m['projection_error']<1e-8
    assert all(r['pulse']<1e-12 and r['matched']<1e-10 for r in m['energy_error'])
    assert m['fit']=='33d1525cd73b173a1cf9506c09687d35a7a26b8e8bb4d7a16531182d163ecef6'
    assert sha(MODEL)=='1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea'
    assert code(ROOT/'s45_fit.py')=='9898d5259f7cc1539ede56b9865f5e9804587ebe48979836d6eea267fdcf2834'
    assert all(code(ROOT/k)==v for k,v in m['sources'].items())
    assert len(m['ids'])==len(set(r['input'] for r in m['ids']))==768
    assert m['replay_error']<=1e-8 and m['replays']==192 and m['hybrids']==768
    assert m['prior']==20530 and m['seconds']<3600
    with np.load(DATA,allow_pickle=False) as f:
        return tuple(f[k] for k in ('tracks','ticks','targets','patch','upstream'))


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
    def pool(x):
        sd=x.std((2,4),keepdims=True)
        assert sd.min()>1e-12
        return (x-x.mean((2,4),keepdims=True))/sd
    a=pool(t[...,5,:])
    block=np.lib.stride_tricks.sliding_window_view(a,25,axis=-1)
    m=model['L12']
    linear=((block-m['mean'])/m['sd'])@m['beta']+m['intercept']
    arms=dict(A=a[...,12:-12],L=linear)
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


def support(up,targets):
    assert up.shape==(24,2,8,2,575,32)
    records=[]
    for d,c,v in np.ndindex(24,2,2):
        t=(16000-7000*v)*88200+(2*np.arange(575)+1)*768*16000
        wide=np.zeros(575,bool)
        for center in targets[d]:
            wide|=(t>=(center-5120)*88200)&(t<=(center+4800)*88200)
        solo=up[d,c,6:8,v]
        for i,state in enumerate(STATES[:3]):
            x=up[d,c,2*i:2*i+2,v]
            moved=np.any((x[0]!=x[1])|(solo[0]!=solo[1]),axis=-1)
            context=np.any(x!=solo,axis=(0,2))
            if not np.any(moved&~wide) and not np.any(context&wide):
                # All four combinations are observed at every input frame.
                for e,j in np.ndindex(2,2):
                    for donor in (x,solo):
                        rebuilt=np.where(wide[:,None],solo[e],donor[j])
                        assert np.array_equal(rebuilt,donor[e])
            records.append(dict(draw=d,policy=POLICIES[c],view='BE'[v],state=state,
                                moved=int(moved.sum()),context=int(context.sum()),
                                overlap=int((moved&context).sum()),inside=int((context&wide).sum()),
                                outside=int((moved&~wide).sum())))
    return records


def responses(x,patch):
    natural=x[:,:,0,:]
    sd=natural.std(axis=(0,2))[:,None]
    assert sd.min()>1e-12
    delta=(natural[1::2]-natural[::2])/sd
    local,early,late,solo=delta
    values=list(delta)+list((delta[:3]-solo)/2)+[(early-late)/2]
    for pair in patch:
        a,b=(pair[:,1]-pair[:,0])/sd
        i,o,u,w,k=(a-solo)/2,(b-solo)/2,(local-a)/2,(local-b)/2,(local-a-b+solo)/4
        for q,r in [(i+u,values[4]),(o+w,values[4]),(k*2,u-o),(k*2,w-i)]:
            assert abs(q-r).max()<1.e-11
        values.extend([i,o,u,w,k])
    result=np.stack(values)
    assert result.shape==(18,2,459) and np.isfinite(result).all()
    return result


def score(t,ticks,targets,patch,arms):
    assert np.all(ticks[0]-ticks[1]==3000000)
    curves={}
    control=np.ones(24,bool)
    zeros=0.
    for d in range(24):
        diff=abs(targets[d,:,None]*176400-ticks.sum(0))
        idx=(diff.argmin(1)[:,None]+np.arange(15)).ravel()
        assert np.max(diff.min(1))<=24576000
        assert len(set(idx))==75 and idx.min()>=12 and idx.max()<447
        for c in range(2):
            delta=responses(t[d,c],patch[d,c])
            curves[d,c,0]=delta[:,:,12:447]
            curves[d,c,1]=delta[:,:,idx]
            for key,data in arms.items():
                contrasts=edits(data[d,c])
                for j,w in enumerate((contrasts,contrasts[:,:,idx-12])):
                    null=w if key=='A' and j else w[4:]
                    zeros=max(zeros,float(np.sqrt((null**2).mean(-1)).max()))
                    if key=='A' and not j:
                        control[d]&=all(measure(x,217)['hit'] for x in w[:4])
    assert zeros<1e-10
    rows=[]
    for c,i,j in np.ndindex(2,len(FACTORS),2):
        samples=np.stack([curves[d,c,j][i] for d in range(24)])
        rms=np.sqrt(np.mean(samples**2,-1))
        scaled=samples/np.maximum(rms[:,:,None],1e-10)
        scaled[rms<1e-10]=0.
        sim=scaled[:,0]@scaled[:,1].T/samples.shape[-1]
        np.fill_diagonal(sim,-2.)
        for d,x in enumerate(samples):
            pair=measure(x,(217,30)[j])
            large=pair.pop('hit')
            other=sim[d].max()
            aligned=int(rms[d].min()>=1e-10 and pair['excess']>=.30 and pair['sync']>other)
            ratios=rms[d]/np.maximum(np.sqrt(np.mean(curves[d,c,j][3]**2,-1)),1e-12)
            rows.append(dict(draw=d,policy=POLICIES[c],effect=FACTORS[i],region=REGIONS[j],
                             **pair,other=other,ratio_B=ratios[0],ratio_E=ratios[1],
                             aligned=aligned,large=large))
    return rows,int(control.sum()),zeros


def decide(rows,info,local,zeros,checks):
    tests={e:(e,) for e in FACTORS}
    tests.update(GROUPS)
    table={(r['draw'],r['policy'],r['effect'],r['region']):r for r in rows}
    per=[]
    counts={}
    for effect,conditions in tests.items():
        runs=[]
        for d in range(24):
            record=dict(draw=d,effect=effect)
            for metric in ('aligned','large'):
                for region in REGIONS:
                    record[metric+region]=int(all(table[d,p,e,region][metric]
                                                 for p in POLICIES for e in conditions))
                record[metric]=record[metric+'Full']*record[metric+'Tail']
            record['joint']=record['aligned']*record['large']
            runs.append(record)
        counts[effect]={key:sum(w[key] for w in runs) for key in list(runs[0])[2:]}
        per.extend(runs)
    good=sum(q['moved']>0 and q['context']>0 and q['inside']==q['outside']==q['overlap']==0
             for q in checks if q['state']!='Local')
    valid=local>=20 and all(s['passed'] for a in info.values() for s in a.values())
    valid=valid and counts['Persistence']['aligned']>=20
    gates=dict(transfer=info,acoustic=local,zero_max=zeros,counts=counts,valid=valid,crossed=good,
               primary=valid and good==192 and counts['RemoteContext']['aligned']>=20,
               secondary=valid and counts['Exterior']['aligned']>=20)
    return gates,per


def summarize(rows):
    out=[]
    for effect in FACTORS:
        for p in POLICIES:
            for r in REGIONS:
                group=[q for q in rows if q['effect']==effect and q['policy']==p and q['region']==r]
                assert len(group)==24
                a=dict(effect=effect,policy=p,region=r)
                for key in list(group[0])[4:]:
                    vals=[s[key] for s in group]
                    a[key]=sum(vals) if key in ('aligned','large') else float(np.median(vals))
                a['joint']=sum(s['aligned']*s['large'] for s in group)
                out.append(a)
    return out


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    start=time.process_time()
    t,ticks,targets,patch,up=load()
    arms,m,r=quantities(t)
    trans,info=transfer(m,r)
    checks=support(up,targets)
    metrics,local,zeros=score(t,ticks,targets,patch,arms)
    gates,per=decide(metrics,info,local,zeros,checks)
    tables=dict(measures=metrics,transfer=trans,draws=per,summary=summarize(metrics),support=checks)
    assert list(map(len,tables.values()))==[1728,384,504,72,288]
    with GATES.open('x') as f:
        json.dump(gates,f,indent=2,allow_nan=False)
    files={GATES.name:sha(GATES)}
    for name,table in tables.items():
        path=ROOT/('s52-'+name+'.csv')
        with path.open('x',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(table)
        files[path.name]=sha(path)
    with LEDGER.open('x') as f:
        json.dump(dict(seal=sha(SEAL),files=files,cpu=time.process_time()-start),f,indent=2)
    print('Sealed S52 outcomes',sha(LEDGER),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
