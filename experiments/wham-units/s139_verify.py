"""Independent direct row-distance refit, truth and measurement audit, event-level verification."""
from pathlib import Path
from itertools import product
import time,sys,hashlib,csv,json,math
import numpy as np
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits

P=Path(__file__).resolve().parent
METHODS='HDUTRPZK'
TWO=range(2)


def sha(n):
    return hashlib.sha256((P/n).read_bytes()).hexdigest()


def read(n):
    return json.loads((P/n).read_bytes())


def rows(n):
    with (P/n).open(encoding='ascii',newline='') as f:
        return list(csv.DictReader(f))


def check(v,**items):
    assert set(v)==set(items)
    for key,a in items.items():
        if isinstance(a,float):
            assert abs(float(v[key])-a)<=1.e-7,(key,v[key],a)
        else:
            assert str(a)==v[key],(key,v[key],a)


def generator(d,r):
    new=lambda u:np.random.Generator(np.random.PCG64([261231131,d,100*r+u]))
    g=new(1)
    k=np.arange(30)//3
    g.shuffle(k)
    edges=[0.,.125,.25,1.,3.,5.]
    t=[]
    for code,val in zip(k,g.random(30)):
        j=code%5
        t.append((1 if code>=5 else -1)*(edges[j]+val*(edges[j+1]-edges[j])))
    return [t,new(7).uniform(-1,1,30)*5.]


def archive():
    ledger=read('s139-ledger.json')
    assert sha('s139-lock.json')==ledger['lock'] and all(sha(k)==v for k,v in ledger['outputs'].items())
    lock=read('s139-lock.json')
    assert lock['methods']==METHODS and lock['shape']==[8,12,2,2,30,4]
    assert sha('s139-predictions.npy')==lock['predictions'] and sha('s139-support.csv')==lock['support']
    assert len(lock['inputs'])==15 and all(sha(k)==v for k,v in lock['inputs'].items())
    assert len(lock['code'])==5 and all(sha(k)==v for k,v in lock['code'].items())
    support=rows('s139-support.csv')
    assert len(support)==24
    ids=[]
    yy=np.empty((24,2,2,30))
    k=0
    for side,n in enumerate((131,135)):
        prefix=f's{n}-'
        source=read(prefix+'truth.json')
        ix=np.array(source['index'])
        assert ix.shape==(24,3,2,2) and sorted(ix.flat)==list(range(288))
        ref=np.random.Generator(np.random.PCG64([261231000+n,24,91])).permutation(288)
        assert np.array_equal(ix.ravel(),ref)
        records=rows(prefix+'detectors.csv')
        by={(int(a['slot']),a['detector']):a for a in records}
        assert len(by)==len(records)==576
        with np.load(P/(prefix+'events.npz'),allow_pickle=False) as z:
            for d,r in product(range(24),TWO):
                meta=source['settings'][d][r]
                expected=np.array(meta['samples'])*88200
                assert np.array_equal(meta['delays'],generator(d,r))
                yy[d,:,r]=meta['delays']
                for c,tag in enumerate('BIN'):
                    tracks=[]
                    for j,kind in product(TWO,('wh','ac')):
                        q=ix[d,c,j,r]
                        a=by[q,kind]
                        t=z[str(q)+'_'+kind]
                        tracks.append(t)
                        assert len(t)==int(a['count']) and np.all(t[1:]>t[:-1])
                        assert (int(a['draw']),a['panel'],int(a['record']),int(a['ms']))==(d,tag,r,j*30)
                        if c!=2:
                            assert len(t)==30 and max(abs(t-expected))==int(a['max_error_ticks'])<=49392000
                        else:
                            assert a['max_error_ticks']==''
                        assert a['eligible']==str(int(c<2))
                    qualified=all(len(t)==len(tracks[0])>=10 for t in tracks)
                    if qualified:
                        qualified=all(max(col)-min(col)<=98784000 for col in zip(*tracks))
                    assert qualified==(c!=2)
        for tag,kind,ms in product('BIN',('wh','ac'),(0,30)):
            part=[a for a in records if (a['panel'],a['detector'],int(a['ms']))==(tag,kind,ms)]
            assert len(part)==48
            check(support[k],source=n,panel=tag,detector=kind,ms=ms,peaks=sum(int(a['count']) for a in part),
                  positive=sum(int(a['count'])>0 for a in part),allowed=sum(int(a['eligible']) for a in part),
                  largest_error_ticks=max(int(a['max_error_ticks'] or 0) for a in part))
            k+=1
        ids.append(ix)
    return ids,yy


def optimum(y):
    a=np.sort(y.flatten())
    widths=(a[None,:]-a[:,None])<.5
    end=widths.sum(axis=1)-1
    i=int(np.argmax(end-np.arange(len(a))))
    return .5*(a[i]+a[end[i]])


def kernel(x,training):
    return np.exp(-.5*cdist(x,training,'sqeuclidean'))


def solve(x,y):
    matrix=kernel(x,x)+np.eye(len(x))*.01
    offset=y.mean(axis=0)
    return offset,np.linalg.solve(matrix,y-offset)


def refit(ids,y):
    # Train with the placement as outer axis, different ordering from the primary code.
    labels=y[:12]
    shuffle=np.random.Generator(np.random.PCG64([261231139,1])).permutation(12)
    bad=np.empty_like(labels)
    for i,j in enumerate(shuffle):
        bad[j]=labels[shuffle[(i+1)%12]]
    target=np.tile(np.stack([labels.flatten(),bad.flatten()],axis=1),(2,1))
    z=np.zeros((8,12,2,2,30,4))
    z[-1]=optimum(labels)
    for family,keys in [('H',['H','HS']),('D',['D','DS']),('U',['U']),('T',['wh'])]:
        def feature(side,clock,train=False):
            idx=ids[side][:12 if train else 24,:2,clock,:]
            if not train:
                idx=idx[12:]
            with np.load(P/('s131-events.npz' if not side else 's135-events.npz'),allow_pickle=False) as f:
                return [np.concatenate([f[str(s)+'_'+key].reshape(30,-1) for s in idx.flat]).astype(float)
                        for key in keys]
        train=[np.vstack(pair) for pair in zip(feature(0,0,True),feature(0,1,True))]
        means=[x.sum(0)/2880 for x in train]
        den=[math.sqrt(np.einsum('ij,ij->',x-m,x-m)*len(keys)/2880) for x,m in zip(train,means)]
        def norm(xs):
            return np.hstack([(x-m)/s for x,m,s in zip(xs,means,den)])
        x=norm(train)
        del train
        offset,coef=solve(x,target if family=='H' else target[:,:1])
        pack=lambda a:a.reshape(12,2,2,30)
        for side,j in product(TWO,TWO):
            parts=feature(side,j)
            v=2*side+j
            if family=='U':
                a,b,c,d=parts[0].T
                z[5,...,v]=pack((b-a+c-d)/64.)
            fit=kernel(norm(parts),x)@coef+offset
            z[METHODS.index(family),...,v]=pack(fit[:,0])
            if family=='H':
                z[4,...,v]=pack(fit[:,1])
    return z


def event(x,y):
    e=[abs(u-y) for u in x]
    ok=max(e)<.25
    span=max(x)-min(x)>=.5
    return dict(ok=ok,signed=ok and all(u*y>0 for u in x),A=max(e[:2])<.25,F=max(e[2:])<.25,
                conflict=span,short_miss=not ok and not span,
                placement=abs(x[1]-x[0])>=.5 or abs(x[3]-x[2])>=.5,
                rendering=abs(x[2]-x[0])>=.5 or abs(x[3]-x[1])>=.5),e


def verify(data,rerun,y):
    summary,views,draws,bands=[rows('s139-'+w+'.csv') for w in ('summary','views','draws','bands')]
    assert (len(summary),len(views),len(draws),len(bands))==(16,64,192,80)
    p_ok=True
    perfect={}
    for a,key in enumerate(METHODS):
        for c,tag in enumerate('BI'):
            h=2*a+c
            names=dict(method=key,panel=tag)
            bits=[]
            errors=[]
            ys=[]
            for d,r,i in product(range(12),TWO,range(30)):
                x=data[a,d,c,r,i].tolist()
                t=float(y[d,c,r,i])
                flags,e=event(x,t)
                other,f=event(rerun[a,d,c,r,i].tolist(),t)
                assert flags==other and [u<.25 for u in e]==[u<.25 for u in f]
                bits.append(flags)
                errors.append(e)
                ys.append(abs(t))
            counts=lambda b:{k:sum(x[k] for x in b) for k in bits[0]}
            full=counts(bits)
            whole=0
            omissions=[]
            for d in range(12):
                part=bits[d*60:d*60+60]
                m=sum(all(x['ok'] for x in part[i:i+30]) for i in [0,30])
                whole+=m
                check(draws[h*12+d],**names,draw=12+d,n=60,paths=m,**counts(part))
                omissions.append(full['ok']-counts(part)['ok'])
            worst=sorted(max(e) for e in errors)
            q=lambda p:float(worst[math.ceil(p*len(worst))-1])
            check(summary[h],**names,events=720,**full,paths=whole,delete_min=min(omissions),
                  delete_max=max(omissions),delete_n=660,median=q(.5),p95=q(.95),maximum=q(1))
            lo=0
            for k,hi in enumerate([.125,.25,1.,3.,5.]):
                b=[v for w,v in zip(ys,bits) if lo<=w<hi or (hi==5 and w==5)]
                check(bands[h*5+k],**names,lo=lo,hi=hi,n=len(b),**counts(b))
                lo=hi
            for j,(v,err) in enumerate(zip(('A0','A30','F0','F30'),zip(*errors))):
                check(views[h*4+j],**names,view=v,n=len(err),hits=sum(x<.25 for x in err),
                      mae=math.fsum(err)/len(err),max_error=max(err))
            if key=='H':
                perfect[tag]=full['ok']==720
            if key=='P':
                p_ok=p_ok and full['ok']>=684
    assert read('s139-gates.json')==dict(usable=p_ok,H=perfect,passed=p_ok and all(perfect.values()))


def main():
    start=time.process_time()
    ids,y=archive()
    data=np.load(P/'s139-predictions.npy',allow_pickle=False)
    other=refit(ids,y)
    assert data.shape==other.shape and np.all(np.isfinite(data)) and np.all(np.isfinite(other))
    delta=float(np.max(abs(data-other)))
    assert delta<=1.e-7,delta
    verify(data,other,y[12:])
    print('PASS S139 direct refit, 46080 predictions, all events, guard and table decisions, max difference',
          delta,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
