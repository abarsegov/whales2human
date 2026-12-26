"""Compact S26 audit. NumPy suffices for checking exported scalar tracks."""
from pathlib import Path
import csv
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
FILE=ROOT/'s26-tracks.npz'
ARMS=('H','HR','D','P')
CASES={'Cal':('query','null','blank'), 'A':('query','forward','third'),
       'B':('query','forward_B','third_B'), 'E':('query','forward_early','third_early'),
       'Missing':('query','forward','blank'), 'Reverse':('query','reverse','third'),
       'Orphan':('orphan','forward','third'), 'Null':('query','null','blank'),
       'Noise':('qnoise','tnoise','snoise')}


def export():
    # Author only. Reopen the verified synthetic archive, never any model or audio.
    from threadpoolctl import threadpool_limits
    import s26_search
    with threadpool_limits(limits=1):
        data,_=s26_search.features()
    keys=sorted(k for k in data if not(k[0]=='Binary' and k[2] in CASES['Noise']))
    labels=np.array([f'{p}/{i}/{c}' for p,i,c in keys])
    values=np.array([[data[k][a][:,0] for a in ARMS] for k in keys],dtype=np.float64)
    assert len(set(labels))==744 and values.shape==(744,4,40)
    with FILE.open('xb') as f:
        np.savez_compressed(f,labels=labels,values=values,arms=np.array(ARMS))
    with np.load(FILE,allow_pickle=False) as f:
        assert np.array_equal(f['values'],values) and np.array_equal(f['labels'],labels)


def score(x,y):
    # Last dimension is time. Evaluate correlations with direct centering.
    a=x-x.mean(axis=-1,keepdims=True)
    b=y-y.mean(axis=-1,keepdims=True)
    aa=np.linalg.norm(a,axis=-1)
    bb=np.linalg.norm(b,axis=-1)
    r=np.sum(a*b,axis=-1)/np.where((aa>1e-12)&(bb>1e-12),aa*bb,1.)
    r=np.where((aa>1e-12)&(bb>1e-12),r,0.)
    return np.rint(1e6*np.sqrt(x.shape[-1]-3)*np.arctanh(np.clip(r,-.999999,.999999))).astype(np.int64)


def load():
    with np.load(FILE,allow_pickle=False) as f:
        assert tuple(f['arms'])==ARMS
        z=f['values']
        assert z.shape==(744,4,40) and np.isfinite(z).all()
        data=dict(zip(f['labels'],z))
        assert len(data)==744
    with (ROOT/'s26-picks.csv').open(newline='',encoding='utf8') as f:
        records=[r for r in csv.DictReader(f) if r['arm'] in ARMS]
    assert len(records)==3456
    return data,records


def banks(data,p,a,c):
    start=0 if c=='Cal' else 24
    ids=np.arange(start,start+24)
    if c=='Noise':
        p='Real'
    orders=[ids]+[ids[np.random.default_rng([26122726,1000,i]).permutation(24)] for i in (0,1)]
    return tuple(np.stack([data[f'{p}/{i}/{case}'][ARMS.index(a)] for i in order])
                 for case,order in zip(CASES[c],orders))


def certify_edges(data,records):
    groups={}
    count=0
    for r in records:
        key=r['panel'],r['arm'],r['condition']
        if key not in groups:
            groups[key]=banks(data,*key)
        x,y,z=groups[key]
        n,q,j,t=[int(r[v]) for v in ('n','q','j','t')]
        xx=x[int(r['draw'])%24,q:q+n]
        yy=y[j,t:t+n]
        vals=[int(score(xx,yy))]
        if r['method']=='triple':
            k,s=int(r['k']),int(r['s'])
            zz=z[k,s:s+n]
            vals.extend([int(score(xx,zz)),int(score(yy,zz))])
        assert vals==[int(r[v]) for v in ('qt','qs','ts') if r[v]],r
        assert min(vals)==int(r['score'])
        count+=len(vals)
    assert count==6912
    print('Verified',count,'reported edges on',len(records),'scalar proposals.')


def certify_query(data,records,p,a,c,d):
    x,y,z=banks(data,p,a,c)
    rows={r['method']:r for r in records if (r['panel'],r['arm'],r['condition'],int(r['draw']))==(p,a,c,d)}
    pair,tri=rows['pair'],rows['triple']
    floor=int(tri['score'])
    best_pair=best_tri=None
    for n in range(12,29):
        m=41-n
        def spans(u):
            return np.lib.stride_tricks.sliding_window_view(u,n,axis=-1).reshape(-1,n)
        ts,ss=spans(y),spans(z)
        for q,v in enumerate(spans(x[d%24])):
            left,right=score(v,ts),score(v,ss)
            pos=int(left.argmax())
            j,t=divmod(pos,m)
            k=(int(left[pos]),-n,-q,-j,-t)
            if best_pair is None or k>best_pair:
                best_pair=k
            # Every triple that can tie or beat the report must pass both bounds.
            i=np.flatnonzero(left>=floor)
            h=np.flatnonzero(right>=floor)
            if not len(h):
                continue
            for l in i:
                cross=score(ts[l],ss[h])
                for r in np.flatnonzero(cross>=floor):
                    j,t=divmod(int(l),m)
                    u,s=divmod(int(h[r]),m)
                    vals=(int(left[l]),int(right[h[r]]),int(cross[r]))
                    k=(min(vals),sum(vals),-n,-q,-j,-t,-u,-s)
                    if best_tri is None or k>best_tri:
                        best_tri=k
    def fields(row,names):
        return tuple(-int(row[v]) for v in names)
    assert best_pair==(int(pair['score']),*fields(pair,'nqjt'))
    assert best_tri==(floor,sum(int(tri[v]) for v in ('qt','qs','ts')),*fields(tri,'nqjtks'))
    print(p,a,c,d,'pair and triple global maxima and ties verified.')


def main():
    start=time.process_time()
    args=sys.argv[1:]
    if args==['--export']:
        export()
        args=[]
    data,records=load()
    certify_edges(data,records)
    if not args:
        for p in ('Real','Binary'):
            for a in ARMS:
                certify_query(data,records,p,a,'A',24)
    elif len(args)==4:
        certify_query(data,records,*args[:3],int(args[-1]))
    else:
        raise SystemExit('Optional example arguments: Real H A 24')
    print('CPU seconds',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
