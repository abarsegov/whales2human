"""S52 supplementary numeric audit. Resolve every full-waveform digest difference.
No model calls. Compare scipy.signal.upfirdn with the adapter's reduction order.
"""
from pathlib import Path
import csv, json, runpy, sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s52_source as src
lv=runpy.run_path(str(ROOT/'s52-levels.py'))


def ordered(x):
    # For output index 441k + r, center the kernel at 160k + floor(160r / 441).
    # Preserve the original dot-product accumulation order over the 129 taps.
    axis=np.arange(441)*160
    centers,phase=np.divmod(axis,441)
    addresses=28224+phase[:,None]-441*np.arange(-64,65)
    weights=np.take(lv['taps'],np.clip(addresses,0,56448))
    weights[(addresses<0)|(addresses>56448)]=0.
    data=np.lib.stride_tricks.sliding_window_view(np.pad(x,64),129)
    z=np.empty((1000,441))
    for r,w in enumerate(weights):
        z[:,r]=np.einsum('ij,j->i',data[centers[r]::160],w)
    z=z.reshape(-1)
    z-=np.mean(z)
    z*=.05/np.sqrt(np.mean(z**2))
    z*=min(1.,.99/np.max(abs(z)))
    return z.astype(np.float32)


def main():
    seal=json.loads((ROOT/'s52-seal.json').read_text())
    direct={(q['draw'],q['c'],q['p'],q['v']):q for q in seal['ids']}
    by={}
    with (ROOT/'s52-levels.csv').open() as f:
        for w in csv.DictReader(f):
            k=(int(w['draw']),src.POLICIES.index(w['noise']),
               src.STATES.index(w['state'])*2+int(w['edit']),'BE'.index(w['receiver']))
            assert k not in by
            by[k]=w
    assert len(direct)==len(by)==768 and set(direct)==set(by)
    diff=[k for k,w in by.items() if w['fp32_hash']!=direct[k]['codec']]
    assert sorted(diff)==sorted(k for k,w in by.items() if w['hash_match']=='0')
    rows=[]
    for d in sorted(set(k[0] for k in diff)):
        waves,refs,_=src.render(d)
        for key in (k for k in diff if k[0]==d):
            _,c,p,v=key
            samples=src.crop(waves[c,p,v],v)
            assert lv['digest'](samples)==direct[key]['input']
            original=ordered(samples)
            alternative=lv['convert'](samples)[-1]
            assert lv['digest'](original)==direct[key]['codec']
            assert lv['digest'](alternative)==by[key]['fp32_hash']
            a=alternative.view(np.uint32).astype(np.int64)
            b=original.view(np.uint32).astype(np.int64)
            ix=np.flatnonzero(a!=b)
            assert np.array_equal(np.signbit(original),np.signbit(alternative))
            assert len(ix)>0 and abs(a[ix]-b[ix]).max()==1
            t=(ix*160)[:,None]+(16000-7000*v-refs[None,:])*441
            inside=np.any((t>=-3040*441)&(t<=-800*441),axis=1)
            rows.append(dict(draw=d,policy=src.POLICIES[c],version=p,receiver='BE'[v],
                             changed=len(ix),in_window=int(inside.sum()),max_ulp=int(abs(a[ix]-b[ix]).max()),
                             max_abs=float(abs(original-alternative).max()),indices=' '.join(map(str,ix))))
    dest=ROOT/'s52-rounding.csv'
    if dest.exists():
        with dest.open() as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in rows]
    else:
        with dest.open('x',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
    print('PASS all 768 codec digests accounted for, reduction-order exceptions',len(diff))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
