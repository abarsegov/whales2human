"""Audit independent rank and omission arithmetic with the raw run retained locally."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import hu_report


def labels(row, channel):
    v=np.asarray(row["results"][channel])
    assert v.shape==(10,3)
    return np.asarray([np.mean(v,axis=0)]+[np.delete(v,i,axis=0).mean(0) for i in range(10)])


def verify(root):
    hu_report.D=root
    read=lambda s:[json.loads(v) for v in (root/(s+".jsonl")).read_text().splitlines()]
    cal=read("cal")
    count=0
    signatures=set()
    for f in 'AB':
        backgrounds=[r for r in cal if r["family"]==f]
        ref=np.stack([labels(r,"K") for r in backgrounds])
        assert len(ref)==199
        raw=hu_report.score(backgrounds,'K')
        assert np.allclose(ref,raw,rtol=0,atol=1e-12)
        t=np.sort(raw,axis=0)[-3]
        for s in ("null","D","C","L"):
            data=read(s)
            for r in data:
                if r['family']!=f: continue
                sig=(f,r['phase'],r['level'],r['i'])
                assert sig not in signatures
                signatures.add(sig)
                for tag in r["results"]:
                    if tag=='local': continue
                    got=labels(r,tag)
                    raw=hu_report.score([r],tag)[0]
                    assert np.allclose(got,raw,rtol=0,atol=1e-12)
                    p=(1+(ref>=got).sum(axis=0))/200
                    assert np.array_equal(p<=.05/3,raw>t)
                    count+=p.size
    assert len(signatures)==1320
    assert count==1800*33
    print('assessment corpora',len(signatures),'rank decisions checked',count)
    print('calibration worlds',len(cal),'unique family-stage-level-replicate IDs',
          len(signatures|{(r['family'],r['phase'],r['level'],r['i']) for r in cal}))


if __name__=='__main__':
    verify(Path(sys.argv[1]))
