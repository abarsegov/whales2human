"""Paired zero-amplitude check for the strongest discrete arm, added after the original scores."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys

import numpy as np

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from hu_run import world,model,local


def one_placebo(task):
    key,f,i=task
    seed=np.random.SeedSequence([key,ord(f),ord('D'),3,i])
    data,truth,_,_,n=world(seed,f,'D',0)
    _,pred=model(data)
    return dict(family=f,i=i,local=local(data,pred,truth),n=n)


def value(x):
    a=np.array(x)
    return np.mean(a[a[:,2]>0,0])


def run(key,workers,root):
    original=[r for r in map(json.loads,(root/'D.jsonl').read_text().splitlines()) if r['level']==3]
    assert len(original)==120
    with ProcessPoolExecutor(max_workers=workers) as pool:
        jobs=[(key,r['family'],r['i']) for r in original]
        rows=list(pool.map(one_placebo,jobs,chunksize=2))
    with (root/'placebo.jsonl').open('x',encoding='ascii',newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
    for fam in 'AB':
        pairs=[(a,b) for a,b in zip(original,rows,strict=True) if a['family']==fam]
        assert all((a['family'],a['i'],a['n'])==(b['family'],b['i'],b['n']) for a,b in pairs)
        actual=np.array([value(x['results']['local']) for x,_ in pairs])
        no_shape=np.array([value(y['local']) for _,y in pairs])
        diff=actual-no_shape
        print(fam,"median AUC actual, zero",round(np.median(actual),6),round(np.median(no_shape),6),
              "paired d05,d50,d95",np.percentile(diff,[5,50,95]).round(6),"positive",int(sum(diff>0)),
              "tied",int(sum(diff==0)),"of",len(diff))
