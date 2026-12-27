"""S77 stop. Isolate the reduction that caused the veto on one unrotated input quartet."""
import json,runpy,sys,math
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s77_source import render,place,edges,SHIFTS,CASES
tools=runpy.run_path(str(ROOT/'s77-numerics.py'))


def normalize(y,stable_mean,stable_energy):
    u=y-(math.fsum(y)/y.size if stable_mean else y.mean())
    squares=u*u
    rms=np.sqrt(math.fsum(squares)/y.size if stable_energy else np.mean(squares))
    u*=.05/rms
    u*=min(1.,.99/np.max(np.abs(u)))
    return u.astype('f4')


def main(check):
    evidence=json.loads((ROOT/'s77-numerics.json').read_text())
    wave,_,_=render(evidence['draw'])
    d,r,c=evidence['draw'],evidence['receiver'],CASES.index(evidence['case'])
    xs=[place(wave,c,r,edges(d,r),k) for k in SHIFTS]
    ys=[tools['raw'](x) for x in xs]
    raw_ids=[tools['aligned'](np.arange(441000),k) for k in SHIFTS]
    counts={}
    bad={}
    for m,e,name in [(False,False,'original'),(True,False,'fsum_mean_only'),
                     (False,True,'fsum_energy_only'),(True,True,'fsum_both')]:
        aligned=[]
        for i,k in enumerate(SHIFTS):
            z=normalize(ys[i],m,e)
            if name=='original':
                assert tools['digest'](z)==evidence['positions'][i]['sha256']
            aligned.append(z[raw_ids[i]])
        counts[name]=[int(np.count_nonzero(z!=aligned[0])) for z in aligned]
        bad[name]=[int(np.count_nonzero((z!=aligned[0])&(np.nextafter(aligned[0],z)!=z))) for z in aligned]
    j=evidence['positions'][1]['examples'][0]['index']
    assert j==evidence['positions'][3]['examples'][0]['index']
    sample=int(raw_ids[0][j])
    assert all(int(x[j])==sample for x in raw_ids)
    assert 441<=sample<18*441 and sample<.30*44100
    assert all(y[sample]==ys[0][sample] for y in ys)
    assert bad['original']==[0,1,0,1]
    report=dict(scope='Post-stop numerical diagnostic. The registered adapter remains unchanged.',
                canonical_sample=j,original_sample=sample,time_seconds=sample/44100,
                earliest_interior_seconds=.30,raw_value=float(ys[0][sample]),
                counts_different=counts,counts_over_one_step=bad)
    path=ROOT/'s77-reductions.json'
    if check:
        assert report==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(report,f,indent=2,allow_nan=False)
    print('PASS localized',sample,report['time_seconds'],bad)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
