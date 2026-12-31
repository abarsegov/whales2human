"""S97 A. Independent native recordings. No codec or model execution."""
import sys
import time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s97_common import h,models,apply,matched,put,encode
from s97_source import scene,grid,origin,SHIFTS
from s97_preflight import previous,digest
from s89_checks import verify_layout
from s89_lock import ears
from s59_broadband import controls


def main():
    start=time.process_time()
    maps=models()
    put('s97-native-start.json',encode(dict(fit=h('s97-fit.json'),time=time.time())))
    before,_,schedules,_=previous()
    initial=len(before)
    aliases=0
    bank={}
    inputs={}
    for d in range(24):
        for r in range(10):
            waves,meta,err=scene(d,r)
            schedule=tuple(meta['samples'])
            assert err<1e-11 and schedule not in schedules
            schedules.add(schedule)
            for c in range(4 if r<2 else 3):
                a=waves[c]
                verify_layout(a,SHIFTS)
                times=[]
                matrices=[]
                prefix=f'{d}_{r}_{c}'
                for j,k in enumerate(SHIFTS):
                    x=a[j]
                    fp=digest(x)
                    if c==1 and not any(meta['bridge']):
                        assert fp==inputs[f'{d}_{r}_0_{j}']
                        aliases+=1
                    else:
                        assert fp not in before
                        before.add(fp)
                    inputs[prefix+'_'+str(j)]=fp
                    if c==3:
                        continue
                    t=np.asarray(controls(x,grid(k),origin(k))[1],dtype=np.int64)
                    assert np.all(np.diff(t)>0)
                    times.append(t)
                    u=ears(x,t,k)[0] if len(t) else np.empty((0,4))
                    matrices.append(u)
                    bank[prefix+f'_t{j}']=t
                    bank[prefix+f'_u{j}']=u
                if c<3 and maps['active'][d,int(c==1)] and matched(*times):
                    q=maps['U'][d,int(c==1)]
                    scores=np.stack([apply(v,np.stack(matrices)) for v in q])
                    assert np.isfinite(scores).all()
                    bank[prefix+'_scores']=scores
        if d%6==5:
            print('Native sealed inputs',len(inputs),'CPU',round(time.process_time()-start,2),flush=True)
    assert len(inputs)==1536 and len(before)-initial==len(inputs)-aliases and len(schedules)==1358
    with (ROOT/'s97-acoustic.npz').open('xb') as f:
        np.savez_compressed(f,**bank)
    put('s97-native.json',encode(dict(fit=h('s97-fit.json'),bank=h('s97-acoustic.npz'),
             inputs=inputs,aliases=aliases,seconds=time.process_time()-start)))
    print('PASS S97 native 240 recordings and placements',h('s97-native.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
