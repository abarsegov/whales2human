"""Direct replay of correlations and family contributions from the sealed S18 maps."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='2'
from pathlib import Path
from hashlib import sha256
import json
import csv
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent


def read(name):
    with (ROOT/f's18-{name}.csv').open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-8,rtol=0,equal_nan=False)


def main():
    report=json.loads((ROOT/'s18-report.json').read_text())
    file=ROOT/'s18-coefficients.npz'
    for name,d in {file.name:report['seal'],**report['hashes']}.items():
        if sha256((ROOT/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    with np.load(file,allow_pickle=False) as data:
        coef=dict(data)
    target={(r['family'],int(r['draw']),int(r['shift'])):float(r['r']) for r in read('targets')}
    for family,name in enumerate(('switched','smooth','randomized')):
        for i in range(16):
            with np.load(ROOT/'s4_cache'/f'f{family}-i{i:02d}-clean.npz',allow_pickle=False) as d:
                bins=d['I'].astype(float)
                z=(bins[:,:,0]-bins[:,:,3]).reshape(-1)
            cycled=np.r_[z,z]
            for k in range(25):
                check(np.corrcoef(z,cycled[k*40:k*40+1000])[0,1],target[name,i,k])
    rows={(r['arm'],int(r['draw']),r['cell'],r['view'],int(r['shift'])):r for r in read('rotations')}
    parts={(r['arm'],int(r['draw']),r['cell'],int(r['shift'])):r for r in read('parts')}
    for i in range(24):
        for c in ('grid_old','grid_new','free_old','free_new'):
            xy=[]
            for suffix in ('pos','neg'):
                with np.load(ROOT/'s17_cache'/f'{i:02d}-{c}_{suffix}.npz',allow_pickle=False) as d:
                    xy.append({k:d[k].astype(float) for k in ('H','D','P')})
            xy.append({k:xy[0][k]-xy[1][k] for k in xy[0]})
            for view,values in zip(('pos','neg','difference'),xy):
                ref=values['P'].ravel()
                for a in ('H','D'):
                    matrix=values[a]
                    scores=(matrix-matrix.mean(axis=0))@coef[a+str(i%4)]
                    r=np.corrcoef(np.column_stack((ref,scores[:,:25])),rowvar=False)[0,1:]
                    ratio=scores[:,1:25].std(axis=0)/scores[:,0].std()
                    group=[rows[a,i,c,view,k] for k in range(1,25)]
                    for col,v in [('r',np.repeat(r[0],24)),('control',r[1:]),('scale',ratio)]:
                        check(np.array([float(t[col]) for t in group]),v)
                    if view=='difference':
                        for k,n in ((0,25),(12,28)):
                            p=parts[a,i,c,k]
                            cov=np.cov(np.column_stack((ref,scores[:,[n,n+1,n+2,k]])),rowvar=False)*39
                            check(cov[0],np.array([float(p[m]) for m in
                                                  ('denom','switched','smooth','randomized','full')]))
    print('All 1200 target correlations, 13824 control comparisons and 384 slope rows replayed')


if __name__=='__main__':
    with threadpool_limits(limits=2):
        main()
