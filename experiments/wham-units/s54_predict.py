"""S54 blind rule. Only one anonymous projected track and its clock enter detect."""
from pathlib import Path
import json,time,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
BANK=ROOT/'s54-bank.npz'
SEAL=ROOT/'s54-seal.json'
PROP=ROOT/'s54-predictions.json'
LOCK=ROOT/'s54-locked.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify(times):
    gaps=np.diff(np.asarray(times,dtype=np.int64))
    assert np.all(gaps>0)
    candidates=[]
    for h in (0,1):
        pairs=gaps[h:h+(max(0,len(gaps)-h)//2)*2].reshape(-1,2)
        spans=pairs.sum(1).astype(float)
        cv=float(spans.std()/spans.mean()) if len(spans)>=10 else 99.
        candidates.append((cv,len(spans),pairs[:,0]/spans))
    phase=int(candidates[1][0]<candidates[0][0])
    cv,n,r=candidates[phase]
    alt=candidates[1-phase][0]
    result=dict(phase=phase,n=n,cv=cv,alt=alt,gap=0.,span=0.,split=0,
                period=0,call=0,labels=[])
    if n>=10:
        order=np.argsort(r,kind='stable')
        values=r[order]
        delta=np.diff(values)
        split=int(np.argmax(delta))+1
        gap=float(delta[split-1])
        span=float(values[-1]-values[0])
        period=int(cv<=.08 and alt<99 and alt-cv>=.04)
        call=int(period and gap>=.12 and gap>=.45*span and min(split,n-split)>=4)
        labels=np.zeros(n,int)
        labels[order[split:]]=1
        result.update(gap=gap,span=span,split=split,period=period,call=call,labels=labels.tolist())
    return result


def detect(x,t):
    assert x.shape==t.shape==(459,) and np.isfinite(x).all() and np.all(np.diff(t)>0)
    score=x-x.mean()+1.
    allowed=score>=2.
    chosen=[]
    while allowed.any():
        i=int(np.argmax(np.where(allowed,score,-np.inf)))
        chosen.append(i)
        allowed&=abs(t-t[i])>800*88200
    chosen.sort()
    return dict(peaks=chosen,**classify(t[chosen]))


def toy():
    r=np.array([[130,270],[270,130]]*7)
    times=np.r_[0,np.cumsum(r)]
    q=classify(times)
    # Strict alternation also gives regularity in some offset patterns.
    assert q['call']==1 and q['phase']==0 and q['labels']==[0,1]*7
    assert classify(np.r_[-155,times])['phase']==1
    assert classify(np.arange(31))['call']==0 and classify([])['n']==0
    t=np.arange(459,dtype=np.int64)*24576000
    x=np.zeros(459)
    x[[4,6,7]]=4.
    assert detect(x,t)['peaks']==[4,7]
    print('PASS two offsets, threshold, ties and suppression')


def main():
    start=time.process_time()
    check=sys.argv[1:]==['--check']
    assert check or not (PROP.exists() or LOCK.exists())
    pin=json.loads(SEAL.read_text())
    assert sha(BANK)==pin['bank']
    assert hashlib.sha256(Path(__file__).read_text('utf8').encode()).hexdigest()==pin['scripts']['s54_predict.py']
    with np.load(BANK,allow_pickle=False) as data:
        assert set(data.files)=={'tracks','ticks'}
        x,t=data['tracks'],data['ticks']
    assert x.shape==(576,2,459) and t.shape==(576,459)
    rows=[dict(row=i,arm=name,**detect(x[i,j],t[i]))
          for i in range(576) for j,name in enumerate(('H','A'))]
    assert len(rows)==1152
    if check:
        lock=json.loads(LOCK.read_text())
        assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
        assert rows==json.loads(PROP.read_text())
        print('PASS exact blind replay of 1152 predictions')
        return
    with PROP.open('x') as f:
        json.dump(rows,f,separators=(',',':'),allow_nan=False)
    with LOCK.open('x') as f:
        json.dump(dict(seal=sha(SEAL),predictions=sha(PROP),cpu=time.process_time()-start),f,indent=2)
    print('Locked 1152 blind predictions',sha(LOCK))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
    else:
        main()
