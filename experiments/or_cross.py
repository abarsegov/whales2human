"""Separate fold membership from the omission challenge. See opener-recount-cross.md."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
from itertools import product
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_fits import PAIR, PIN, predictions, loss
from or_extract import extract

MARCH = ("2015-03-19","2015-03-26")


def main(path):
    assert sha256(path.read_bytes()).hexdigest()==PIN
    rows=extract(path)
    dates=np.array([r["date"] for r in rows])
    free=[i for i,r in enumerate(rows) if r["y"] is None]
    assert [rows[i]['anchor'] for i in free]==[454,1211,3102,3147,3391]
    assignments=np.array(list(product((0,1),repeat=5)))
    y=np.tile([r['y'] or 0 for r in rows],(32,1)).T.copy()
    y[free]=assignments.T
    x=np.array([r['base'] for r in rows])
    z=np.column_stack((x,[r['extra'] for r in rows]))
    left=[(),*[(d,) for d in sorted(set(dates))],PAIR]
    whole=[k for k in left if not(len(k)==1 and k[0] in MARCH+PAIR)]+[MARCH]
    union=left+[MARCH]
    for name,links in [('pair',[PAIR]),('names',[PAIR,MARCH])]:
        g=np.array([next((link[0] for link in links if d in link),d) for d in dates])
        values={}
        for key in union:
            use=~np.isin(dates,key)
            pred,n=predictions(x,z,y,dates,g,use)
            if not np.isfinite(pred[:,use]).all():
                print('unsupported',name,key,n)
                continue
            base,cue,_=loss(pred,y,dates,use)
            assert base.min()>0
            values[key]=np.stack((base-cue,.98*base-cue))>1e-10
        for tag,tests in [('L',left),('C',whole),('U',union)]:
            if not set(tests)<=set(values):
                print('undecidable',name,tag)
                continue
            passing=np.all([values[k] for k in tests],axis=0)
            print(name,tag,'panels',len(tests),'above 0 and 2%',*passing.sum(axis=1),
                  'at 1211=0',*passing[:,assignments[:,1]==0].sum(axis=1))
            for i,v in enumerate(passing):
                print(('sign','2%')[i],*(''.join(map(str,bits)) for bits in assignments[v]))
        for k in [(d,) for d in MARCH+PAIR]+[MARCH]:
            if k in values:
                print(name,'omit','+'.join(k),*values[k].sum(axis=1))


if __name__=='__main__':
    main(Path(sys.argv[1]))
