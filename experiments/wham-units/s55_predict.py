"""S55 blind rule. Only one anonymous projected track and its clock enter detect."""
from pathlib import Path
import json,time,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
BANK=ROOT/'s55-bank.npz'
SEAL=ROOT/'s55-seal.json'
PROP=ROOT/'s55-predictions.json'
LOCK=ROOT/'s55-locked.json'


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


def ordered(times,base):
    k=0
    power=rho=0.
    if base['period']:
        n=base['n']
        start=base['phase']+np.arange(n)*2
        r=(times[start+1]-times[start])/(times[start+2]-times[start])
        pos=r>=.5
        if min(pos.sum(),(~pos).sum())>=4:
            s=2.*pos-1
            grid=np.arange(1,(n-1)//2+1)
            coef=np.fft.rfft(s)
            p=2.*abs(coef[grid])**2/n**2
            best=int(np.flatnonzero(p>=p.max()-1.e-12)[0])
            k=int(grid[best])
            power=float(p[best])
            z=np.real(coef[k]*np.exp((2j*np.pi*k/n)*np.arange(n)))
            for use in (pos,~pos):
                r[use]-=r[use].mean()
                z[use]-=z[use].mean()
            scale=np.linalg.norm(r),np.linalg.norm(z)
            if min(scale)>=1e-10:
                rho=float((r@z)/(scale[0]*scale[1]))
    score=rho if power>=.55 else 0.
    return dict(k=k,power=power,rho=rho,score=score,
                signcall=int(base['call'] and power<.55),
                guardcall=int(base['call'] and score<.50))


def timing(times):
    base=classify(times)
    return dict(**base,**ordered(times,base))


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
    return dict(peaks=chosen,**timing(t[chosen]))


def toy():
    r=np.array([[130,270],[270,130]]*7)
    times=np.r_[0,np.cumsum(r)]
    q=classify(times)
    # Strict alternation also gives regularity in some offset patterns.
    assert q['call']==1 and q['phase']==0 and q['labels']==[0,1]*7
    assert classify(np.r_[-155,times])['phase']==1
    assert classify(np.arange(31))['call']==0 and classify([])['n']==0
    t=np.arange(459,dtype=np.int64)*24768000
    x=np.zeros(459)
    x[[4,6,7]]=4.
    assert detect(x,t)['peaks']==[4,7]
    z=np.cos(2*np.pi*3*np.arange(14)/14)
    def run(r):
        j=np.arange(15)*16000
        return timing(np.sort(np.r_[j,j[:14]+np.rint(16000*r).astype(int)]))
    x=run(.5+.15*np.sign(z))
    assert x['k']==3 and x['power']>.55 and x['guardcall']==1 and not x['signcall']
    q=run(.5+.11*np.sign(z)+.06*z)
    assert q['k']==3 and q['power']>.55 and q['score']>.50 and q['call'] and not q['guardcall']
    print('PASS equal sign order, contrasting within-class associations, offsets and suppression')


def main():
    start=time.process_time()
    check=sys.argv[1:]==['--check']
    assert check or not (PROP.exists() or LOCK.exists())
    pin=json.loads(SEAL.read_text())
    assert sha(BANK)==pin['bank']
    assert hashlib.sha256(Path(__file__).read_text('utf8').encode()).hexdigest()==pin['scripts']['s55_predict.py']
    with np.load(BANK,allow_pickle=False) as data:
        assert set(data.files)=={'tracks','ticks'}
        x,t=data['tracks'],data['ticks']
    assert x.shape==(768,2,459) and t.shape==(768,459)
    rows=[dict(row=i,arm=name,**detect(x[i,j],t[i]))
          for i in range(768) for j,name in enumerate(('H','A'))]
    assert len(rows)==1536
    if check:
        lock=json.loads(LOCK.read_text())
        assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
        assert rows==json.loads(PROP.read_text())
        print('PASS exact blind replay of 1536 predictions')
        return
    with PROP.open('x') as f:
        json.dump(rows,f,separators=(',',':'),allow_nan=False)
    with LOCK.open('x') as f:
        json.dump(dict(seal=sha(SEAL),predictions=sha(PROP),cpu=time.process_time()-start),f,indent=2)
    print('Locked 1536 blind predictions',sha(LOCK))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
    else:
        main()
