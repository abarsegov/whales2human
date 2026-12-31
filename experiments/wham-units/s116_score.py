"""S116. Two proxy substitutions, rank-only benchmark and a composite cut test."""
from pathlib import Path
import sys,csv,time,math
from fractions import Fraction
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,encode,output,tab
import s115_score as last
from s114_score import load,anchors,classify

PRIOR='7ead4bcb87151a107eccc9d9cdd739c928b8ece2046aff148764d731ec4ca34a'
CODE=('s116-plan.md','s116_score.py','s116_examples.py')
ARMS='HBDT'
TEST=ARMS+'MKV'
EDGES=('UR','RM','UM')
I,J=np.triu_indices(30,1)
N=8191


def inputs():
    assert digest('s115-ledger.json')==PRIOR
    ledger=read('s115-ledger.json')
    assert digest('s115-lock.json')==ledger['lock']
    spec=read('s115-lock.json')
    assert all(spec[k]==v for k,v in last.pins().items())
    for n in ['s115-observed.csv','s115-draws.csv','s115-gates.json']:
        assert ledger['outputs'][n]==digest(n)
    data=load()
    entries=read('s99-truth.json')['settings']
    y=np.array([entries[d][r]['delays'][3] for d in range(12,24) for r in (0,1)])*1000
    assert y.shape==(24,30) and (abs(y)>0).all() and (abs(y)<5000).all()
    assert (np.diff(np.sort(abs(y),axis=1),axis=1)>0).all()
    assert not np.any((abs(y)*3)%5000==0)
    return data,y


def win(i,j,n):
    r=n+1-j
    m=i+r-1
    p=Fraction(sum(math.comb(m,k) for k in range(r,m+1)),2**m)
    assert (p>Fraction(1,2))==(i>r) and (p<Fraction(1,2))==(i<r)
    return p


def benchmark(n):
    pairs=[win(i,j,n) for i in range(1,n) for j in range(i+1,n+1)]
    a=sum(abs(2*p-1) for p in pairs)/len(pairs)
    return dict(n=n,pairs=len(pairs),agreement=float(a),loss=float(1-a),accuracy=float((a+1)/2))


def folded(x):
    return abs(rankdata(x,axis=1,method='average')-15.5)


def order(x):
    return np.sign(x[:,I,:]-x[:,J,:])


def compare(score,coords,mask):
    assert mask.ndim==3 and mask.shape==score.shape
    n=mask.sum(1)
    assert n.min()>=135
    def avg(z):
        return float(np.mean((z*mask).sum(1)/n))
    rec=dict(n=int(n.sum()),minimum=int(n.min()))
    for name,v in coords.items():
        rec[name]=avg(score*v)
    for edge in EDGES:
        u,v=edge
        a,b=coords[u],coords[v]
        delta=abs(b-a)
        limit=avg(delta)
        rec[edge+'_change']=rec[v]-rec[u]
        rec[edge+'_bound']=limit
        for j,label in enumerate(('same','tie','opposite')):
            rec[edge+'_'+label]=int(((delta==j)&mask).sum())
        assert abs(rec[v]-rec[u])<=limit+1.e-12
        assert abs(limit-avg(delta==1)-2*avg(delta==2))<1.e-12
    assert abs(rec['UM_change']-rec['UR_change']-rec['RM_change'])<1.e-12
    assert rec['UM_bound']<=rec['UR_bound']+rec['RM_bound']+1.e-12
    return rec


def decomposition(data,y):
    orig=list(csv.DictReader((ROOT/'s115-observed.csv').read_text().splitlines()))
    old=list(csv.DictReader((ROOT/'s115-draws.csv').read_text().splitlines()))
    signed=np.repeat(y[:,:,None],2,axis=2)
    coords=dict(U=order(folded(data['U'][24:])),R=order(folded(signed)),M=order(abs(signed)))
    draws,summary=[],[]
    for a in ARMS:
        x=data[a]
        score=order(x[24:])
        labels=classify(x[24:],anchors(x))
        same=labels[:,I,::-1]==labels[:,J,::-1]
        for typ,mask in [('A',np.ones_like(same)),('W',same)]:
            rows=[]
            for d in range(12):
                k=slice(2*d,2*d+2)
                rec=compare(score[k],{q:v[k] for q,v in coords.items()},mask[k])
                ref=next(b for b in old if b['arm']==a and int(b['draw'])==d+12)
                assert abs(rec['U']-float(ref[typ]))<=1.e-12
                if typ=='W':
                    assert rec['n']==int(ref['n']) and rec['minimum']==int(ref['minimum'])
                rows.append(rec)
                draws.append(dict(arm=a,task=typ,draw=d+12,**rec))
            rec=compare(score,coords,mask)
            ref=next(b for b in orig if b['arm']==a)
            assert abs(rec['U']-float(ref[typ]))<=1.e-12
            cert=int(abs(rec['U'])>rec['UM_bound'])
            agree=sum(int(q['U']*q['M']>0) for q in rows)
            summary.append(dict(arm=a,task=typ,**rec,certified=cert,same_sign_draws=agree))
    return summary,draws


def assign(y):
    m=abs(y)
    k=(3*m//5000).astype(int)
    s=(y>0).astype(int)
    return 2*k+s


def comparison(values):
    diff=values[:,I,:]-values[:,J,:]
    return ((diff>0).all(-1).astype(int)-(diff<0).all(-1).astype(int))


def conclusions(rows):
    out={}
    for a in TEST:
        r=[b for b in rows if b['arm']==a]
        pos=all(b['effect']>0 for b in r)
        neg=all(b['effect']<0 for b in r)
        high=max(b['p'] for b in r)
        enough=min(b['available'] for b in r)>=18
        out[a]=dict(max_p=high,common=pos or neg,coverage=enough,
                    passes=bool(high<=.0125 and (pos or neg) and enough))
    return out


def thresholds(data,y):
    mag=abs(y)
    kth=np.digitize(mag,[1250.,3750.])
    v=np.digitize(mag,[5000/6,2500.,25000/6])
    observed=np.zeros((24,3,len(TEST)))
    shuffled=np.zeros((3,N,len(TEST)))
    counts=np.zeros((24,3),int)
    for i in range(24):
        real=np.stack([data[a][i+24] for a in ARMS])
        artificial=np.repeat(np.stack([mag[i],kth[i],v[i]])[:,:,None],2,axis=2)
        response=comparison(np.concatenate([real,artificial]))
        groups=assign(y[i])
        keys=np.random.PCG64((261231116,i+24)).random_raw((N,30))
        sortedkeys=np.sort(keys,axis=1)
        assert (sortedkeys[:,1:]>sortedkeys[:,:-1]).all()
        for b in range(3):
            sel=(groups[I]==groups[J])&(groups[I]//2==b)
            l,r=I[sel],J[sel]
            n=counts[i,b]=len(l)
            if not n:
                continue
            w=response[:,sel].T/n
            observed[i,b]=np.sign(mag[i,l]-mag[i,r])@w
            shuffled[b]+=np.where(keys[:,l]>keys[:,r],1.,-1.)@w
    results,paths=[],[]
    for j,a in enumerate(TEST):
        for b in range(3):
            obs=float(observed[:,b,j].mean())
            hits=int((abs(shuffled[b,:,j]/24)>=abs(obs)-1.e-12).sum())
            row=dict(arm=a,band=b+1,pairs=int(counts[:,b].sum()),available=int((counts[:,b]>0).sum()),
                     effect=obs,exceed=hits,p=(hits+1)/(N+1))
            results.append(row)
            for i in range(24):
                paths.append(dict(arm=a,band=b+1,draw=12+i//2,render=i%2,n=counts[i,b],effect=observed[i,b,j]))
    return results,paths


def main(check):
    start=time.process_time()
    data,y=inputs()
    bench=[benchmark(n) for n in (6,12,30,60,120)]
    summary,draws=decomposition(data,y)
    bands,paths=thresholds(data,y)
    gates=conclusions(bands)
    middle=next(r for r in bands if r['arm']=='K' and r['band']==2)
    controls=bool(gates['M']['passes'] and gates['V']['passes'] and not gates['T']['passes'] and
                  not gates['K']['passes'] and middle['effect']==0 and middle['p']==1)
    h=next(r for r in summary if r['arm']=='H' and r['task']=='W')
    decisions=dict(arms=gates,controls=controls,all_covered=all(r['coverage'] for r in gates.values()),
                   reject_two_cuts=controls and gates['H']['passes'],sign_certified=bool(h['certified']),
                   agree_all_draws=h['same_sign_draws']==12,unit_claim=False)
    files={'s116-gates.json':encode(decisions)}
    for key,table in [('benchmark',bench),('summary',summary),('draws',draws),('bands',bands),('paths',paths)]:
        assert all(isinstance(v,str) or math.isfinite(v) for r in table for v in r.values())
        files['s116-'+key+'.csv']=tab(table)
    for n,b in files.items():
        output(n,b,check)
    log=dict(prior=PRIOR,code={n:digest(n) for n in CODE},outputs={n:digest(n) for n in files})
    output('s116-ledger.json',encode(log),check)
    elapsed=time.process_time()-start
    assert elapsed<600 and controls and decisions['all_covered']
    print('PASS S116 rank audit and three intervals',digest('s116-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
