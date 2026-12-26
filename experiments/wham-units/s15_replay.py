"""Independent S15 replay by explicit centering and materialization of every span."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='2'
from pathlib import Path
import sys
import csv
import json
from hashlib import sha256
from time import monotonic
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s15_check import ARMS,CASES


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def load(i,tag,coefs):
    with np.load(ROOT/'s15_cache'/f'{i:02d}-{tag}.npz',allow_pickle=False) as raw:
        values={a:raw[k].astype(np.float64) for a,k in [('U','H'),('V','D'),('P','P')]}
    for key,axis in [('U','H'),('V','D')]:
        name=axis+str(i%4)
        y=(values[key]-coefs[name+'_x'])@coefs[name+'_b']+np.tile(coefs[name+'_y'],2)
        values[axis]=(y[:,0]-y[:,3])[:,None]
        values[axis+'L']=(y[:,4]-y[:,7])[:,None]
    return values


def spans(x,n):
    z=np.lib.stride_tricks.sliding_window_view(x,n,axis=0)
    z=(z-z.mean(axis=-1,keepdims=True)).reshape(len(z),-1)
    scale=np.linalg.norm(z,axis=1)
    z[scale<=1e-12]=0.
    z/=np.where(scale>1e-12,scale,1.)[:,None]
    return z


def verify(x,y,r):
    best=-np.inf
    for n in range(12,29):
        raw=spans(x,n)@spans(y,n).T
        score=np.sqrt(n-3)*np.arctanh(np.clip(raw,-.999999,.999999))
        if score.max()>best:
            q,t=np.unravel_index(score.argmax(),score.shape)
            best=score[q,t]
            winner=(int(q),int(t),n)
            corr=raw[q,t]
    require(winner==(r['q'],r['t'],r['length']),'optimal placement')
    require(abs(corr-r['r'])<=1e-8 and abs(best-r['score'])<=1e-7,'optimal score')


def main():
    start=monotonic()
    report=json.loads((ROOT/'s15-ledger.json').read_text())
    for key,file in [('table','s15-table.csv'),('limits','s15-limits.json'),('seal','s15-picks.json')]:
        require(sha256((ROOT/file).read_bytes()).hexdigest()==report[key],key)
    picks=json.loads((ROOT/'s15-picks.json').read_text())
    limits=json.loads((ROOT/'s15-limits.json').read_text())
    require(limits==report['thresholds'],'thresholds')
    with (ROOT/'s15-table.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    require(len(picks)==len(rows)==1477,'coverage')
    for p,r in zip(picks,rows):
        require(all(str(v)==r[k] for k,v in p.items()) and
                limits[p['arm']]==p['threshold'],'seal to rows')
    with np.load(ROOT/'s13-maps.npz',allow_pickle=False) as maps:
        coefs=dict(maps)
    by_key={(p['draw'],p['case'],p['arm']):p for p in picks}
    count=0
    for i in range(43):
        query=load(i,'query',coefs)
        for c in (('null',) if i<19 else CASES):
            first=load(i,'qnoise',coefs) if c=='noise' else query
            second=load(i,'tnoise' if c=='noise' else c,coefs)
            for a in ARMS:
                verify(first[a],second[a],by_key[i,c,a])
                count+=1
        require(monotonic()-start+report['seconds']<850,'runtime')
    require(count==len(by_key)==1477,'replay count')
    print('All',count,'maxima and seals verified via explicit spans, seconds',round(monotonic()-start,2))


if __name__=='__main__':
    with threadpool_limits(limits=2):
        main()
