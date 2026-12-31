"""Audit S124 with joint hidden-state masses and integer polynomial convolution."""
from pathlib import Path
from math import comb
import time,sys
import numpy as np
from scipy.special import betainc,expit
from scipy.optimize import brentq
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as prev
from s119_verify import fun
from s123_verify import measurement

PRIOR='880f867d33925cdc390223df3180f6b47019cda696dc39a34fdfd06362c6be2f'
N=1024
ARMS='EMFBAU'


def array(name):
    return np.load(P/('s124-'+name+'.npy'),allow_pickle=False)


def records(name):
    return iter(prev.get('s124-'+name+'.csv'))


def sources():
    prev.check_files()
    v=prev.read('s124-ledger.json')
    assert v['prior']==PRIOR==prev.sha('s123-ledger.json')
    assert len(v['outputs'])==9 and len(v['code'])==4
    old=prev.read('s123-ledger.json')
    assert prev.sha('s122-ledger.json')==old['prior']
    assert prev.sha('s122-lock.json')==prev.read('s122-ledger.json')['lock']
    assert prev.sha('s121-ledger.json')==prev.read('s122-lock.json')['previous']
    assert prev.sha('s121-lock.json')==prev.read('s121-ledger.json')['lock']
    assert prev.sha('s121-ranks.npy')==prev.read('s121-lock.json')['ranks']
    for files in [v['code'],v['outputs'],old['code'],old['outputs'],prev.read('s122-lock.json')['files'],
                  prev.read('s122-ledger.json')['outputs']]:
        assert all(prev.sha(k)==d for k,d in files.items())
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        x,ans=measurement(p)
    y=x[:,3].ravel()
    bins=np.digitize(abs(y),[125,250,1000],right=True)
    groups=[np.where(bins==b)[0] for b in range(4)]
    rows=records('rates')
    probs=[]
    for a in ['all','U']:
        rates=[]
        for limit,ix in zip([125,250,1000,5000],groups):
            w=ans[a][:,3].ravel()[ix]
            neg,zero,pos=map(int,np.bincount(w.astype(int)+1,minlength=3))
            e=zero/len(ix)
            h=min(neg/(neg+pos),.5)
            prev.verify(next(rows),source=a,hi_us=limit,total=len(ix),correct=pos,wrong=neg,
                        missing=zero,erase=e,flip=h)
            rates.append([e,h])
        probs.append(rates)
    assert next(rows,None) is None
    return y,ans['all'][:,3].ravel(),groups,np.array(probs)


def permutations(y,v,groups):
    g=np.random.Generator(np.random.PCG64([261231124,2000]))
    table=array('stat')
    assert table.shape==(8192,6)
    idx=np.arange(len(y))
    ix=np.flatnonzero(idx%30<29)
    for k,line in enumerate(table):
        if k:
            for q in groups:
                idx[q]=q[g.permutation(len(q))]
        changed=v[idx]
        stats=[]
        for cat in [0,-1]:
            ok=changed==cat
            stats.extend([np.dot(ok[ix].astype(int),ok[ix+1]),np.count_nonzero(ok[y>0]),
                          np.count_nonzero(ok[np.abs(y)>3000])])
        assert np.array_equal(np.array(stats).reshape(2,3).T.ravel(),line)
    alarms=[]
    rows=records('checks')
    labels=['missing_pair','wrong_pair','missing_positive','wrong_positive','missing_outer_high','wrong_outer_high']
    for i,col in enumerate(table.T):
        sorted_values=sorted(col)
        top=8192-sorted_values.index(col[0])
        bottom=8192-sorted_values[::-1].index(col[0])
        n=top if i<2 else min(8192,2*min(top,bottom))
        alarms.append(bool(600*n<=8192))
        prev.verify(next(rows),stat=labels[i],observed=int(col[0]),mean=sum(map(int,col[1:]))/8191,
                    upper=top,lower=bottom,p=n/8192,reject=int(alarms[-1]))
    assert next(rows,None) is None
    return any(alarms)


def direct(obs,smooth):
    # Unnormalized joint masses for each hidden sign, in units of iid likelihood.
    x=np.ascontiguousarray(np.moveaxis(obs,-1,0))
    a=.5*(1+x[0])
    b=.5*(1-x[0])
    adjacent=np.ones_like(a[3])
    for j in range(1,len(x)):
        p=smooth[:,j-1]
        a,b=((1-p)*a+p*b)*(1+x[j]),(p*a+(1-p)*b)*(1-x[j])
        early=.5*(1+x[j-1,3])
        plus=(1-p)*early+p*(1-early)
        adjacent*=plus*(1+x[j,3])+(1-plus)*(1-x[j,3])
    assert np.min(a+b)>0 and np.min(adjacent)>0
    return np.log(np.stack([*(a+b)[:4],adjacent,(a+b)[4]]))


def simulate(first,cal):
    def stream(k):
        return np.vstack([np.random.Generator(np.random.PCG64([261231124,i,k])).random(1440).reshape(-1,30)
                          for i in range(first,first+16)])
    m=stream(0)
    g=np.full((len(m),29),.9)
    s=.5+.4*fun(m[:,:-1])*fun(m[:,1:])
    z=np.digitize(m*5000,[125,250,1000],right=True)
    e,h=cal[0][z].transpose(2,0,1)
    u,d=cal[1][z].transpose(2,0,1)
    sets=[]
    for j,t in enumerate([g,s,np.full_like(g,.5),s]):
        coin=stream(j+1)
        flips=coin[:,1:]<t
        initial=np.where(coin[:,0]<.5,-1,1)
        a=np.column_stack((initial,initial[:,None]*(-1)**np.cumsum(flips,axis=1)))
        miss=stream(j+5)
        noise=stream(j+9)
        v=np.where(noise<h,-a,a)
        sets.append([a,np.where(miss<e,0,a),v*(1-2*h),np.where(miss<e,0,v)*(1-2*h),
                     np.where(miss<u,0,np.where(noise<d,-a,a))*(1-2*d)])
    obs=np.swapaxes(np.array(sets),0,1)
    pos=direct(obs,g)
    ratio=pos-direct(obs,s)
    dif=np.stack([ratio[:,0]-ratio[:,1],pos[:,0]-pos[:,2],ratio[:,1]-ratio[:,3]],axis=-1)
    return dif.reshape(6,16,48,3).transpose(1,0,3,2)


def convolution(q):
    # (1 + t^w) for each absolute weight w. Each coefficient fits in 49 bits.
    poly=1
    limit=0
    for w in q:
        poly+=poly<<(49*abs(w))
        limit+=max(-w,0)
    return (poly&((1<<(49*(limit+1)))-1))%((1<<49)-1)


def compare(cal):
    tails=array('tails')
    dif=array('dif')
    assert dif.shape==(N,6,3,48) and tails.shape==dif.shape[:-1]
    assert np.isfinite(dif).all() and tails.dtype.kind=='i'
    worst=0.
    for i in range(0,N,16):
        dx=simulate(i,cal)
        worst=max(worst,float(np.max(abs(dx-dif[i:i+16]))))
        assert worst<=1e-8
        quant=np.sign(dx)*np.floor(32*expit(abs(dx))-15.5)
        assert np.array_equal(quant,np.sign(dif[i:i+16])*np.floor(16*np.tanh(abs(dif[i:i+16])/2)+.5))
        for a,b in zip(quant.reshape(-1,48).astype(int).tolist(),tails[i:i+16].ravel()):
            assert convolution(a)==b
    assert np.all(direct(np.zeros((5,4,2,30)),np.full((2,29),.9))==0)
    return tails*40<=(1<<48),worst


def decisions(hit,reject):
    it=records('power')
    ns=records('null')
    alarms=[]
    target={}
    def upper(n,p):
        return betainc(n,N+1-n,p) if n else 1.
    for i,a in enumerate(ARMS):
        first,second,null=hit[:,i].T
        for name,yes in zip(['GS','GI','joint','SS'],[first,second,first&second,null]):
            n=int(np.count_nonzero(yes))
            left=brentq(lambda x:upper(n,x)-1/4800,0.,1.) if n else 0.
            right=brentq(lambda x:upper(n+1,x)-(1-1/4800),0.,1.) if n<N else 1.
            prev.verify(next(it),method=a,target=name,success=n,repeats=N,rate=n/N,low=left,high=right)
            if name=='joint':
                target[a]=left>=.8
            if name=='SS':
                p=upper(n,.025)
                alarms.append(bool(p<1/600))
                prev.verify(next(ns),method=a,rejections=n,p=p,alarm=int(alarms[-1]))
    assert next(ns,None) is next(it,None) is None
    rows=records('contrast')
    for i,j in [(1,3),(2,3),(1,2),(3,4)]:
        delta=hit[:,i,0].astype(int)-hit[:,j,0]
        loss,equal,win=map(int,np.bincount(delta+1,minlength=3))
        r=N-equal
        num=min(2**r,2*sum(comb(r,k) for k in range(min(loss,win)+1)))
        prev.verify(next(rows),first=ARMS[i],second=ARMS[j],gain=win,loss=loss,change=sum(delta)/N,
                    p=num/2**r,reject=int(400*num<=2**r))
    assert next(rows,None) is None
    controls=target['E'] and not any(alarms)
    assert prev.read('s124-gates.json')==dict(archive_rejected=reject,blind_zero=True,
        controls=controls,adequate={k:controls and v for k,v in target.items()},
        wham_power_claim=False,unit_claim=False)


def main():
    tic=time.process_time()
    y,v,groups,cal=sources()
    reject=permutations(y,v,groups)
    hit,worst=compare(cal)
    decisions(hit,reject)
    assert prev.MAXERR<=1e-8
    print('PASS S124 hidden-state verification, all permutations and exact counts. Worst',
          max(worst,prev.MAXERR),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main()
