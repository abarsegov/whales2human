"""Independent S115 replay with scalar inversion, counted ranks and full pair matrices."""
from pathlib import Path
import sys,time,math,statistics as st
from collections import defaultdict
import numpy as np
from scipy.special import erfc
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
import s114_verify as ref


def check(x,proxy,table=None,name=None):
    result,group=ref.audit(x)
    # Twice the absolute deviation of the midrank from the median rank.
    less=(proxy[:,:,None]>proxy[:,None,:]).sum(2)
    more=(proxy[:,:,None]<proxy[:,None,:]).sum(2)
    folded=abs(less-more)
    sign=np.sign(x[:,:,None]-x[:,None,:])
    vote=sign*np.sign(folded[:,:,None]-folded[:,None,:])
    # The diagonal contributes nothing. Use both ordered copies of each pair.
    allv=vote.sum((1,2))/870
    agree=group[:,:,None]==group[:,None,:]
    size=(agree.sum((1,2))-30)//2
    num=(vote[24:]*agree[:,:,:,::-1]).sum((1,2))
    den=size[:,::-1]
    vals=num/(2*den)
    if table is not None:
        for d in range(12):
            cut=slice(2*d,2*d+2)
            old.verify(next(table),arm=name,draw=12+d,A=allv[24:][cut].mean(),W=vals[cut].mean(),
                       n=int(den[cut].sum()),minimum=int(den[cut].min()))
    return dict(train=allv[:24].mean(),A=allv[24:].mean(),W=vals.mean(),n=int(den.sum()),
                minimum=int(den.min()),recurrence=result['recurrence'],valleys=result['valleys'])


def simulate(i):
    def rng(k):
        return np.random.Generator(np.random.PCG64((261231115,i,k)))
    u=rng(0).uniform(size=1440).reshape(48,30)
    z,w,c,d,g,v=[rng(k).standard_normal(1440).reshape(48,30) for k in (1,2,3,4,5,7)]
    signs=np.sign(rng(6).uniform(-1.,1.,size=u.shape))
    assert np.all(signs!=0)
    h=np.digitize(u,[1/3,2/3])-1
    def repeat(p):
        return np.dstack((p,p))
    def normalized(r):
        return (r-r.mean(1,keepdims=True))/r.std(axis=1,keepdims=True)
    def make(b,jitter=True):
        s=b+.108*w+(.144*z if jitter else 0.)
        return normalized(np.dstack((s+c/10,s+d/10)))
    p=make(h)
    q=make(ref.quantile(u),False)
    y=repeat(signs*(u+v/20))
    yield 'P',p,y
    yield 'Q',q,y
    if i<128:
        return
    yield 'J',make((np.tanh(36*u-12)+np.tanh(36*u-24))/2),y
    yield 'L',make(math.sqrt(2)*(2*u-1)),y
    yield 'G',make(math.sqrt(2/3)*g),y
    yield 'N',normalized(np.dstack((c,d))),y
    noisier=repeat(signs*(u+v/5))
    yield 'P20',p,noisier
    yield 'Q20',q,noisier
    inp=h+.144*z
    new=sum(erfc((mu-inp)/(.144*math.sqrt(2))) for mu in (-1,0,1))/6
    yield 'C',p,repeat(signs*(new+v/20))
    yield 'O',p,np.concatenate([y[:,-1:],y[:,:-1]],axis=1)


def calibrate():
    lock=old.read('s115-lock.json')
    assert lock['prior']==old.sha('s114-ledger.json')
    assert len(lock['code'])==4 and all(old.sha(k)==v for k,v in lock['code'].items())
    assert lock['rows']==old.sha('s115-calibration.csv')
    cal=iter(old.get('s115-calibration.csv'))
    a=defaultdict(list)
    for i in range(128):
        for name,x,y in simulate(i):
            r=check(x,y)
            old.verify(next(cal),panel=i,arm=name,**r)
            a[name].append(abs(r['W']))
    assert next(cal,None) is None
    p,q=st.median(a['P']),st.median(a['Q'])
    threshold=st.mean([p,q])
    assert p<threshold<q
    assert all(abs(value-lock[key])<1.e-10 for key,value in [('mP',p),('mQ',q),('threshold',threshold)])
    return threshold


def evaluate(x,y,t,table=None,name=None):
    r=check(x,y,table,name)
    accept=abs(r['W'])<=t
    a,b=r['train'],r['A']
    good=(a>=.25 and b>=.25) or (a<=-.25 and b<=-.25)
    screen=accept and good and r['valleys'] and r['recurrence']
    r.update(voteP=int(accept),linked=int(good),screen=int(screen))
    return r


def archive(t):
    rows=iter(old.get('s115-observed.csv'))
    draws=iter(old.get('s115-draws.csv'))
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        _,paths=old.verify_paths(p)
        panels={a:p[a][paths[:,3]].swapaxes(1,2) for a in 'HBDUT'}
        for name in ['H','B','D','T','Hshift']:
            y=panels['U']
            if name=='Hshift':
                y=np.concatenate([y[:,-1:],y[:,:-1]],axis=1)
            old.verify(next(rows),arm=name,**evaluate(panels[name[0]],y,t,draws,name))
    assert next(rows,None) is None and next(draws,None) is None


def intervals(n):
    z=1.959963984540054
    a,b,c=256*(256+z*z),-256*(2*n+z*z),n*n
    root=math.sqrt(max(0.,b*b-4*a*c))
    return (-b-root)/(2*a),(-b+root)/(2*a)


def summaries(store):
    summaries=iter(old.get('s115-summary.csv'))
    decisions={}
    for key,rows in store.items():
        assert len(rows)==256
        w=[r['W'] for r in rows]
        low,med,hi=st.quantiles(map(abs,w),n=4,method='inclusive')
        r=dict(arm=key,median_A=st.median(a['A'] for a in rows),median_W=st.median(w),
               abs_lo=low,abs_mid=med,abs_hi=hi,min_pairs=min(a['minimum'] for a in rows))
        for label in ['voteP','linked','screen']:
            count=sum(k[label] for k in rows)
            r[label]=count
            r[label+'_rate']=count/256
            r[label+'_lo'],r[label+'_hi']=intervals(count)
        old.verify(next(summaries),**r)
        decisions[key]=r
    assert next(summaries,None) is None
    def pair(tag):
        return decisions['P'+tag]['voteP']>=231 and decisions['Q'+tag]['voteP']<=25
    yes=decisions['P']['screen']>=205 and max(decisions[s]['screen'] for s in 'QJLGNO')<=12
    assert old.read('s115-gates.json')==dict(pair=pair(''),high_noise=pair('20'),screen=yes,
               shared_proxy_veto=True,unit_claim=False,earlier_stops=True)


def main():
    tic=time.process_time()
    old.check_files()
    prior=old.read('s114-ledger.json')
    assert prior['lock']==old.sha('s112-lock.json')
    for name,value in prior['code'].items():
        assert old.sha(name)==value
    ledger=old.read('s115-ledger.json')
    assert ledger['lock']==old.sha('s115-lock.json') and len(ledger['outputs'])==5
    for n,v in ledger['outputs'].items():
        assert old.sha(n)==v
    threshold=calibrate()
    archive(threshold)
    rows=iter(old.get('s115-panels.csv'))
    store=defaultdict(list)
    for i in range(128,384):
        for name,x,y in simulate(i):
            r=evaluate(x,y,threshold)
            old.verify(next(rows),panel=i,arm=name,**r)
            store[name].append(r)
    assert next(rows,None) is None
    summaries(store)
    duration=time.process_time()-tic
    assert old.MAXERR<=1.e-8 and duration<1200
    print('PASS S115 scalar inversion, 256 calibration rows, 2560 evaluation rows, 60 archive draws and gates.',
          'Worst',old.MAXERR,'CPU',round(duration,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
