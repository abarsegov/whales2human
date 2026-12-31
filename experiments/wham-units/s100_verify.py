"""Independent S100 event-level reconstruction and gate audit without model inputs."""
import math,sys,json,time,csv,hashlib
from pathlib import Path
from collections import Counter
from statistics import median
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
ARMS='HDJKUT'
PANELS='BMWAR'
NAMES='m w shift LB LM LW LA LR contrast fitM fitW fitA fitR'.split()
FLAGS=['translation','interval','transfer','joint','stable']


def sha(n):
    h=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            h.update(block)
    return h.hexdigest()


def doc(n):
    return json.loads((ROOT/('s100-'+n+'.json')).read_bytes())


def table(n):
    with (ROOT/('s100-'+n+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def hashes():
    ledger=doc('ledger')
    pre=doc('preflight')
    lock=doc('lock')
    seal=doc('seal')
    assert sha('s100-lock.json')==ledger['lock']
    assert sha('s100-truth.json')==ledger['truth']==seal['truth']
    assert sha('s100-seal.json')==lock['seal']
    assert sha('s100-preflight.json')==lock['preflight']==seal['preflight']
    assert sha('s100-events.npz')==lock['events']
    assert sha('s100-blind.npz')==lock['predictions']
    assert all(sha(n)==v for n,v in {**pre['scripts'],**lock['old'],**ledger['files']}.items())
    assert len(pre['pairs'])==576 and len(pre['layouts'])==288
    assert all(len(set(v))==576 for v in zip(*pre['pairs']))
    assert sha('s99-ledger.json')=='013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'
    assert sha('s99-blind.npz')=='d579f489ecbba83eef9f278aab740d9c9ac3e41c34a467aaa405f6c31dc14197'
    assert sha('s99-lock.json')=='36c513d567acda1339768618babbadb0282340f2f7f823acc41560db03ae0ebb'


def targets(d,r):
    def stream(k):
        return np.random.Generator(np.random.PCG64([261231100,d,100*r+k]))
    g=stream(3)
    start=int(g.integers(35000,36501))
    raw=[int(t) for t in g.integers(2850,3251,29)]
    gen=stream(8)
    base=gen.integers(3033,3098,15)
    directions=gen.integers(2,size=14)
    order=gen.permutation(29)
    def times(seq):
        p=[start]
        for step in seq:
            p.append(p[-1]+int(step))
        return p
    def altered(n,h):
        steps=[]
        for i,value in enumerate(base[:-1]):
            q=(h if not directions[i] else -h) if i<n else 0
            steps.extend([value+q,value-q])
        steps.append(base[-1])
        v=[int(steps[i]) for i in order]
        assert min(v)>2304
        return v
    a,b=altered(12,139),altered(3,278)
    assert sum(a)==sum(b) and sum(v*v for v in a)==sum(v*v for v in b)
    old=times(raw)
    pts=[[i+offset for i in old] for offset in (0,139,279)]+[times(a),times(b)]
    return dict(samples=pts,delays=(stream(7).random(30)*10-5).tolist())


def centered(x):
    return x-np.sum(x/len(x),axis=0)


def unit(x):
    a=centered(x)
    f=math.sqrt(np.sum(a*a))
    if not f:
        return None
    return a/f


def lag(x):
    v=centered(np.array(x))
    num=sum(float(i)*float(j) for i,j in zip(v,v[1:]))
    den=sum(v**2)-.5*(v[0]**2+v[-1]**2)
    return -num/den if den>0 else None


def corr(x,y):
    a,b=unit(x),unit(y)
    return None if a is None or b is None else float(np.sum(a*b))


def regress(x,t):
    # Phase computed from integer remainders. Closed form normal equations.
    def design(tick):
        theta=[math.tau*((int(p)*147)%40960)/40960 for p in tick]
        return centered(np.cos(theta)),centered(np.sin(theta))
    a,b=design(t[0])
    aa,ab,bb=sum(a*a),sum(a*b),sum(b*b)
    y=centered(x[0])
    det=aa*bb-ab*ab
    if abs(det)<1e-12:
        return None
    p=(bb*sum(a*y)-ab*sum(b*y))/det
    q=(aa*sum(b*y)-ab*sum(a*y))/det
    if math.hypot(p,q)<1e-12:
        return None
    m,w=[corr(x[0],v) for v in x[1:3]]
    l=list(map(lag,x))
    fits=[]
    for i in range(1,5):
        a,b=design(t[i])
        fits.append(corr(a*p+b*q,x[i]))
    if None in [m,w,*l,*fits]:
        return None
    return dict(zip(NAMES,[m,w,w-m,*l,l[-2]-l[-1],*fits]))


def flags(v):
    if v is None:
        return {k:0 for k in FLAGS}
    a=v['w']>=.8 and v['m']<=0 and v['w']-v['m']>=.5
    b=v['LA']>=.15 and v['LR']<=-.15 and v['LA']-v['LR']>=.5
    c=all(v['fit'+p]>=.5 for p in 'MWAR')
    u=abs(v['LA']-v['LR'])<=.1 and v['w']>=.9 and v['m']>=.9
    return dict(zip(FLAGS,map(int,[a,b,c,a and b and c,u])))


def check(row,**values):
    assert set(row)==set(values)
    for k,x in values.items():
        if isinstance(x,str):
            assert row[k]==x
        elif x is None:
            assert row[k]==''
        else:
            assert abs(float(row[k])-float(x))<1e-7,(k,row[k],x)


def continuous(v):
    return v if v is not None else {k:None for k in NAMES}


def sign_test(valid,k):
    yes=sum(int(r[k]>0) for r in valid)
    no=sum(int(r[k]<0) for r in valid)
    p=sum(math.comb(yes+no,j) for j in range(yes,yes+no+1))/2**(yes+no)
    return {k+'_wins':yes,k+'_losses':no,k+'_p':p}

def replay():
    ids=np.random.Generator(np.random.PCG64([261231100,24,91])).permutation(576)
    truth=doc('truth')
    assert np.array_equal(ids,np.ravel(truth['index']))
    time_rows=table('timing')
    noise=table('noise')
    rows=table('records')
    assert [len(z) for z in (rows,time_rows,noise)]==[576,240,48]
    eligible=set()
    counter=Counter()
    records={}
    worst=0.
    with np.load(ROOT/'s99-blind.npz',allow_pickle=False) as src:
        axes={a:src[a] for a in ARMS}
    with np.load(ROOT/'s100-events.npz',allow_pickle=False) as ev,np.load(ROOT/'s100-blind.npz',allow_pickle=False) as stored:
        assert len(ev.files)==4608 and len(stored.files)==288
        for d,r in np.ndindex(24,2):
            z=targets(d,r)
            times=z['samples']
            assert times==truth['settings'][d][r]['samples']
            assert np.allclose(z['delays'],truth['settings'][d][r]['delays'],atol=1e-12,rtol=0)
            panels=[]
            for c in range(6):
                i=24*d+4*c+r
                pair=ids[[i,i+2]]
                t=[ev[f'{k}_{a}'] for a in ('wh','ac') for k in pair]
                n=len(t[0])
                good=n>=10 and all(len(v)==n for v in t) and all(max(p)-min(p)<=98784000 for p in zip(*t))
                saved=stored[str(pair[0])]
                assert saved.shape==(6,2,n if good else 0)
                if c==5:
                    check(noise[2*d+r],draw=d,render=r,wh0=len(t[0]),wh3=len(t[1]),ac0=len(t[2]),ac3=len(t[3]),eligible=int(good))
                    if good:
                        eligible.add(d)
                    else:
                        continue
                else:
                    assert good and n==30 and all(np.all(v[:-1]<v[1:]) for v in t)
                    assert max(abs(p-int(s)*88200) for v in t for p,s in zip(v,times[c]))<=49392000
                    steps=[y-x for x,y in zip(times[c],times[c][1:])]
                    counter.update((PANELS[c],v) for v in steps)
                    phase=-sum(math.cos(math.tau*((v*147)%40960)/40960) for v in steps)/29
                    check(time_rows[10*d+5*r+c],draw=d,render=r,panel=PANELS[c],minimum=min(steps),maximum=max(steps),
                          total=sum(steps),squares=sum(x*x for x in steps),duration_ms=sum(steps)/16,phase=phase,marks=lag(z['delays']))
                scores=[]
                for a in ARMS:
                    x,y=[unit(ev[f'{k}_{a}']) for k in pair]
                    m=unit(x+y) if x is not None and y is not None else None
                    scores.append(np.zeros((2,n)) if m is None else np.einsum('ij,kj->ki',m,axes[a]))
                scores=np.array(scores)
                worst=max(worst,float(abs(scores-saved).max()))
                assert worst<1e-7
                if c<5:
                    panels.append(scores)
            panels=np.array(panels)
            for j,a in enumerate(ARMS):
                for k in (0,1):
                    q=regress(panels[:,j,k],times)
                    check(rows[len(records)],draw=d,render=r,arm=a,axis=k,defined=q is not None,**continuous(q),**flags(q))
                    records[d,r,a,k]=q
    histogram=table('hist')
    assert len(histogram)==len(counter)
    assert counter=={(v['panel'],int(v['samples'])):int(v['n']) for v in histogram}
    return records,len(eligible),worst


def audit(records,n):
    draws=table('draws')
    summary=table('summary')
    assert len(draws)==144 and len(summary)==6
    observed={}
    for j,a in enumerate(ARMS):
        valid=[]
        totals={k:0 for k in FLAGS+[s+'_all' for s in FLAGS]}
        for d in range(24):
            group=[records[d,r,a,k] for k,r in np.ndindex(2,2)]
            v=None if None in group else {k:sum(r[k] for r in group)/4 for k in NAMES}
            flags4={k+'_all':int(all(flags(r)[k] for r in group)) for k in FLAGS}
            checks={**flags(v),**flags4}
            check(draws[j*24+d],arm=a,draw=d,defined=v is not None,**checks,**continuous(v))
            for k,u in checks.items():
                totals[k]+=u
            if v is not None:
                valid.append(v)
        med={k:median([q[k] for q in valid]) if valid else None for k in NAMES}
        avg=sum(q['LB'] for q in valid)/len(valid) if valid else None
        check(summary[j],arm=a,defined=len(valid),mean_B=avg,**med,**totals,**sign_test(valid,'shift'),**sign_test(valid,'contrast'))
        observed[a]=dict(defined=len(valid),joint=totals['joint'],stable=totals['stable'],baseline=avg)
    gate=doc('gates')
    for a,values in observed.items():
        assert abs(values['baseline']-gate['counts'][a]['baseline'])<1e-7 if values['baseline'] is not None else gate['counts'][a]['baseline'] is None
        values['baseline']=gate['counts'][a]['baseline']
    ctrl=n<=1 and observed['U']['stable']>=20 and observed['T']['joint']<=1
    full=min(observed[a]['defined'] for a in 'HTU')==24
    base=observed['H']['baseline'] is not None and observed['H']['baseline']>=.1
    assert gate==dict(counts=observed,eligible_noise=n,controls=ctrl,complete=full,replication=base,
                      supported=full and ctrl and base and observed['H']['joint']>=20)


def main():
    start=time.process_time()
    hashes()
    rows,n,err=replay()
    audit(rows,n)
    print('PASS S100 independent',len(rows),'paired records, schedules, interval histograms, gates, max score error',
          err,'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if sys.argv[1:] or not __debug__:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
