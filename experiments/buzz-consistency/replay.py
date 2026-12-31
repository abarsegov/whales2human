"""FL155. Reproduce the observed and 199 control gains before any audit."""
from collections import defaultdict
from hashlib import sha1,sha256
from pathlib import Path
import sys
from types import ModuleType

import numpy as np


def original(root):
    src = (root/'score.py').read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()=='47673c47243c2c4995532046c87d8bd1aba5e33f'
    p = ModuleType('gating')
    exec(compile(src,'score.py','exec'),p.__dict__)
    tables = p.load(root)
    data,exc = p.extract(tables)
    result = p.score(data)
    losses = [result['brier'][k] for k in ('P','R','J','C','G')]
    assert [round(x,8) for x in losses]==[.24884673,.15834252,.15884479,.15886893,.15842906]
    assert (len(data['C']),sum(data['y']),len(set(data['direction'])),result['groups'])==(2139,931,22,7)
    print('observed 2139 rows 931 positive 22 directions 7 groups P R J C G',*('%.10f'%v for v in losses))
    return p,tables,data,result


def rotations(p,d,result):
    before = p.decoys(d,result['gain'])
    assert before['cells']==596 and before['rotatable_cells']==376 and before['fraction_ge_observed']==0
    # SHA-256 of comma-separated 9-place gains in order from pinned result.json.
    assert sha256(','.join('%.9f'%v for v in before['gains']).encode()).hexdigest()==(
        '51ef525e5f75bf41f7b89720895416eedc4c7841fdba45dfef395c10c0a9f736')
    cells = defaultdict(list)
    for i in range(len(d['C'])):
        cells[(int(d['g'][i]),str(d['direction'][i]),int(d['X'][i,6]),
               int(d['older'][i]),int(d['depthband'][i]))].append(i)
    choices = [sorted(v,key=lambda i:d['t'][i]) for v in cells.values() if len(v)>1]
    assert len(cells)==596 and len(choices)==376
    rng = np.random.default_rng(20261229)
    prep = list(p.folds(d,.1))
    draws = []
    for target in before['gains']:
        cue = d['C'].copy()
        for v in choices:
            n = int(rng.integers(1,len(v)))
            cue[v] = d['C'][v[-n:]+v[:-n]]
        gain = p.score(d,c=cue,prepped=prep,full=False)
        assert abs(gain-target)<1e-12
        draws.append(cue)
    assert len(draws)==199 and abs(np.mean(np.array(draws)!=d['C'])-.25858605791933015)<1e-12
    print('199 gains, 596 cells, 376 rotatable, none reach observed, changed fraction %.10f'%before['mean_fraction_changed'])
    return draws,choices


def replay(root):
    p,tables,d,result = original(root)
    draws,choices = rotations(p,d,result)
    return p,tables,d,draws,choices


if __name__=='__main__':
    replay(Path(sys.argv[1]))
