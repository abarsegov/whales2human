"""S56 blind rule. Only one anonymous projected track and its clock enter detect."""
from pathlib import Path
import json,time,hashlib,sys
import numpy as np
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
BANK=ROOT/'s56-bank.npz'
SEAL=ROOT/'s56-seal.json'
PROP=ROOT/'s56-predictions.json'
LOCK=ROOT/'s56-locked.json'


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


@lru_cache(maxsize=100)
def basis(n):
    # Each entry is an orthonormal basis for one sine/cosine pair.
    k=np.arange(16,8*n,dtype=int)
    rad=(2*np.pi/(16*n))*np.outer(k,np.arange(n))
    design=np.stack((np.cos(rad),np.sin(rad)),axis=2)
    q,_=np.linalg.qr(design,mode='reduced')
    return k,q


def fractional(times,base):
    fk=flat=0
    fp=fr=0.
    if base['period']:
        n=base['n']
        i=base['phase']+np.arange(n)*2
        r=(times[i+1]-times[i])/(times[i+2]-times[i])
        pos=r>=.5
        if min(pos.sum(),(~pos).sum())>=4:
            k,q=basis(n)
            s=2.*pos-1
            coords=np.einsum('knc,n->kc',q,s)
            p=np.sum(coords**2,axis=1)/n
            j=int(np.flatnonzero(p>=p.max()-1.e-12)[0])
            fk=int(k[j])
            fp=float(p[j])
            z=q[j]@coords[j]
            for use in (pos,~pos):
                z[use]-=z[use].mean()
                r[use]-=r[use].mean()
            nr,nz=np.linalg.norm(r),np.linalg.norm(z)
            if min(nr,nz)<1.e-10:
                flat=int(fp>=.55)
            else:
                fr=float((r@z)/(nr*nz))
    fs=fr if fp>=.55 else 0.
    return dict(fk=fk,fp=fp,fr=fr,fs=fs,flat=flat,
                fcall=int(base['call'] and not flat and fs<.50))


def timing(times):
    base=classify(times)
    return dict(**base,**ordered(times,base),**fractional(times,base))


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
    t=np.arange(459,dtype=np.int64)*24864000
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
    y=np.sign(np.sin(3*np.pi/4+np.arange(14)*np.pi/2))
    a=run(.5+.14*y+np.linspace(-.008,.008,14))
    assert a['call'] and a['fk']==56 and a['flat'] and not a['fcall']
    assert abs(a['fp']-1.)<1e-12
    assert q['fcall']==0 and not q['flat']
    print('PASS equal sign order, contrasting within-class associations, offsets and suppression')


def main():
    start=time.process_time()
    check=sys.argv[1:]==['--check']
    assert check or not (PROP.exists() or LOCK.exists())
    pin=json.loads(SEAL.read_text())
    assert sha(BANK)==pin['bank']
    assert hashlib.sha256(Path(__file__).read_text('utf8').encode()).hexdigest()==pin['scripts']['s56_predict.py']
    with np.load(BANK,allow_pickle=False) as data:
        assert set(data.files)=={'tracks','ticks'}
        x,t=data['tracks'],data['ticks']
    assert x.shape==(864,2,459) and t.shape==(864,459)
    rows=[dict(row=i,arm=name,**detect(x[i,j],t[i]))
          for i in range(864) for j,name in enumerate(('H','A'))]
    assert len(rows)==1728
    if check:
        lock=json.loads(LOCK.read_text())
        assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
        assert rows==json.loads(PROP.read_text())
        print('PASS exact blind replay of 1728 predictions')
        return
    with PROP.open('x') as f:
        json.dump(rows,f,separators=(',',':'),allow_nan=False)
    with LOCK.open('x') as f:
        json.dump(dict(seal=sha(SEAL),predictions=sha(PROP),cpu=time.process_time()-start),f,indent=2)
    print('Locked 1728 blind predictions',sha(LOCK))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
    else:
        main()
