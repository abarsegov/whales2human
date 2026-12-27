"""S58 blind rule. Only one anonymous projected track and its clock enter detect."""
from pathlib import Path
import json,time,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
BANK=ROOT/'s58-bank.npz'
SEAL=ROOT/'s58-seal.json'
PROP=ROOT/'s58-predictions.json'
LOCK=ROOT/'s58-locked.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


STEP=24576000


def vertex(x,i):
    if i==0 or i==len(x)-1:
        return 0
    left,center,right=map(float,x[i-1:i+2])
    scale=2*center-left-right
    if center<max(left,right) or scale<=0.:
        return 0
    d=.5*(right-left)/scale
    assert abs(d)<=.500000001
    return round(d*STEP)


def detect(x,t):
    assert x.shape==t.shape==(459,) and np.isfinite(x).all() and np.all(np.diff(t)==STEP)
    score=x-x.mean()+1.
    allowed=score>=2.
    chosen=[]
    while allowed.any():
        i=int(np.argmax(np.where(allowed,score,-np.inf)))
        chosen.append(i)
        allowed&=abs(t-t[i])>800*88200
    chosen.sort()
    fine=[int(t[j])+vertex(x,j) for j in chosen]
    assert all(a<b for a,b in zip(fine,fine[1:]))
    return dict(peaks=chosen,fine=fine)


def toy():
    t=np.arange(459,dtype=np.int64)*STEP
    x=np.zeros(459)
    x[[4,6,7]]=4.
    assert detect(x,t)['peaks']==[4,7]
    assert vertex(x,0)==vertex(x,458)==vertex([0,1,2],1)==0
    assert vertex([0,3,2],1)==STEP//4
    assert vertex([2,3,0],1)==-STEP//4
    assert vertex([2,3,3],1)==STEP//2
    print('PASS sub-frame timing and peak selection')


def main():
    start=time.process_time()
    check=sys.argv[1:]==['--check']
    assert check or not (PROP.exists() or LOCK.exists())
    pin=json.loads(SEAL.read_text())
    assert sha(BANK)==pin['bank']
    assert hashlib.sha256(Path(__file__).read_text('utf8').encode()).hexdigest()==pin['scripts']['s58_predict.py']
    with np.load(BANK,allow_pickle=False) as data:
        assert set(data.files)=={'tracks','ticks'}
        x,t=data['tracks'],data['ticks']
    assert x.shape==(480,2,459) and t.shape==(480,459)
    rows=[dict(row=i,arm=name,**detect(x[i,j],t[i]))
          for i in range(480) for j,name in enumerate(('H','A'))]
    assert len(rows)==960
    if check:
        lock=json.loads(LOCK.read_text())
        assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
        assert rows==json.loads(PROP.read_text())
        print('PASS exact blind replay of 960 predictions')
        return
    with PROP.open('x') as f:
        json.dump(rows,f,separators=(',',':'),allow_nan=False)
    with LOCK.open('x') as f:
        json.dump(dict(seal=sha(SEAL),predictions=sha(PROP),cpu=time.process_time()-start),f,indent=2)
    print('Locked 960 blind predictions',sha(LOCK))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
    else:
        main()
