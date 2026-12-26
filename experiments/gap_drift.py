"""GD. Drift-resistant off-diagonal timing contrasts on two catalogues."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import random
import re
import runpy
import sys
import numpy as np

if not __debug__:
    raise RuntimeError("Enable assertions")
stage,reader,pacific,dominica,pairs = sys.argv[1:]
assert stage in ('rebuild','main','stress','all','library')
assert sha256(Path(reader).read_bytes()).hexdigest()=='6f7ce4df39812afad03440bcdb33ef6a59deb530a65b69843be9d5d8c26e3307'
api = runpy.run_path(reader)
exact = runpy.run_path(str(Path(__file__).with_name('drift_exact.py')))


@lru_cache(None)
def weights(m,mode):
    i,j = np.triu_indices(m,1)
    e = np.eye(m)
    incidence = e[i]+e[j]
    if mode=='weak':
        x = np.column_stack([incidence,i*j])
    elif mode=='full':
        x = np.column_stack([incidence,e[i]*j[:,None]+e[j]*i[:,None]])
    else:
        raise ValueError(mode)
    near = (j-i==1)
    a = near.astype(float)
    w = a-x@np.linalg.lstsq(x,a,rcond=None)[0]
    rational = exact['weights'](m,mode)
    if rational is None:
        assert m==4 and mode=='full' and np.linalg.norm(w)<1e-10
        return None
    w /= w[near].sum()
    np.testing.assert_allclose(w,rational,rtol=0,atol=1e-9)
    assert w[near].min()>=-1e-12
    result = np.zeros((m,m))
    result[i,j] = result[j,i] = w
    v = np.arange(m)
    assert abs(result.sum(axis=1)).max()<1e-9
    assert abs(v@result@v)<1e-8
    if mode=='full':
        assert abs(result@v).max()<1e-9
    return result


def scatter(z,w):
    x = z-z.mean(axis=0)
    return float(((x@w)*x).sum()/2)


def test(m,mode):
    w = weights(m,mode)
    if w is None:
        return
    v = np.arange(m)
    a = np.arange(8)
    trend = a[:,None]*v[None,:]+(a%3)[:,None]
    assert abs(scatter(trend,w))<1e-7
    # Deterministic sample with covariance I + .3 * neighbour adjacency.
    r = np.eye(m)+.3*(np.abs(v[:,None]-v[None,:])==1)
    p = np.linalg.cholesky(r).T
    z = np.vstack([p,-p])*np.sqrt((2*m-1)/2)
    assert abs(scatter(z,w)/(2*m-1)-.3)<1e-9
    if mode=='full':
        u = np.arange(len(z))[:,None]
        extra = (u%5)*v[None,:]/3+(u%7)
        assert abs(scatter(z+extra,w)-scatter(z,w))<1e-7
    for k in range(m+1):
        jump = np.diff(np.eye(m+1)[k])
        assert jump@w@jump <= 1e-9


for size in range(4,10):
    for kind in ('weak','full'):
        test(size,kind)
w4 = weights(4,'weak')
np.testing.assert_allclose(w4[np.triu_indices(4,1)],[.2,-.8,.6,.6,-.8,.2],atol=1e-10)
x4 = np.arange(4)+np.eye(4)[0]
assert abs(x4@w4@x4/2-.4)<1e-10


def cells(records,which='base',voice=None):
    groups = defaultdict(list)
    for line,date,g,t,m,raw in records:
        if which=='floor' and min(raw)<=.05:
            continue
        if which in ('unpaired','id') and line in paired:
            continue
        if which=='id' and not re.fullmatch('[1-9][0-9]{3}',voice[line]):
            continue
        key = (date,g,'*' if which=='pooled' else t,m)
        groups[key].append((line,raw))
    return {k:(np.log(np.array([x[1] for x in v])),[x[0] for x in v])
            for k,v in sorted(groups.items()) if len(v)>=10}


def units(scores,key):
    daily = defaultdict(list)
    for k,v in scores.items():
        daily[k[0]].append(v)
    blocks = defaultdict(list)
    for d,group in daily.items():
        unit = '2015-03-31' if d=='2015-04-01' and key=='S01' else d
        blocks[unit].append(fsum(group)/len(group))
    return np.array([fsum(blocks[u])/len(blocks[u]) for u in sorted(blocks)])


def parent(z):
    m = z.shape[1]
    i,j = np.triu_indices(m,1)
    co = np.cov(z,rowvar=False)
    return co[i,j]@(((j==i+1).astype(float)-((i>0)*1.+(j<m-1))/(m-2))/(m-3))


paired = {int(r[k]) for r in api['read'](Path(pairs),'pairs') if r['table']=='DominicaCodas'
          for k in ('line','other_line')}
idn = {i:r['IDN'].strip() for i,r in enumerate(api['read'](Path(dominica),'S01'),2)}
data = {k:api['rows'](Path(p),k)[1] for k,p in (('S02',pacific),('S01',dominica))}
base = {k:cells(rows) for k,rows in data.items()}
if stage in ('all','rebuild'):
    print('GD-01 input hashes checked. Archive calls cells units parent_x1000')
for k,expected in [('S02',(10117,331,118,3.053)),('S01',(6259,140,74,3.851))]:
    ref = api['analyze'](data[k],'base',paired)[0]
    assert ref.keys()==base[k].keys()
    direct = {key:parent(z) for key,(z,_) in base[k].items()}
    assert all(abs(v-ref[key][1])<1e-8 for key,v in direct.items())
    vals = units(direct,k)
    counts = sum(len(z) for z,_ in base[k].values()),len(ref),len(vals)
    assert counts==expected[:3] and abs(vals.mean()*1000-expected[3])<.0006
    if stage in ('all','rebuild'):
        print(k,*counts,f'{vals.mean()*1000:+.6f}')
if stage in ('all','rebuild'):
    print('GD-02 deterministic tests passed. m mode and smallest adjacent coefficient')
for m in sorted({key[-1] for panel in base.values() for key in panel}):
    for mode in ('weak','full'):
        test(m,mode)
        w = weights(m,mode)
        if stage in ('all','rebuild'):
            print(m,mode,'no contrast' if w is None else f'{w.diagonal(1).min():.8f}')
if stage=='rebuild':
    sys.exit()

def restrict(table,panel):
    return {key:v for key,v in table.items()
            if panel=='all' or (panel=='four' and key[-1]==4)
            or (panel=='longer' and key[-1]>=5)}


def score(z,mode):
    s = scatter(z,weights(z.shape[1],mode))/(len(z)-1)
    second = exact['score'](z.tolist(),mode)
    assert abs(s-second)<1e-8
    return s


def interval(counts,archive):
    vals = units(counts,archive)
    if len(vals)<2:
        return [np.nan]*6
    lo,hi = api['bootstrap'](vals.tolist())
    omit = (vals.sum()-vals)/(len(vals)-1)
    oc = [units({k:v for k,v in counts.items() if k!=drop},archive).mean()
          for drop in counts]
    return lo,hi,min(omit),max(omit),min(oc),max(oc)


def fmt(numbers):
    return ' '.join(f'{1000*x:+.6f}' for x in numbers)


def report(archive,label,table,mode,bootstrap=False):
    if not table:
        print(archive,label,'no eligible cell')
        return
    q = {key:score(z,mode) for key,(z,_) in table.items()}
    before = {key:parent(z) for key,(z,_) in table.items()}
    vals = units(q,archive)
    num = sum(len(z) for z,_ in table.values())
    print(archive,label,num,len(q),len(vals),int(sum(vals>0)),
          fmt([units(before,archive).mean(),vals.mean()]))
    if bootstrap:
        bands = interval(q,archive)
        print(' interval, omit unit, omit cell',fmt(bands),'passes',
              bool(min(bands[0],bands[2],bands[4])>0))


def primary():
    print('GD-03 calls cells units positive parent drift_adjusted (x1000)')
    for panel,mode in [('longer','full'),('four','weak'),('all','weak')]:
        for k in data:
            report(k,panel+'-'+mode,restrict(base[k],panel),mode,True)


if stage in ('all','main'):
    primary()
if stage=='main':
    sys.exit()

def split_codes(label,table,mode):
    if not table:
        print('IDN',label,'unavailable')
        return
    matrix = {}
    multi = df = 0
    for key,(z,lines) in table.items():
        w = weights(z.shape[1],mode)
        groups = defaultdict(list)
        for i,line in enumerate(lines):
            groups[idn[line]].append(i)
        multi += len(groups)>1
        n = len(z)
        total = score(z,mode)
        within = sum(scatter(z[g],w) for g in groups.values())
        center = np.array([z[groups[idn[line]]].mean(axis=0) for line in lines])
        between = scatter(center,w)
        assert abs(total-(within+between)/(n-1))<1e-8
        residual = z-center
        assert abs(within/(n-1)-exact['score'](residual.tolist(),mode))<1e-8
        df += n-len(groups)
        matrix[key] = (total,within/(n-1),between/(n-1),
                       within/(n-len(groups)) if n>len(groups) else None)
    means = []
    for i in range(4):
        col = {k:v[i] for k,v in matrix.items() if v[i] is not None}
        s = units(col,'S01')
        means.append(s.mean() if len(s) else np.nan)
    print('IDN',label,sum(len(z) for z,_ in table.values()),len(table),
          len(units({k:v[0] for k,v in matrix.items()},'S01')),multi,df,
          len(col),fmt(means))


def stress():
    print('GD-04 calls cells units positive parent drift_adjusted (x1000)')
    for k in data:
        for name in ('floor','pooled','unpaired'):
            if name=='unpaired' and k!='S01':
                continue
            table = cells(data[k],name)
            for m in {k0[-1] for k0 in table}:
                for mode in ('weak','full'):
                    test(m,mode)
            for panel,mode in [('longer','full'),('four','weak'),('all','weak')]:
                report(k,name+'-'+panel,restrict(table,panel),mode)
    print('IDN calls cells units multi_code df cells_with_df total within between within_per_df')
    coded = cells(data['S01'],'id',idn)
    for panel,mode in [('longer','full'),('four','weak'),('all','weak')]:
        split_codes(panel,restrict(coded,panel),mode)


if stage in ('all','stress'):
    stress()
