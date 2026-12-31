"""S95 prospectively frozen numerical measurements on 120 pairs. CPU only."""
from pathlib import Path
import sys
import json
import csv
import io
import hashlib
import time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s95_source import ordinary,stress,SITE
from s95_sum import stages,exactmean

PIN='68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc'
METHODS=['s95-plan.md','s95_source.py','s95_sum.py','s95_measure.py','s95_examples.py']
REPORTS=['s95-pairs.csv','s95-change.csv','s95-details.json','s95-summary.csv','s95-result.json']
GROUPS=('ordinary','stress')
MODES='PMEB'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def seal(names):
    return {n:digest((ROOT/n).read_bytes()) for n in names}


def asjson(v):
    return (json.dumps(v,indent=1,allow_nan=False)+'\n').encode()


def as_csv(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def save(name,b):
    with (ROOT/name).open('xb') as f:
        f.write(b)


def adapter():
    src=ROOT/'reference'/'wham_clock.py'
    prefix=src.read_text(encoding='utf8').split('def smoke():')[0].rstrip()
    assert digest(prefix.encode())==PIN
    assert digest((ROOT/'clock_check.py').read_bytes())=='68d11d18a86570d69da068ea0da8b276a7b42adc2786cfb08c7f8a96b08d3dbe'
    from clock_check import adapter as pinned
    return pinned()


def order(k,unit):
    a=np.arange(1000)
    low,high=29+k,681+k
    blocks=np.r_[a[low:high],a[1:18],a[981:998],a[:1],a[18:low],a[high:981],a[998:]]
    assert np.array_equal(np.sort(blocks),a)
    return (blocks[:,None]*unit+np.arange(unit)).ravel()


IX={u:[order(k,u) for k in (0,3)] for u in (160,441)}
SITE_ALIGNED=(652-1)*441+SITE
assert all(ix[SITE_ALIGNED]==SITE for ix in IX[441])


def key32(x):
    bits=x.view(np.uint32)
    magnitude=(bits&0x7fffffff).astype(np.int64)
    return np.where(bits>>31,-magnitude,magnitude)


def compare(a,b,aligned):
    assert a.shape==b.shape==(441000,) and a.dtype==b.dtype==np.float32
    assert np.isfinite(a).all() and np.isfinite(b).all()
    loc=SITE_ALIGNED if aligned else SITE
    ids=np.flatnonzero(a.view(np.uint32)!=b.view(np.uint32))
    x,y=a[ids],b[ids]
    ulps=abs(key32(x)-key32(y))
    dif=abs(x.astype(float)-y.astype(float))
    far=(x!=y)&(np.nextafter(x,y)!=y)
    assert np.array_equal(ulps>1,far)
    excessive=abs(x-y).astype(float)>1.e-7
    site_ulp=int(abs(key32(a[loc:loc+1])-key32(b[loc:loc+1]))[0])
    site_fail=int(site_ulp>1 or float(abs(a[loc]-b[loc]))>1.e-7)
    def site(j):
        if not len(ids):
            return None
        m=int(ids[j])
        positions=[int(v[m]) for v in IX[441]] if aligned else [m,m]
        return [m,*positions,float(a[m]),float(b[m])]
    worst=site(int(ulps.argmax())) if len(ids) else None
    largest=site(int(dif.argmax())) if len(ids) else None
    stats=dict(changed=int(np.sum(x!=y)),bits=len(ids),over_abs=int(excessive.sum()),
               over_step=int(far.sum()),max_abs=float(dif.max(initial=0)),max_steps=int(ulps.max(initial=0)),
               site_steps=site_ulp,site_fail=site_fail,failed=int(excessive.any() or far.any()))
    return stats,dict(peak_steps=worst,peak_abs=largest,values_at_site=[float(a[loc]),float(b[loc])])


def summarize(rows,drift):
    summary=[]
    result={}
    for group in GROUPS:
        sub=[x for x in rows if x['group']==group]
        cases=[sub[t:t+4] for t in range(0,len(sub),4)]
        assert len(cases)==(96 if group=='ordinary' else 24)
        hits=sum(int(a['mean_changed'] and a['site_fail'] and e['site_fail']
                     and not m['failed'] and not b['failed']) for a,m,e,b in cases)
        result[group]=dict(pairs=len(cases),isolated=hits)
        for mode in MODES:
            rec=[x for x in sub if x['mode']==mode]
            ref=[v[0] for v in cases]
            assert [v['i'] for v in rec]==[v['i'] for v in ref]
            summary.append(dict(group=group,mode=mode,pairs=len(rec),
                mean_changed=sum(x['mean_changed'] for x in rec),
                bitwise=sum(x['bits']==0 for x in rec),
                failed=sum(x['failed'] for x in rec),
                repaired=sum(a['failed'] and not b['failed'] for a,b in zip(ref,rec)),
                degraded=sum(not a['failed'] and b['failed'] for a,b in zip(ref,rec)),
                over_abs=sum(x['over_abs'] for x in rec),over_step=sum(x['over_step'] for x in rec),
                max_abs=max(x['max_abs'] for x in rec),max_steps=max(x['max_steps'] for x in rec)))
        variants=[x for x in drift if x['group']==group]
        result[group]['same_placement']=dict(placements=len(variants),
            different=sum(bool(x['bits']) for x in variants),failed=sum(x['failed'] for x in variants),
            samples=sum(x['bits'] for x in variants),max_abs=max(x['max_abs'] for x in variants),
            max_steps=max(x['max_steps'] for x in variants))
    result['stress_criterion']=result['stress']['isolated']>=20
    result['bitwise_criterion']=all(x['bits']==0 for x in rows if x['mode']=='B')
    return summary,result


def main():
    start=time.process_time()
    assert not any((ROOT/n).exists() for n in REPORTS+['s95-start.json','s95-ledger.json'])
    enc=adapter()
    src=seal(METHODS)
    save('s95-start.json',asjson(dict(adapter=PIN,code=src,start=time.time())))
    schedules=set()
    seen=set()
    pairs=[]
    details=[]
    change=[]
    def run(i,group,x,amp):
        base=dict(i=i,group=group)
        native=[digest(a.tobytes()) for a in x]
        assert len(set(native))==2 and not seen.intersection(native)
        seen.update(native)
        y=[enc.resample(a) for a in x]
        for v,u in [(x,160),(y,441)]:
            a,b=[z[ix] for z,ix in zip(v,IX[u])]
            assert a.tobytes()==b.tobytes() and np.isfinite(a).all()
            assert (a[(652+34)*u:]==0.).all()
        pinned=[enc.codec_input(a) for a in x]
        item=dict(**base,amplitude=amp,native=native,resampled=[digest(u.tobytes()) for u in y],
                  target=[float(u[SITE]) for u in y],modes={},drift=[])
        for mode in MODES:
            (p,a),(q,b)=[stages(u,mode) for u in y]
            if mode=='P':
                assert all(u.tobytes()==v.tobytes() for u,v in zip((a[-1],b[-1]),pinned))
            first='none'
            for j,label in enumerate(('center','rms','cap','cast')):
                left=a[j][IX[441][0]]
                right=b[j][IX[441][1]]
                if first=='none' and left.tobytes()!=right.tobytes():
                    first=label
            stat,extra=compare(left,right,True)
            pairs.append(dict(**base,mode=mode,first=first,mean_changed=int(p[0]!=q[0]),**stat))
            item['modes'][mode]=dict(coefficients=[p,q],outputs=[digest(u[-1].tobytes()) for u in (a,b)],**extra)
            if mode=='B':
                for k,orig,revised in zip((0,3),pinned,(a[-1],b[-1])):
                    diff,where=compare(orig,revised,False)
                    change.append(dict(**base,k=k,**diff))
                    item['drift'].append(where)
        details.append(item)
    for i in range(96):
        base,times=ordinary(i)
        assert times not in schedules
        schedules.add(times)
        run(i,'ordinary',base,None)
        if i%4==0:
            pair,amp=stress(base,enc.resample,exactmean)
            run(i,'stress',pair,amp)
        if i%24==23:
            print('Complete ordinary inputs',i+1,'CPU',round(time.process_time()-start,1),flush=True)
    assert len(seen)==240 and len(pairs)==480 and len(change)==240 and seal(METHODS)==src
    summary,result=summarize(pairs,change)
    for n,b in zip(REPORTS,(as_csv(pairs),as_csv(change),asjson(details),as_csv(summary),asjson(result))):
        save(n,b)
    elapsed=time.process_time()-start
    assert elapsed<5400
    save('s95-ledger.json',asjson(dict(start=digest((ROOT/'s95-start.json').read_bytes()),files=seal(REPORTS),cpu=elapsed)))
    print('PASS S95 measurement 120 pairs CPU',round(elapsed,1),digest((ROOT/'s95-ledger.json').read_bytes()))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
