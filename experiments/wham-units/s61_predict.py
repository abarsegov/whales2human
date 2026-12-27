"""S61. Blind principal coordinates and decisions from anonymous Gram matrices."""
import sys,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s61_source import sha,code,ARMS,DEN
from s61_features import hidden
from s61_audit import audit_axis
BANK=ROOT/'s61-bank.npz'
SEAL=ROOT/'s61-seal.json'
PRED=ROOT/'s61-predictions.json'
LOCK=ROOT/'s61-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(672,459)
    for k in ('times','H','D','native','B'):
        p=data[k+'_ptr']
        assert p.shape==(673,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    return data


def part(data,name,row):
    a,b=data[name+'_ptr'][row:row+2]
    return data[name][a:b]


def vectors(data,row):
    t=part(data,'times',row)
    assert hidden(data['tracks'][row],data['ticks'][row])==t.tolist()
    bt=part(data,'native',row)
    b=part(data,'B',row)
    assert len(bt)==len(b)
    n=len(t)
    g=np.diff(t)/DEN
    prev=np.r_[g[0],g] if len(g) else np.zeros(n)
    return dict(H=(t,part(data,'H',row).reshape(n,n)),D=(t,part(data,'D',row).reshape(n,n)),
                B=(bt,np.outer(b,b)),T=(t,np.outer(prev,prev)))


def center(g):
    if not len(g):
        return g.copy()
    m=g.mean(axis=1)
    a=g-m[:,None]-m[None,:]+m.mean()
    return (a+a.T)/2


def axis(g):
    a=np.zeros(len(g))
    if len(g)>=10:
        e,u=np.linalg.eigh(center(g))
        if e[-1]>1.e-16:
            a=u[:,-1]*np.sqrt(e[-1])
            if a[np.argmax(abs(a))]<0:
                a*=-1
    assert audit_axis(g,a)
    return a


def decide(a):
    n=len(a)
    if n<10 or np.ptp(a)<=1.e-10:
        return 0,[]
    ranking=sorted(range(n),key=lambda i:a[i])
    v=a[ranking]
    j=max(range(1,n),key=lambda i:v[i]-v[i-1])
    labels=np.ones(n,np.int64)
    labels[ranking[:j]]=-1
    ss=np.sum((v-v.mean())**2)
    between=j*(n-j)/n*(v[:j].mean()-v[j:].mean())**2
    call=int(4*min(j,n-j)>=n and 4*(v[j]-v[j-1])>=v[-1]-v[0] and 4*between>=3*ss)
    return call,labels.tolist()


def infer(row,arm,t,g):
    assert np.all(np.diff(t)>0) and len(t)==len(g)
    a=axis(g)
    call,labels=decide(a)
    return dict(row=row,arm=arm,times=t.tolist(),axis=a.tolist(),call=call,labels=labels)


def main(check):
    start=time.process_time()
    data=load()
    predictions=[]
    for i in range(672):
        vec=vectors(data,i)
        for name in ARMS:
            predictions.append(infer(i,name,*vec[name]))
    assert len(predictions)==2688
    if check:
        assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
        before=json.loads(PRED.read_text())
        assert len(before)==len(predictions)
        for x,y in zip(before,predictions):
            np.testing.assert_allclose(x.pop('axis'),y.pop('axis'),rtol=1e-7,atol=1e-9)
            assert x==y
    else:
        with PRED.open('x') as f:
            json.dump(predictions,f,separators=(',',':'),allow_nan=False)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PRED)),f,indent=2)
    print('PASS 2688 anonymous decisions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
