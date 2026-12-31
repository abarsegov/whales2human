"""S95 CPU reproduction from sealed methods and public metrics, no model imports."""
import sys
import math
import json
import csv
import time
import hashlib
from pathlib import Path
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s95_source import ordinary


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load(k):
    return json.loads((ROOT/('s95-'+k+'.json')).read_bytes())


def tab(k):
    with (ROOT/('s95-'+k+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def pins():
    start=load('start')
    ledger=load('ledger')
    assert start['adapter']=='68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc'
    assert sha((ROOT/'s95-start.json').read_bytes())==ledger['start']
    assert 0<ledger['cpu']<5400
    for n,value in {**start['code'],**ledger['files']}.items():
        assert sha((ROOT/n).read_bytes())==value,n


def phases():
    r=64*441
    t=np.arange(-r,r+1,dtype=np.float64)
    taps=np.kaiser(t.size,8.6)*np.sinc(t/441)
    taps*=441./taps.sum()
    h=np.zeros((441,129))
    base,phase=np.divmod(np.arange(441)*160,441)
    ids=phase[:,None]+441*np.arange(128,-1,-1)
    ok=ids<taps.size
    h[ok]=taps[ids[ok]]
    return base,h


BASE,WEIGHTS=phases()


def converted(x):
    y=np.empty((1000,441),float)
    z=np.zeros(160128,float)
    z[64:-64]=x
    windows=np.lib.stride_tricks.sliding_window_view(z,129)
    for i,start in enumerate(BASE):
        y[:,i]=np.einsum('ab,b->a',windows[start::160],WEIGHTS[i],optimize=False)
    u=y.ravel()
    return u


def accurate(a):
    return math.fsum(a)/len(a)


def make_probe(w):
    z=w.copy()
    z[:,1472:1729]=0.
    h=np.zeros(160000)
    h[1472:1729]=firwin(257,(2000,7500),fs=16000,pass_zero=False)
    v,f=converted(z[0]),converted(h)
    a=(accurate(v)-v[4410])/(f[4410]-accurate(f))
    z[:,1472:1729]=h[1472:1729]*a
    return z,a


def path(v,variant):
    y=v.copy()
    m=accurate(y) if variant in ('M','B') else np.mean(y)
    y-=m
    z=y.copy()
    energy=np.square(z)
    level=accurate(energy) if variant in ('E','B') else np.mean(energy)
    s=.05/np.sqrt(level)
    z*=s
    limited=z.copy()
    cap=min(1.,.99/np.max(abs(limited)))
    limited*=cap
    return [m,s,cap],[y,z,limited,limited.astype('f4')]


def reorder(v,k):
    unit=len(v)//1000
    parts=v.reshape(1000,unit)
    lo,hi=k+29,k+681
    return np.vstack((parts[lo:hi],parts[1:18],parts[981:998],parts[:1],parts[18:lo],
                      parts[hi:981],parts[998:])).flatten()


POSITIONS=[reorder(np.arange(441000),k) for k in (0,3)]
SITE=int(np.nonzero(POSITIONS[0]==4410)[0][0])
assert POSITIONS[1][SITE]==4410


def steps(a,b):
    def rank(x):
        j=int(x.view(np.uint32))
        return 0x80000000-j if j>=0x80000000 else j
    return abs(rank(a)-rank(b))


def exceeds(a,b):
    return bool(float(abs(a-b))>1.e-7 or (a!=b and np.nextafter(a,b)!=b))


def measure(left,right,aligned):
    origin=SITE if aligned else 4410
    idx=np.nonzero((left!=right)|(np.signbit(left)!=np.signbit(right)))[0].tolist()
    ulps=[steps(left[t],right[t]) for t in idx]
    diff=[abs(float(left[t])-float(right[t])) for t in idx]
    def point(v):
        if not v:
            return None
        t=idx[v.index(max(v))]
        return [t,*([int(z[t]) for z in POSITIONS] if aligned else [t,t]),float(left[t]),float(right[t])]
    high=sum(float(abs(left[t]-right[t]))>1.e-7 for t in idx)
    far=sum(left[t]!=right[t] and np.nextafter(left[t],right[t])!=right[t] for t in idx)
    assert far==sum(v>1 for v in ulps)
    details=dict(peak_steps=point(ulps),peak_abs=point(diff),values_at_site=[float(left[origin]),float(right[origin])])
    return dict(changed=sum(x!=0 for x in diff),bits=len(idx),over_abs=high,over_step=int(far),
                max_abs=max(diff,default=0.),max_steps=max(ulps,default=0),
                site_steps=steps(left[origin],right[origin]),site_fail=int(exceeds(left[origin],right[origin])),
                failed=int(bool(far or high))),details

def independent_tables(rows,changes):
    result=load('result')
    summaries=tab('summary')
    assert len(summaries)==8
    for j,group in enumerate(('ordinary','stress')):
        r=[x for x in rows if x['group']==group]
        part={v:[q for q in r if q['mode']==v] for v in 'PMEB'}
        def field(u,f):
            return [int(v[f]) for v in part[u]]
        p=set(i for i,v in enumerate(field('P','failed')) if v)
        for k,mode in enumerate('PMEB'):
            s=summaries[j*4+k]
            failed={i for i,v in enumerate(field(mode,'failed')) if v}
            checks=dict(pairs=len(part[mode]),mean_changed=sum(field(mode,'mean_changed')),
                        bitwise=field(mode,'bits').count(0),failed=len(failed),
                        repaired=len(p-failed),degraded=len(failed-p),
                        over_abs=sum(field(mode,'over_abs')),over_step=sum(field(mode,'over_step')),
                        max_abs=max(float(v['max_abs']) for v in part[mode]),
                        max_steps=max(field(mode,'max_steps')))
            assert s==dict(group=group,mode=mode,**{k:str(v) for k,v in checks.items()})
        isolated=sum(int(all(vals[:3]) and not any(vals[3:])) for vals in zip(field('P','mean_changed'),
            field('P','site_fail'),field('E','site_fail'),field('M','failed'),field('B','failed')))
        ch=[c for c in changes if c['group']==group]
        counts=dict(placements=len(ch),different=sum(int(c['bits'])!=0 for c in ch),
                    failed=sum(int(c['failed']) for c in ch),samples=sum(int(c['bits']) for c in ch),
                    max_abs=max(float(c['max_abs']) for c in ch),max_steps=max(int(c['max_steps']) for c in ch))
        assert result[group]==dict(pairs=len(part['P']),isolated=isolated,same_placement=counts)
    assert result['stress_criterion']==(isolated>=20)
    assert result['bitwise_criterion']==all(v['bits']=='0' for v in rows if v['mode']=='B')


def main():
    t=time.process_time()
    pins()
    rows,changes=tab('pairs'),tab('change')
    details=load('details')
    assert (len(rows),len(changes),len(details))==(480,240,120)
    cases=[(i,group) for i in range(96) for group in (('ordinary','stress') if i%4==0 else ('ordinary',))]
    seen=set()
    times=set()
    for step,(i,group) in enumerate(cases):
        meta=details[step]
        assert (meta['i'],meta['group'])==(i,group)
        if group=='ordinary':
            base,schedule=ordinary(i)
            assert schedule not in times
            times.add(schedule)
            x,amp=base,None
        else:
            x,amp=make_probe(base)
        assert amp==meta['amplitude']
        y=[converted(a) for a in x]
        for name,values in [('native',x),('resampled',y)]:
            assert [sha(a.tobytes()) for a in values]==meta[name]
            assert reorder(values[0],0).tobytes()==reorder(values[1],3).tobytes()
        assert not seen.intersection(meta['native'])
        seen.update(meta['native'])
        for u,mode in enumerate(('P','M','E','B')):
            (c,f),(d,g)=map(lambda a:path(a,mode),y)
            expected=meta['modes'][mode]
            assert expected['coefficients']==[c,d],(step,mode)
            assert expected['outputs']==[sha(z[-1].tobytes()) for z in (f,g)]
            first='none'
            for n,label in enumerate(('center','rms','cap','cast')):
                a,b=reorder(f[n],0),reorder(g[n],3)
                if first=='none' and a.tobytes()!=b.tobytes():
                    first=label
            stats,extra=measure(a,b,True)
            assert all(expected[k]==v for k,v in extra.items())
            obs=dict(i=i,group=group,mode=mode,first=first,mean_changed=int(c[0]!=d[0]),**stats)
            assert rows[step*4+u]=={k:str(v) for k,v in obs.items()},(step,mode)
            if mode=='P':
                original=[f[-1],g[-1]]
            if mode=='B':
                for j,signal in enumerate((f[-1],g[-1])):
                    drift,locations=measure(original[j],signal,False)
                    ref=dict(i=i,group=group,k=3*j,**drift)
                    assert changes[2*step+j]=={k:str(v) for k,v in ref.items()}
                    assert meta['drift'][j]==locations
        if step%30==29:
            print('Checked',step+1,'CPU',round(time.process_time()-t,1),flush=True)
    assert len(seen)==240 and len(times)==96
    independent_tables(rows,changes)
    elapsed=time.process_time()-t
    assert elapsed+load('ledger')['cpu']<5400
    print('PASS S95 audit 240 native and converted inputs, 960 paths, all gates and details CPU',round(elapsed,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
