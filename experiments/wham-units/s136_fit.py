"""Fit with ordinal pairing in training only. Seal similarities on shuffled held views."""
from pathlib import Path
import csv,sys,io,time,json,hashlib
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from threadpoolctl import threadpool_limits

P=Path(__file__).resolve().parent
FILES=['s136-plan.md']+['s136_'+n+'.py' for n in ('fit','score','verify','examples')]
OLD={131:'5fbd56fc30decd9528f92a6227bf1b70505c84e160993766e736de91b36cbddb',
     135:'e4f54cfa6c3da1f65dcd2f66a4bc6f684f2408292ff9ca79e5299ba7f3f2c85e'}
METHODS=['H','C','D','U','R','T']
SCALE=100000
SEED=261231136
TIME=1411200000


def sha(name):
    return hashlib.sha256((P/name).read_bytes()).hexdigest()


def read(name):
    return json.loads((P/name).read_bytes())


def dump(obj):
    return (json.dumps(obj,indent=1,allow_nan=False)+'\n').encode()


def save(name,data,check=False):
    if check:
        assert (P/name).read_bytes()==data,name
    else:
        with (P/name).open('xb') as fp:
            fp.write(data)


def table(rows):
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode('ascii')


def array(v):
    buf=io.BytesIO()
    np.save(buf,v,allow_pickle=False)
    return buf.getvalue()


def inputs():
    pins={}
    index=[]
    support=[]
    for n,key in OLD.items():
        name=lambda suffix:f's{n}-'+suffix
        ledger=name('ledger.json')
        assert sha(ledger)==key
        base=read(ledger)
        lock=name('lock.json')
        assert sha(lock)==base['lock']
        files={ledger:key,lock:base['lock'],name('events.npz'):read(lock)['events']}
        for label in ('detectors.csv','gates.json'):
            files[name(label)]=base['outputs'][name(label)]
        assert all(sha(f)==h for f,h in files.items())
        assert read(name('gates.json'))['eligible']
        pins.update(files)
        ids=np.random.default_rng([261231000+n,24,91]).permutation(288).reshape(24,3,2,2)
        with (P/name('detectors.csv')).open(encoding='ascii',newline='') as stream:
            items=list(csv.DictReader(stream))
        ref={(int(rec['slot']),rec['detector']):rec for rec in items}
        assert len(items)==len(ref)==576
        with np.load(P/name('events.npz'),allow_pickle=False) as z:
            assert len(z.files)==2304
            for d,c,r in np.ndindex(24,3,2):
                times=[]
                for j in range(2):
                    slot=int(ids[d,c,j,r])
                    for mark in ('wh','ac'):
                        rec=ref[slot,mark]
                        t=z[f'{slot}_{mark}']
                        assert (int(rec['draw']),rec['panel'],int(rec['record']),int(rec['ms']))==(d,'BIN'[c],r,30*j)
                        assert len(t)==int(rec['count']) and int(rec['eligible'])==int(c<2)
                        assert t.ndim==1 and (np.diff(t)>0).all()
                        if c<2:
                            assert len(t)==30 and 0<=int(rec['max_error_ticks'])<=49392000
                        else:
                            assert not rec['max_error_ticks']
                        times.append(t)
                good=min(map(len,times))>=10 and len(set(map(len,times)))==1
                good=good and np.ptp(np.stack(times),axis=0).max()<=98784000
                assert good==(c<2)
        for panel in 'BIN':
            for mark in ('wh','ac'):
                for ms in [0,30]:
                    part=[t for t in items if t['panel']==panel and t['detector']==mark and int(t['ms'])==ms]
                    assert len(part)==48
                    counts=[int(v['count']) for v in part]
                    support.append(dict(source=n,panel=panel,detector=mark,ms=ms,peaks=sum(counts),
                       positive=sum(v>0 for v in counts),allowed=sum(int(v['eligible']) for v in part),
                       largest_error_ticks=max(int(v['max_error_ticks'] or 0) for v in part)))
        index.append(ids[:,:2].swapaxes(2,3))
    return pins,index,support


def views(side,ids,typ):
    keys={'H':['H','HS'],'D':['D','DS'],'U':['U'],'T':['wh']}[typ]
    parts=[]
    with np.load(P/('s131-events.npz' if side==0 else 's135-events.npz'),allow_pickle=False) as z:
        for key in keys:
            width={'H':1280,'D':32,'U':4,'T':1}[typ]
            x=np.empty((*ids.shape,30,width))
            for i in np.ndindex(*ids.shape):
                x[i]=z[str(ids[i])+'_'+key].reshape(30,width)
            assert np.isfinite(x).all()
            if typ=='T':
                x/=TIME
            else:
                x-=x.mean(axis=-2,keepdims=True)
                rms=np.sqrt((x[:12]**2).sum(axis=-1).mean())
                assert rms>0
                x/=rms*np.sqrt(len(keys))
            parts.append(x)
    return np.concatenate(parts,axis=-1) if len(parts)>1 else parts[0]


def unit(x):
    norm=np.linalg.norm(x,axis=-1,keepdims=True)
    return x/np.where(norm==0,1.,norm)


def projector(train):
    mat=train@train.T
    mat.flat[::len(mat)+1]+=1.
    return cho_solve(cho_factor(mat,lower=True),train)


def shuffle_columns():
    rng=np.random.default_rng([SEED,1])
    return np.concatenate([rng.permutation(30)+30*i for i in range(48)])


def scramble(side,c,r,j):
    return np.random.default_rng([SEED,2,side,c,r,j]).permutation(360)


def representation(x,side,typ):
    train=x[:12].mean(3).reshape(1440,-1)
    out={}
    if typ!='T':
        filt=projector(train)
        if typ=='H':
            corrupt=shuffle_columns()
    for c,r,j in np.ndindex(2,2,2):
        order=scramble(side,c,r,j)
        test=x[12:,c,r,j].reshape(360,-1)[order]
        if typ=='T':
            out['T',c,r,j]=test
        else:
            embed=unit(test@filt.T)
            out[typ,c,r,j]=embed
            if typ=='H':
                out['C',c,r,j]=unit(test)
                out['R',c,r,j]=embed[:,corrupt] if side else embed
    return out


def similarity(a,b,timing=False):
    v=-abs(a-b.T) if timing else a@b.T
    assert np.isfinite(v).all() and np.max(abs(v))<100.
    return np.rint(v*SCALE).astype('<i4')


def fit():
    scores=np.zeros((6,2,2,2,360,360),dtype='<i4')
    pins,ids,rows=inputs()
    for typ in ('H','D','U','T'):
        a,b=[representation(views(side,ids[side],typ),side,typ) for side in range(2)]
        for key,c,r,j in a:
            scores[METHODS.index(key),c,r,j]=similarity(a[key,c,r,j],b[key,c,r,1-j],key=='T')
        del a,b
    return scores,pins,rows


def main():
    tic=time.process_time()
    assert not any((P/n).exists() for n in ['s136-lock.json','s136-matrices.npy','s136-support.csv'])
    data,pins,rows=fit()
    save('s136-support.csv',table(rows))
    save('s136-matrices.npy',array(data))
    lock=dict(code={n:sha(n) for n in FILES},inputs=pins,matrices=sha('s136-matrices.npy'),
              support=sha('s136-support.csv'),methods=METHODS,shape=list(data.shape),scale=SCALE)
    save('s136-lock.json',dump(lock))
    print('PASS S136 sealed shuffled scores',sha('s136-lock.json'),'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
