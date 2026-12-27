"""Record S77 input exclusions without reading checkpoint features, truth or predictions."""
from pathlib import Path
import sys,json,hashlib,zipfile,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s77_source import render,edges,place,cycle,SHIFTS,CASES,rng,sha,parameters
OUT=ROOT/'s77-exclusions.json'
MANIFEST=ROOT/'s77-inventory.json'
ABSENT=['bank.npz','truth.json','seal.json','predictions.npz','locked.json','ledger.json','results.json',
        'records.csv','scenes.csv','pairs.csv']


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def compute(local):
    failure=json.loads((ROOT/'s77-numerics.json').read_text())
    assert (failure['draw'],failure['case'],failure['receiver'])==(19,'Rank',1)
    stop=CASES.index(failure['case'])
    order=rng(24,79).permutation(4032).reshape(24,7,3,4,2)
    paths=sorted(ROOT.glob('s77-draw-*.npz'))
    if local:
        assert len(paths)==19 and all(not (ROOT/('s77-'+tag)).exists() for tag in ABSENT)
    saved=[]
    seen=set()
    used=set()
    complete=0
    for d in range(20):
        wave,_,_=render(d)
        packets=[edges(d,r) for r in (0,1)]
        stamps={}
        for c in range(len(CASES) if d<19 else stop+1):
            for r in (0,1):
                for p,k in enumerate(SHIFTS):
                    for ph,x in enumerate(cycle(place(wave,c,r,packets[r],k))):
                        idx=int(order[d,c,ph,p,r])
                        fp=digest(x)
                        assert idx not in used and fp not in seen
                        used.add(idx)
                        seen.add(fp)
                        stamps[idx]=fp
        if d<19:
            assert len(stamps)==168
            complete+=len(stamps)
            if local:
                path=paths[d]
                assert path.name==f's77-draw-{d:02d}.npz'
                with zipfile.ZipFile(path) as archive:
                    # Opaque archive checksum and the two input inventory members only.
                    def read(n):
                        with archive.open(n+'.npy') as f:
                            return np.lib.format.read_array(f,allow_pickle=False)
                    ids=read('ids')
                    assert np.array_equal(ids,order[d].ravel())
                    inputs=json.loads(str(read('inputs')))
                    assert len(inputs)==len(ids)
                    assert all(stamps[i]==v['input'] for i,v in zip(ids,inputs))
                saved.append(sha(path))
        else:
            assert len(stamps)==48
    assert len(seen)==3240 and complete==3192
    schedules=[parameters(d,r)[0].tolist() for d in range(24) for r in (0,1)]
    assert len({tuple(x) for x in schedules})==48
    exclusions=dict(inputs=sorted(seen),schedules=schedules)
    blob=(json.dumps(exclusions,sort_keys=True,separators=(',',':'))+'\n').encode()
    summary=dict(complete_draws=19,complete_inputs=complete,partial_inputs_inferred=len(seen)-complete,
                 exclusions=len(seen),reserved_schedules=len(schedules),
                 exclusion_sha256=hashlib.sha256(blob).hexdigest())
    if local:
        assert len(set(saved))==19
        summary['opaque_checkpoint_sha256']=saved
        summary['absent']=ABSENT
        with OUT.open('xb') as f:
            f.write(blob)
        with MANIFEST.open('x') as f:
            json.dump(summary,f,indent=2)
    else:
        expected=json.loads(MANIFEST.read_text())
        assert all(expected[k]==v for k,v in summary.items())
        assert not OUT.exists() or OUT.read_bytes()==blob
    print('PASS',complete,'verified input positions,',len(seen),'exclusions, 48 schedules',
          summary['exclusion_sha256'])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in (['--record-local'],['--check']):
        raise ValueError('Use --record-local at stop or --check to regenerate the input list')
    with threadpool_limits(limits=1):
        compute(sys.argv[1]=='--record-local')
