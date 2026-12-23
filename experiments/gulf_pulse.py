"""GI-02. python -I gulf_pulse.py PATH_TO_GULF_TABLES CACHE"""
from hashlib import sha1,sha256
from importlib.util import module_from_spec,spec_from_file_location
from itertools import product
from pathlib import Path
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gulf_interleaving import rows,ticks

PCM = '6f02bb01fd8f5719eb1849e47974b36eb53505638eadcd6b30291ca16138f694'
PIN = '36f03e3528620eaf83cad74b5560f753ae743918'
TARGETS = (2645,2646)


def load(root,cache):
    source = root/'gulf_codas.py'
    b = source.read_bytes()
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==PIN
    spec = spec_from_file_location('gulf',source)
    g = module_from_spec(spec)
    spec.loader.exec_module(g)
    x = np.load(cache/'june.npy',mmap_mode='r',allow_pickle=False)
    assert x.shape==(121*g.RATE,) and x.dtype==np.dtype('<i4')
    assert sha256(x).hexdigest()==PCM
    return g,x


def recover(root,cache):
    g,x = load(root,cache)
    target = {i:list(r.values()) for i,r in enumerate(rows(root,'gulf-codas.csv'),2) if i in TARGETS}
    def samples(a,b):
        assert 0<=a<b<=121
        return (x[int(a*g.RATE):int(b*g.RATE)]>>8).astype(float)
    times,levels,wave = g.clicks(samples,0,120)
    matches = {}
    generated = g.calls(times,levels,wave)
    for group,mid,low,total in generated:
        u = times[group]
        for i,r in target.items():
            if f'{u[0]:.4f}'!=r[1]:
                continue
            ms,lead = g.spacing(total)
            gaps = ' '.join(f'{1000*d:.1f}' for d in np.diff(u))
            fields = ['2018-06-28T10:49:44',f'{u[0]:.4f}',str(len(group)),g.kind(np.diff(u)),
                      f'{np.median(levels[group]):.1f}',f'{mid:.2f}',f'{low:.2f}',
                      f'{ms:.2f}',f'{lead:.1f}',gaps]
            diff = [k for k in range(10) if fields[k]!=r[k]]
            print('row, different field indices',i,diff)
            assert not diff and i not in matches
            f = np.fft.rfft(wave[group],g.N,axis=1)
            assert np.allclose(total,g.laid(f,list(range(len(group)))).sum(0),rtol=1e-11,atol=1e-11)
            matches[i] = group,f,ms,lead
    assert sorted(matches)==list(TARGETS)
    aa,bb = [matches[i][0] for i in TARGETS]
    assert set(aa).isdisjoint(bb)
    sample = np.rint(times*g.RATE).astype(int)
    leads = sample[aa[-1]]-sample[bb[:2]]
    print('B1 and B2 before A last in samples and ms',*leads,*np.round(leads*1000/g.RATE,6))
    assert np.all(leads>0)
    return g,[(matches[i][1],matches[i][2:]) for i in TARGETS]


def estimate(g,F,omit,reverse):
    order = [i for i in range(len(F)) if i!=omit]
    if reverse:
        order.reverse()
    ms,lead = g.spacing(g.laid(F,order).sum(0))
    return ticks(f'{ms:.2f}',100),float(f'{lead:.1f}'),lead


def classify(a,b):
    gap = b[0]-a[0]
    clear = min(a[1],b[1])>=2
    raw = min(a[2],b[2])>=2
    return gap,clear,gap>=20 and clear,gap>=20 and raw


def challenge(g,signals,reverse):
    print('reverse alignment',reverse)
    values = []
    for f,orig in signals:
        v = [estimate(g,f,i,reverse) for i in range(-1,len(f))]
        if not reverse:
            assert v[0][0]==round(orig[0]*100) and abs(v[0][2]-orig[1])<1e-9
        values.append(v)
    A,B = values
    print('omit A B (0 retains all), ms A B, lead A B (raw), gap ms, clear, pass, raw pass')
    for name,indices in [('all',[(0,0)]),('single',[(i,0) for i in range(1,len(A))]+
                                       [(0,j) for j in range(1,len(B))]),
                         ('one each',list(product(range(1,len(A)),range(1,len(B)))))]:
        results = []
        for i,j in indices:
            a,b = A[i],B[j]
            gap,clear,ok,raw = classify(a,b)
            if not i*j:
                print(i,j,a[0]/100,b[0]/100,round(a[2],5),round(b[2],5),gap/100,clear,ok,raw)
            results.append((gap,clear,ok,raw))
        gaps,clear,ok,raw = zip(*results)
        print(name,'n, gap range, clear, spacing met, pass, raw pass',
              len(gaps),min(gaps)/100,max(gaps)/100,sum(clear),sum(d>=20 for d in gaps),sum(ok),sum(raw))
        if name=='single':
            print('all single deletions stable',all(ok))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    g,signals = recover(*map(Path,sys.argv[1:]))
    for reverse in [False,True]:
        challenge(g,signals,reverse)
