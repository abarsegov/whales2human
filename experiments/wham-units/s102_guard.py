"""Optional failure reporter for future synthetic WC-01 checks. No change to gate or data."""
import json
from pathlib import Path
import sys
import numpy as np


def _layout(k):
    pos=np.arange(441000).reshape(1000,441)
    start=29+k
    end=681+k
    return np.concatenate([pos[start:end],pos[1:18],pos[981:998],pos[:1],pos[18:start],
                           pos[end:981],pos[998:]]).ravel()


def _distance(a,b):
    def value(v):
        raw=int(v.view(np.uint32))
        return -(raw&0x7fffffff) if raw>>31 else raw
    return abs(value(a)-value(b))


def _trace(v):
    m=v.mean()
    centered=v-m
    level=float(np.sqrt(np.mean(centered*centered)))
    if not level>0:
        raise ValueError('degenerate resampled vector')
    gain=.05/level
    scaled=centered*gain
    cap=float(min(1.,.99/np.max(np.abs(scaled))))
    return (scaled*cap).astype(np.float32),dict(mean=float(m),rms=level,gain=gain,cap=cap)


def report(y,ks,raw=None):
    """raw is an optional sequence of pre-centering, float64 resampler outputs."""
    data=np.asarray(y)
    if data.dtype!=np.float32 or data.shape!=(len(ks),441000) or not np.isfinite(data).all():
        return dict(status='invalid converted buffer')
    if not ks or len(set(ks))!=len(ks) or not set(ks).issubset({0,64,128,192}):
        return dict(status='unexpected placements')
    layouts=[_layout(k) for k in ks]
    x=data[0,layouts[0]]
    comparisons=[]
    for j in range(1,len(ks)):
        z=data[j,layouts[j]]
        diff=np.abs(x-z)
        abs_bad=diff.astype(np.float64)>1.e-7
        step_bad=(x!=z)&(np.nextafter(x,z)!=z)
        def sample(t):
            if t is None:
                return None
            t=int(t)
            u,v=int(layouts[0][t]),int(layouts[j][t])
            return dict(aligned=t,original=[u,v],float32=[float(x[t]),float(z[t])],
                        step_distance=_distance(x[t],z[t]),absolute_gate_value=float(diff[t]),
                        absolute_failed=bool(abs_bad[t]),step_failed=bool(step_bad[t]))
        def first(mask):
            return sample(int(mask.argmax())) if np.any(mask) else None
        comparisons.append(dict(placements=[int(ks[0]),int(ks[j])],absolute_failures=int(abs_bad.sum()),
            step_failures=int(step_bad.sum()),
            failed_sites=[sample(u) for u in np.flatnonzero(step_bad|abs_bad)[:64]],first_absolute=first(abs_bad),first_step=first(step_bad),
            peak_absolute=sample(int(np.argmax(diff))) if np.any(diff) else None))
    record=dict(status='original checker rejected layout',comparisons=comparisons)
    if raw is not None:
        try:
            src=np.asarray(raw)
            if src.dtype!=np.float64 or src.shape!=data.shape or not np.isfinite(src).all():
                raise ValueError('bad staged input')
            calculated=[_trace(v) for v in src]
            record['coefficients']=[v[1] for v in calculated]
            record['staged_matches']=[v[0].tobytes()==data[i].tobytes() for i,v in enumerate(calculated)]
            for j,rec in enumerate(comparisons,1):
                rec['resampled_equal']=src[0,layouts[0]].tobytes()==src[j,layouts[j]].tobytes()
                for site in [rec['first_step'],rec['first_absolute'],rec['peak_absolute']]+rec['failed_sites']:
                    if site:
                        a,b=site['original']
                        site['resampled']=[float(src[0,a]),float(src[j,b])]
        except Exception as err:
            record['stage_error']=type(err).__name__
    return record


def verify_or_record(checker,y,ks,destination,*,raw=None,ordinal=None):
    """Return the exact checker result on pass. On failure, emit diagnostics and re-raise."""
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    try:
        return checker(y,ks,True)
    except Exception as err:
        try:
            entry=report(y,tuple(ks),raw)
            entry['exception']=type(err).__name__
            if ordinal is not None:
                entry['ordinal']=int(ordinal)
            payload=(json.dumps(entry,indent=2,allow_nan=False)+'\n').encode()
            with Path(destination).open('xb') as f:
                f.write(payload)
        except Exception as problem:
            print('Could not write synthetic layout diagnostics',type(problem).__name__,file=sys.stderr)
        raise
