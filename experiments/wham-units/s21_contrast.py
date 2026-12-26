"""S21. Frozen matched contrasts using only archived synthetic windows."""
from pathlib import Path
from hashlib import sha256
from statistics import median
import csv
import io
import json
import time
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
MANIFESTS = {
    's12': '9f329ca92ff506c8b09ae609f42126f52c837159e454dd5f770d672d9bab946a',
    's13': '859265c7d3e8acc525a968fd5c52404b4778c06e1b8f2e15e3bdfc7a88573bb7',
    's20': 'c9ac940cd2189b1371b1aae48c54c5131bc0dc40795b26e8826b752007d5ae78',
}
AXES = 'c765afcf9c522d4d262324a41f3a8b2c74c1244d353e4edf91e47d27918a92dd'
TRACKS = '069d4c0a57c51a29b70b95f5b0dc12bd9c754f2b842735e9d3062da253a5a7a9'
COLLECT = 'a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
CASE = ('binary','phase','saturated','shuffle','noise','binary_B','phase_B',
        'binary_early','phase_early')
VIEWS = {'B': '_B', 'E': '_early'}
DIMS = {'H':1280, 'D':32, 'P':1}
SCALARS = ('h','hr','d','dr')
EPS = 1e-12


def checked(p, digest):
    b = p.read_bytes()
    if sha256(b).hexdigest() != digest:
        raise ValueError(p.name)
    return b


def verify_archives():
    all_keys = {(i,c) for i in range(24) for c in CASE}
    seen = {k:set() for k in ('matched','input','interior')}
    indices = {}
    for name, expected in MANIFESTS.items():
        data = json.loads(checked(ROOT/(name+'_cache')/'complete.json', expected))
        index = {(e['draw'],e['case']):e for e in data}
        assert set(index) == all_keys and len(index) == len(data)
        assert all(e['code'] == COLLECT and max(e['errors'].values()) < 1e-10 for e in data)
        for field, count in zip(seen, (24,216,168)):
            found = {e[field] for e in data}
            assert len(found) == count and seen[field].isdisjoint(found)
            seen[field].update(found)
        for i in range(24):
            assert len({index[i,c]['matched'] for c in CASE}) == 1
            for c in CASE[:2]:
                assert index[i,c]['interior'] == index[i,c+'_early']['interior']
        indices[name] = index
    return indices


def fetch(name, index):
    scalar = name == 's20'
    if scalar:
        with np.load(io.BytesIO(checked(ROOT/'s20-axes.npz',AXES)), allow_pickle=False) as f:
            axes = {a:f[a.upper()] for a in SCALARS}
        with np.load(io.BytesIO(checked(ROOT/'s20-tracks.npz',TRACKS)), allow_pickle=False) as f:
            tracks = {a:f[a.upper()] for a in (*SCALARS,'P')}
    z = {}
    for i in range(24):
        for j in (0,1,5,6,7,8):
            c = CASE[j]
            b = checked(ROOT/(name+'_cache')/f'{i:02d}-{c}.npz',index[i,c]['sha'])
            with np.load(io.BytesIO(b),allow_pickle=False) as f:
                assert set(f.files) == set(DIMS)
                for a,d in DIMS.items():
                    x = f[a].astype(np.float64)
                    assert x.shape == (40,d) and np.isfinite(x).all()
                    z[i,c,a] = x - x.mean(0)
            if scalar:
                for a in (*SCALARS, 'P'):
                    y = tracks[a][i,j]
                    expected = z[i,c,'P'][:,0] if a=='P' else z[i,c,a[0].upper()] @ axes[a]
                    assert np.max(abs(expected-y)) <= 1e-10
                    if a != 'P':
                        z[i,c,a] = y[:,None]
    return z


def sq(x):
    return float(np.sum(x*x))


def cosine(x, y):
    a, b = sq(x)**.5, sq(y)**.5
    if min(a,b) <= EPS:
        return 0., True
    r = float(np.sum(x*y)) / (a*b)
    assert abs(r) <= 1+EPS
    return r, False


def within(a,c,b,f):
    u, v = a-c, b-f
    s = sq(u) + sq(v)
    n = sq(a-b) + sq(c-f)
    m, x = cosine(u,v)
    binary, y = cosine(a,b)
    phase, z = cosine(c,f)
    bad = s+n <= EPS
    return dict(margin=m,share=0. if bad else s/(s+n),binary=binary,phase=phase,
                degenerate=int(bad or x or y or z))


def analyze(name, index):
    z = fetch(name, index)
    local, pairs = [], []
    for view, suffix in VIEWS.items():
        def product(i,j,arm):
            u = z[i,'binary',arm]-z[i,'phase',arm]
            v = z[j,'binary'+suffix,arm]-z[j,'phase'+suffix,arm]
            return u @ v.T

        for a in (*DIMS, *(SCALARS if name=='s20' else ())):
            meta = dict(archive=name, arm=a, view=view)
            for i in range(24):
                stats = within(z[i,'binary',a],z[i,'phase',a],
                               z[i,'binary'+suffix,a],z[i,'phase'+suffix,a])
                local.append(dict(**meta,draw=i,**stats))
            for i in range(0,24,2):
                fwd, x = cosine(product(i,i+1,a),product(i,i+1,'P'))
                rev, y = cosine(product(i+1,i,a),product(i+1,i,'P'))
                pairs.append(dict(**meta,pair=i//2,forward=fwd,reverse=rev,
                                  agreement=(fwd+rev)/2,degenerate=int(x or y)))
    return local, pairs


def summarize(local,pairs):
    out = []
    for name, arm in dict.fromkeys((r['archive'],r['arm']) for r in local):
        row = dict(archive=name,arm=arm)
        wins, strong, common = set(range(24)), set(range(24)), set(range(12))
        for view in VIEWS:
            def subset(rows):
                return [r for r in rows if (r['archive'],r['arm'],r['view'])==(name,arm,view)]
            d,p = subset(local),subset(pairs)
            assert len(d)==24 and len(p)==12
            w = {r['draw'] for r in d if r['margin']>EPS}
            s = {r['draw'] for r in d if r['share']>.5+EPS}
            g = {r['pair'] for r in p if r['agreement']>EPS}
            wins &= w
            strong &= w & s
            common &= g
            for field in ('binary','phase','margin','share','agreement'):
                row[view+'_'+field] = median(r[field] for r in (p if field=='agreement' else d))
            row[view+'_positive'] = len(w)
            row[view+'_dominant'] = len(s)
            row[view+'_consistent'] = len(g)
        row.update(both_assignment=len(wins),both_stronger=len(strong),both_pairs=len(common))
        out.append(row)
    return out


def main():
    start = time.process_time()
    tables = ('within','across','summary')
    paths = [ROOT/f's21-{k}.csv' for k in tables]
    assert not any(p.exists() for p in paths)
    local, pairs = [], []
    for name, index in verify_archives().items():
        d,p = analyze(name,index)
        local.extend(d)
        pairs.extend(p)
    summary = summarize(local,pairs)
    assert (len(local),len(pairs),len(summary)) == (624,312,13)
    for p, data in zip(paths,(local,pairs,summary)):
        with p.open('x',encoding='utf8',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
    elapsed = time.process_time()-start
    assert elapsed < 300 and sum(p.stat().st_size for p in paths) < 10*2**20
    print('Processed 432 synthetic inputs.',len(local),'within and',len(pairs),'across rows.')
    print('Degenerate rows:',sum(r['degenerate'] for r in local+pairs),'CPU seconds:',round(elapsed,3))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1),np.errstate(divide='raise',invalid='raise',over='raise'):
        main()
