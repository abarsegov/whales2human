"""S84. Blind integer margins for every V4 slot in four locked archives."""
from pathlib import Path
import itertools,hashlib,json,time,sys
from functools import lru_cache
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
PINS={
76:(6,'bcda26175916c59a3a0c4645515ee7d9304f3c4049c647dc82ba97262aa612ff','eaaf2c06ef7bc105aa9109b4b889d01705c5fe54f527239b1d14f9e19f322227'),
78:(9,'99b033b0cfb478b9ec8bc396a51366717871c43a6d2031b7c9679a66f20090cb','2e10177e5a5e1052044fe692054ec77f4c8816cd4e9c4f56b84f28e1e4c590da'),
79:(12,'a14d428d1d4af643f14a1849b2844adf89d5cf1adff5d35100676153e85646e1','25c175269eba06309584f9142ed62673f6222c7868cebea4ee46a06fe850d6f9'),
80:(12,'16c4901ae091f535af4119ee79c2db7b115cdff7779db2072093886193baba33','f3a03a3ea13970d9f8ab18c3e7613938d1557593b0b082f8126c30f67a1db28f')}
BIND=ROOT/'s82-bound.json'
LOCK=ROOT/'s84-lock.json'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def path(i,name):
    return ROOT/f's{i}-{name}'


def local(i):
    return ROOT/f's82-local{i}.npz'


def signed(i):
    n,h,b=PINS[i]
    assert sha(path(i,'locked.json'))==h and sha(path(i,'ledger.json'))==b
    ref=json.loads(path(i,'locked.json').read_text())
    assert sha(path(i,'seal.json'))==ref['seal'] and sha(path(i,'predictions.npz'))==ref['predictions']
    assert json.loads(path(i,'ledger.json').read_text())['lock']==h
    return n*48



FILES=('s84-plan.md','s84_lock.py','s84_score.py','s84_verify.py','s84_examples.py','s76_source.py',
       's78_source.py','s79_source.py','s80_source.py','s59_source.py')


def marginfile(i):
    return ROOT/f's84-margin{i}.npz'


def check_inputs():
    assert sha(BIND)=='c30e4dd6f1ad9fecd64764617d97b7d53a36945d7ca8c24ee06150605bcfa81e'
    assert sha(ROOT/'s82-ledger.json')=='1d2c6a04b38315382ec8fe9cb2393afafc469e919015c83612a029d7995c4f40'
    old=json.loads(BIND.read_text())['panel']
    for i in PINS:
        assert signed(i)==old[str(i)]['groups']
        assert old[str(i)]['answers']==sha(local(i))


def manifest():
    return dict(bound=sha(BIND),prior=sha(ROOT/'s82-ledger.json'),files={n:sha(ROOT/n) for n in FILES},
                decisions={marginfile(i).name:sha(marginfile(i)) for i in PINS})


def verify_lock():
    check_inputs()
    assert manifest()==json.loads(LOCK.read_text())


@lru_cache(None)
def triples(n):
    return np.array(list(itertools.combinations(range(n),3)),np.int32).reshape(-1,3)


def margins(g):
    n=len(g)
    assert n<128 and g.shape==(n,n) and np.isfinite(g).all()
    t=triples(n)
    i,j=t[:,[1,0,0]],t[:,[2,2,1]]
    d=g[i,i]+g[j,j]-g[i,j]-g[j,i]
    assert np.all(d>=-1e-10)
    order=np.argsort(d,axis=1)
    y=np.take_along_axis(d,order,axis=1)
    gap=y[:,2]-y[:,1]
    ok=gap>1e-10
    x=np.where(ok,t[np.arange(len(t)),order[:,2]],-1)
    ratio=np.divide(gap,y[:,2],out=np.zeros(len(t)),where=ok)
    assert np.all(ratio>=0) and np.all(ratio<1.000001)
    return x.astype(np.int8),np.rint(ratio*1e6).astype(np.int32)


def output(i):
    with np.load(path(i,'predictions.npz'),allow_pickle=False) as z:
        g,p,groups=z['g'],z['ptr'],z['groups']
    with np.load(local(i),allow_pickle=False) as z:
        r,v=z['ptr'],z['values']
    n=PINS[i][0]*48
    assert groups.shape==(n,3,4) and np.array_equal(np.sort(groups.ravel()),np.arange(n*12))
    for a,b in [(p,g),(r,v)]:
        assert a[0]==0 and len(a)==n*14+1 and a[-1]==len(b) and np.all(np.diff(a)>=0)
    counts=[]
    scores=[]
    for h in range(1,len(p)-1,2):
        b,e=p[h:h+2]
        m=int(np.sqrt(e-b))
        x,q=margins(g[b:e].reshape(m,m))
        assert np.array_equal(x,v[r[h]:r[h+1]])
        scores.append(q)
        counts.append(m)
    return dict(n=np.asarray(counts),margin=np.concatenate(scores),
                ptr=np.r_[0,np.cumsum([len(q) for q in scores])])


def main(check):
    start=time.process_time()
    if check:
        verify_lock()
    else:
        check_inputs()
        assert not LOCK.exists() and not any(marginfile(i).exists() for i in PINS)
    count=0
    for i in PINS:
        z=output(i)
        count+=len(z['n'])
        if check:
            with np.load(marginfile(i),allow_pickle=False) as q:
                assert set(q.files)==set(z) and all(np.array_equal(q[k],v) for k,v in z.items())
        else:
            with marginfile(i).open('xb') as f:
                np.savez_compressed(f,**z)
        print('Panel',i,len(z['n']),'slots',round(time.process_time()-start,3),flush=True)
    assert count==13104
    if not check:
        with LOCK.open('x',encoding='utf8',newline='') as f:
            json.dump(manifest(),f,indent=2)
    verify_lock()
    print('PASS anonymous margins on 13104 V4 slots',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
