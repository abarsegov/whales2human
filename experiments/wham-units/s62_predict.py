"""S62. Blind S61 features, original decision and the within-sign rank check."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s62_source import sha,code,ARMS,DEN
from s61_predict import vectors,infer
from s62_order_check import order as independent,veto as check_veto

BANK=ROOT/'s62-bank.npz'
SEAL=ROOT/'s62-seal.json'
PRED=ROOT/'s62-predictions.json'
LOCK=ROOT/'s62-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(864,459)
    for k in ('times','H','D','native','B'):
        p=data[k+'_ptr']
        assert p.shape==(865,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    return data


def order(a):
    a=np.asarray(a,float)
    if len(a)<10 or np.ptp(a)<=1e-10:
        return 0,0
    sign=a>=0
    change=sign[1:]!=sign[:-1]
    edge=np.r_[False,change]|np.r_[change,False]
    num=den=0
    for k in (False,True):
        small=np.abs(a[(sign==k)&edge])
        large=np.abs(a[(sign==k)&~edge])
        if 4*(len(small)+len(large))<len(a) or min(len(small),len(large))<2:
            return 0,0
        num+=2*int(np.sum(small[:,None]<large))+int(np.sum(small[:,None]==large))
        den+=2*len(small)*len(large)
    return num,den


def evaluate(a):
    value=order(a)
    assert value==independent(a)
    return value


def restrict(p):
    num,den=evaluate(p['axis'])
    veto=int(den>0 and 4*num>=3*den)
    assert check_veto(num,den)==veto
    p.update(num=num,den=den,veto=veto,kept=p['call']*(1-veto))
    return p


def main(check):
    start=time.process_time()
    data=load()
    predictions=[]
    for i in range(864):
        vec=vectors(data,i)
        for name in ARMS:
            predictions.append(restrict(infer(i,name,*vec[name])))
    assert len(predictions)==3456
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
    print('PASS 3456 anonymous decisions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
