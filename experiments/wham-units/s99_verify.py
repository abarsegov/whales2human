"""S99 independent CPU audit from locked vectors, with no model or waveform code."""
import csv,math,sys,time,json,hashlib,itertools
from pathlib import Path
from statistics import median
from functools import lru_cache
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_examples import theory
MOMENTS=lru_cache(None)(theory)
ARMS='HDJKUT'
C='GCSIN'


def sha(n):
    h=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            h.update(block)
    return h.hexdigest()


def doc(key):
    return json.loads((ROOT/('s99-'+key+'.json')).read_bytes())


def table(n):
    with (ROOT/('s99-'+n+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def hashes():
    ledger=doc('ledger')
    pre=doc('preflight')
    lock=doc('lock')
    seal=doc('seal')
    assert sha('s99-lock.json')==ledger['lock']
    assert sha('s99-truth.json')==ledger['truth']==seal['truth']
    assert sha('s99-seal.json')==lock['seal']
    assert sha('s99-preflight.json')==lock['preflight']==seal['preflight']
    assert sha('s99-events.npz')==lock['events']
    assert sha('s99-blind.npz')==lock['predictions']
    assert all(sha(k)==v for k,v in {**ledger['files'],**pre['scripts']}.items())
    assert len(pre['pairs'])==480 and len(pre['layouts'])==240
    assert all(len(set(v))==480 for v in zip(*pre['pairs']))


def targets(d,r):
    def gen(stream):
        return np.random.Generator(np.random.PCG64([26123199,d,100*r+stream]))
    A,B,_,_=MOMENTS()
    def f(v):
        return A*math.tanh(40*v)+B*v
    g=gen(1)
    signs=[]
    previous=1.
    for i in range(30):
        if g.random() < (.9 if i else .5):
            previous=-previous
        signs.append(previous)
    step=[s*g.random() for s in signs]
    g=gen(2)
    rho=(1-math.sqrt(5))/2
    z=g.standard_normal()
    c=[math.erf(z/math.sqrt(2))]
    for j in range(29):
        z=rho*z+math.sqrt(1-rho*rho)*g.standard_normal()
        c.append(math.erf(z/math.sqrt(2)))
    g=gen(4)
    s=[2*g.random()-1]
    for j in range(29):
        while True:
            v,h=2*g.random(2)-1
            if h<=-.8*f(s[-1])*f(v):
                s.append(v)
                break
    i=2*gen(7).random(30)-1
    g=gen(3)
    ticks=[int(g.integers(35000,36501))]
    for k in g.integers(2850,3251,size=29):
        ticks.append(ticks[-1]+int(k))
    return dict(delays=(np.array([step,c,s,i])*5).tolist(),samples=ticks)


def center(x):
    a=x-x.sum(axis=0)/len(x)
    return a/math.sqrt(np.sum(a*a))


def direct(fold):
    # Difference of covariances of increments and sums yields minus
    # the symmetrized lag matrix; never join two recording boundaries.
    dim=fold[0].shape[1]
    if dim==1:
        return np.ones(1)
    plus=np.concatenate([a[:-1]+a[1:] for a in fold])
    minus=np.concatenate([a[1:]-a[:-1] for a in fold])
    cov=(minus.T@minus-plus.T@plus)*.25
    s,u=eigh(cov,subset_by_index=[dim-2,dim-1],driver='evr')
    neg=eigh(cov,subset_by_index=[0,0],eigvals_only=True)[0]
    if s[-1]<=0 or s[-1]-s[-2]<=max(abs(neg),abs(s[-1]))*1e-9:
        return None
    a=u[:,-1]
    return a if a[np.argmax(abs(a))]>0 else -a


def metrics(z):
    terms=list(zip(z,z[1:]))
    l=-sum(a*b for a,b in terms)/sum(.5*(a*a+b*b) for a,b in terms)
    b=(sum(a*t<0 for a,t in terms)-sum(a*t>0 for a,t in terms))/len(terms)
    return l,b,b-l


def check(row,**reference):
    assert set(row)==set(reference)
    for k,v in reference.items():
        if isinstance(v,str):
            assert row[k]==v
        else:
            assert abs(float(row[k])-float(v))<1e-7,(k,row[k],v)


def sign_test(x):
    wins=sum(v>0 for v in x)
    losses=sum(v<0 for v in x)
    n=wins+losses
    return int(wins),int(losses),sum(math.comb(n,i) for i in range(wins,n+1))/2**n


def compute():
    truth=doc('truth')
    ids=np.random.Generator(np.random.PCG64([26123199,24,91])).permutation(480)
    assert np.array_equal(ids,np.ravel(truth['index']))
    signals={}
    vectors={}
    noise=table('noise')
    recorded=table('records')
    counts=[0,0]
    worst=0.
    with np.load(ROOT/'s99-events.npz',allow_pickle=False) as ev,np.load(ROOT/'s99-blind.npz',allow_pickle=False) as pred:
        assert len(ev.files)==3840 and len(noise)==48
        for d,r in np.ndindex(24,2):
            target=targets(d,r)
            assert np.max(abs(np.asarray(target['delays'])-truth['settings'][d][r]['delays']))<1.e-12
            assert target['samples']==truth['settings'][d][r]['samples']
            for c in range(5):
                k=20*d+4*c+r
                pair=ids[[k,k+2]]
                times=[ev[str(i)+'_'+name] for name in ('wh','ac') for i in pair]
                n=len(times[0])
                usable=n>=10 and all(len(t)==n for t in times) and all(max(t)-min(t)<=98784000 for t in zip(*times))
                if c==4:
                    check(noise[2*d+r],draw=d,fold=r,wh0=len(times[0]),wh3=len(times[1]),ac0=len(times[2]),ac3=len(times[3]),eligible=usable)
                    counts[r]+=int(usable)
                else:
                    assert usable and n==30
                    assert max(abs(int(t)-88200*s) for ts in times for t,s in zip(ts,target['samples']))<=49392000
                    signals[d,r,c]=np.asarray(target['delays'][c])
                if usable:
                    vectors[d,r,c]=int(pair[0]),{a:center(sum(center(ev[str(i)+'_'+a]) for i in pair)) for a in ARMS}
        stopped=[]
        scores={}
        for a in ARMS:
            fits=[direct([v[a] for (_,fold,_),(i,v) in vectors.items() if fold==r]) for r in (0,1)]
            if any(v is None for v in fits):
                assert not pred[a].size
                stopped.append(a)
                continue
            assert np.max(abs(np.stack(fits)-pred[a]))<1e-7
            for (d,r,c),(i,v) in vectors.items():
                score=np.einsum('ik,k->i',v[a],fits[r^1])
                error=float(max(abs(score-pred[str(i)+'_'+a])))
                assert error<1.e-7
                worst=max(error,worst)
                scores[d,r,c,a]=score
        use=[a for a in ARMS if a not in stopped]+['L0']
    rows={}
    assert len(recorded)==192*len(use)
    for (d,r,c),y in signals.items():
        for a in use:
            z=y-sum(y)/len(y) if a=='L0' else scores[d,r,c,a]
            l,b,q=metrics(z.tolist())
            orient=sum(int(i*j>0)-int(i*j<0) for i,j in zip(y,z))/len(z)
            check(recorded[len(rows)],draw=d,fold=r,panel=C[c],arm=a,L=l,B=b,Q=q,agreement_signed=orient)
            rows[a,r,c,d]=(l,b,q,orient)
    return rows,use,stopped,counts,worst


def gates(rows,use,stopped,counts):
    summary=table('summary')
    comps=table('comparisons')
    assert len(summary)==len(use)*8 and len(comps)==len(use)*2
    result=doc('gates')
    status={}
    diffs={}
    for j,a in enumerate(use):
        for r in (0,1):
            avg=[]
            for c in range(4):
                arr=[rows[a,r,c,d] for d in range(24)]
                avg.append([sum(v)/24 for v in zip(*arr)])
                l,b,q,_=avg[-1]
                check(summary[8*j+4*r+c],panel=C[c],fold=r,arm=a,L=l,B=b,Q=q)
            def gap(c):
                return [rows[a,r,0,d][2]-rows[a,r,c,d][2] for d in range(24)]
            diffs[a,r]=gap(1)
            w,l,p=sign_test(gap(1))
            x,y,z=sign_test(gap(2))
            qualifies=(w>=18 and avg[0][0]>=1/5 and avg[1][0]>=1/5 and avg[0][2]>=1/20 and
                       avg[1][2]<=-1/20 and abs(avg[3][0])<=.1 and abs(avg[3][1])<=.1)
            matches=avg[2][0]>=.2 and avg[2][2]>=.05
            status[a,r]=qualifies,x>=18 and not matches
            check(comps[2*j+r],arm=a,fold=r,agreement=.5+abs(sum(q[3] for q in avg))/8,
                  wins_C=w,losses_C=l,p_C=p,wins_S=x,losses_S=y,p_S=z,order=qualifies,
                  S_like_G=matches,smooth_pass=status[a,r][1])
    ok=all((a,r) in status and status[a,r][0]==(a!='T') for r in (0,1) for a in ('H','U','L0','T')) and max(counts)<2
    specific=ok and all(status[a,r][1] for r in (0,1) for a in ('H','L0','U'))
    extra='H' in use and 'D' in use
    assert len(result['paired'])==2*extra
    for r,row in enumerate(result['paired']):
        delta=[x-y for x,y in zip(diffs['H',r],diffs['D',r])]
        med=median(delta)
        w,l,p=sign_test(delta)
        good=med>=.05 and p<.05
        check(row,fold=r,median=med,wins=w,losses=l,p=p,passed=good)
        extra=extra and good
    assert {k:v for k,v in result.items() if k!='paired'}==dict(stopped=stopped,coverage=True,noise=counts,
                order=ok,increment=ok and extra,sample_specificity=specific)


def main():
    start=time.process_time()
    hashes()
    rows,use,stopped,counts,worst=compute()
    gates(rows,use,stopped,counts)
    print('PASS S99 independent replay',len(rows),'records, moments, directions, gates, max score error',
          worst,'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
