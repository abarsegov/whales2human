"""Independent native reconstruction of all S97 A composites and side measurements."""
import sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s97_common import native
from s97_raw import targets,synth,check_native,acoustic,h
from s97_source import scene
from s97_preflight import previous


def main():
    start=time.process_time()
    pre=native()
    before,_,schedules,_=previous()
    wave=centroid=0.
    seen={}
    n=duplicates=0
    with np.load(ROOT/'s97-acoustic.npz',allow_pickle=False) as ev:
        for d,r in np.ndindex(24,10):
            metadata=targets(d,r)
            sim,meta,_=scene(d,r)
            assert metadata==meta
            clock=tuple(metadata['samples'])
            assert clock not in schedules
            schedules.add(clock)
            err=float(abs(sim-synth(d,r,metadata)).max())
            assert err<1.e-11
            wave=max(wave,err)
            for c,j in np.ndindex(4 if r<2 else 3,2):
                base=f'{d}_{r}_{c}_'
                x=sim[c,j]
                fp=h(x.tobytes())
                assert fp not in before and fp==pre['inputs'][base+str(j)]
                if c==1 and not any(meta['bridge']):
                    assert seen[fp]==(d,r,0,j)
                    duplicates+=1
                else:
                    assert fp not in seen
                    seen[fp]=(d,r,c,j)
                if c==3:
                    continue
                k=j*3
                t=check_native(x,k)
                assert np.array_equal(t,ev[base+'t'+str(j)])
                u=acoustic(x,k,t)[0] if len(t) else np.empty((0,4))
                saved=ev[base+'u'+str(j)]
                assert u.shape==saved.shape
                err=float(np.max(abs(u-saved),initial=0))
                assert err<1.e-7
                centroid=max(centroid,err)
                n+=1
            if r==9 and d%6==5:
                print('Native check',d+1,'CPU',round(time.process_time()-start,2),flush=True)
    assert len(schedules)==1358 and n==1440 and duplicates==pre['aliases']
    assert len(seen)+duplicates==len(pre['inputs'])==1536
    print('PASS S97 native reconstruction',n,'signals',len(seen),'distinct inputs',duplicates,
          'aliases, errors',wave,centroid,'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
