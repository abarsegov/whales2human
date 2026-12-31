"""Post-study guard fixtures. No calls to any study generator or encoder."""
from pathlib import Path
import json
import sys
import hashlib
import io
from contextlib import redirect_stderr
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s95_guard import verify_or_record
from s89_checks import verify_layout


def main():
    assert hashlib.sha256((ROOT/'s89_checks.py').read_bytes()).hexdigest()=='1183889d2d4ca9dd4e4c5ab17b0a8f967ef7ba0ff6852fb91b3d7ae80a8fc9db'
    dest=ROOT/'s95-guard-examples'
    dest.mkdir(exist_ok=False)
    positions=(0,3)
    raw=np.zeros((2,441000))
    raw[:,4410]=1.
    raw[:,4411]=-1.
    gain=.05/np.sqrt(2/441000)
    good=(raw*gain*min(1.,.99/gain)).astype('f4')
    path=dest/'ok.json'
    base=verify_layout(good,positions,True)
    assert verify_or_record(verify_layout,good,positions,path,raw=raw)==base
    assert not path.exists()
    def reject(arr,name,ordinal):
        target=dest/(name+'.json')
        try:
            verify_or_record(verify_layout,arr,positions,target,raw=raw,ordinal=ordinal)
        except AssertionError:
            pass
        else:
            raise AssertionError('Original error swallowed')
        z=json.loads(target.read_bytes())
        assert z['ordinal']==ordinal and z['exception']=='AssertionError'
        assert z['staged_matches']==[True,False]
        assert z['comparisons'][0]['resampled_equal']
        return z['comparisons'][0]
    changed=good.copy()
    tiny=np.nextafter(np.float32(0.),np.float32(1.))
    changed[1,4412]=2*tiny
    r=reject(changed,'steps',1)
    assert r['absolute_failures']==0 and r['step_failures']==1
    assert r['first_step']['step_distance']==2 and r['first_step']['original']==[4412,4412]
    both=good.copy()
    both[1,40*441]=.5
    r=reject(both,'both',2)
    assert r['absolute_failures']==r['step_failures']==1
    assert r['first_absolute']['original']==[37*441,40*441]
    adjacent=good.copy()
    adjacent[:,4410]=2.
    adjacent[1,4410]=np.nextafter(np.float32(2.),np.float32(3.))
    try:
        verify_or_record(verify_layout,adjacent,positions,dest/'absolute.json')
    except AssertionError:
        pass
    else:
        raise AssertionError('Absolute veto missed')
    x=json.loads((dest/'absolute.json').read_bytes())['comparisons'][0]
    assert x['absolute_failures']==1 and x['step_failures']==0
    prior=(dest/'steps.json').read_bytes()
    err=io.StringIO()
    with redirect_stderr(err):
        try:
            verify_or_record(verify_layout,both,positions,dest/'steps.json')
        except AssertionError:
            pass
        else:
            raise AssertionError('Failure lost on diagnostic collision')
    assert (dest/'steps.json').read_bytes()==prior and 'FileExistsError' in err.getvalue()
    print('PASS S95 guard accepted, step only, absolute only, both and existing-file protection')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
