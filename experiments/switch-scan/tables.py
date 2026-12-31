"""FL88. Reproduce two full paired panels. Keep the compressed timings private."""
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import tempfile
import types

import numpy as np


def blob(buf):
    return hashlib.sha1(b'blob '+str(len(buf)).encode()+b'\0'+buf).hexdigest()


def source(path):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    if blob(raw) != 'b2c7d6c2ebd0d410750b4881045b583c3621780c':
        raise ValueError('unexpected score.py')
    mod = sys.modules['upstream'] = types.ModuleType('upstream')
    exec(compile(raw, 'score.py', 'exec'), mod.__dict__)
    assert mod.PIN == '9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c'
    assert mod.SEEDS == (261231,261232) and mod.DRAWS == 999
    for name, expected in {
        'switch_distribution':'3a458d83df957ceb32f4c30ef07060c47e3e1a53',
        'shared_pause':'f0bf44f174175fca72ae0fec252db8ce55f30921',
        'pause_floor':'f36afbcebb526e5f2fbd755e4b67dfdb6edc13ad',
        'pause_phase':'222ce5f77bc1ead6ef4e8399d60c59a65d298ba5',
        's19a-rows/mend':'0a266c4e81bfeea1ca2136a8eadffd144ada5e40'
    }.items():
        if blob(mod.pinned('experiments/'+name+'.py')) != expected:
            raise ValueError(name)
    return mod


def generate(up,parent,rec,group,state):
    blocks,anchors = up.spaces(parent.floor,parent.phase,up.runs(group,state,frozenset()))
    observed = sorted(float(g) for g in anchors.values())
    assert sum(g<up.CUT for g in anchors.values()) == sum(g<2.5 for g in observed)
    size = len(observed)
    values = np.empty((2,1000,size), dtype='<f8')
    for panel, seed in enumerate(up.SEEDS):
        rng = random.Random(up.seed_for(seed,rec))
        values[panel,0] = observed
        for j in range(1,1000):
            row = []
            for gaps,box,indices in blocks:
                shifted = parent.phase.sample(gaps,box,rng)
                row.extend(shifted[i] for i in indices)
            assert len(row)==size
            values[panel,j] = sorted(row)
    assert np.isfinite(values).all() and (values>=0).all()
    return values


def generate_all(up,parent,groups):
    metadata, arrays = [], {}
    state_count = 0
    for index,(rec,group) in enumerate(groups.items()):
        ids = [alt[0][0].line for _,alt in group if len(alt)>1]
        seen = {}
        options = []
        for state in up.grid(group,None):
            state_count += 1
            values = generate(up,parent,rec,group,state)
            key = values.tobytes()
            if key not in seen:
                token = f'a{index}_{len(seen)}'
                arrays[token] = values
                seen[key] = len(options)
                options.append(dict(token=token,states=[]))
            options[seen[key]]['states'].append(list(state))
        metadata.append(dict(day=rec[0],ids=ids,options=options))
    choices = sum(len(x['ids']) for x in metadata)
    assert (len(groups),state_count,choices)==(151,300,21)
    assert len({item['day'] for item in metadata})==14
    return metadata,arrays


def check(meta,arrays):
    worlds = math.prod(sum(len(o['states']) for o in rec['options']) for rec in meta)
    distinct = math.prod(len(rec['options']) for rec in meta)
    assert worlds==3145728
    print('records 151 local states 300 ambiguous 21 dates 14 worlds',worlds)
    print('nontrivial dimensions',*[len(x['options']) for x in meta if len(x['options'])>1],
          'joint table representations',distinct)
    for panel, expected in enumerate([(12.369,13.569),(12.218,13.521)]):
        entries = []
        for rec in meta:
            local = []
            for o in rec['options']:
                v = arrays[o['token']][panel]
                short = (v<2.5).sum(1)
                local.append((int(short.sum()-1000*short[0]),int(short[0]),v.shape[1]))
            entries.append(local)
        for j,choose in enumerate((min,max)):
            selected = [choose(row,key=lambda x:x[0]) for row in entries]
            numerator,a,b = map(sum,zip(*selected))
            print('panel',panel+1,choose.__name__,a,b,'numerator',numerator,
                  'shift-only %.6f pooled %.6f'%(numerator/999,numerator/1000))
            assert round(numerator/999,3)==expected[j]
            if panel==0:
                assert (a,b)==[(230,356),(228,354)][j]


def run(args):
    upstream,retag,dialogue,out = map(Path,args)
    if out.exists():
        raise FileExistsError('use a fresh private output name')
    up = source(upstream)
    with tempfile.TemporaryDirectory(dir=out.parent) as where:
        _,parent,_,_,_,groups,_ = up.setup(retag,dialogue,Path(where))
        meta,arrays = generate_all(up,parent,groups)
    check(meta,arrays)
    stamp = hashlib.sha256()
    encoded = json.dumps(meta,sort_keys=True,separators=(',',':'))
    stamp.update(encoded.encode())
    for token in sorted(arrays):
        stamp.update(arrays[token].tobytes())
    print('panel digest',stamp.hexdigest())
    print('timings finite, no failures')
    with out.open('xb') as f:
        np.savez_compressed(f,metadata=encoded,**arrays)


if __name__=='__main__':
    run(sys.argv[1:])
