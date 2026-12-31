"""S97 portable CPU replay. Recompute tables from fixed affine maps without the scoring module."""
from pathlib import Path
import hashlib
import json
import csv
import math
import time
from statistics import median
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def doc(n):
    return json.loads((ROOT/('s97-'+n+'.json')).read_bytes())


def table(n):
    with (ROOT/('s97-'+n+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))



def limit(k,n=24):
    def left(w):
        if w==0:
            return 0.
        lo=0.
        hi=1.
        for _ in range(60):
            mid=(lo+hi)/2
            p=sum(math.comb(n,t)*mid**t*(1-mid)**(n-t) for t in range(w,n+1))
            if p<.025:
                lo=mid
            else:
                hi=mid
        return lo
    return [round(left(k),7),round(1-left(n-k),7)]



def hashes(model):
    ledger=doc('ledger')
    native=doc('native')
    fit=doc('fit')
    assert ledger['native']==sha('s97-native.json')
    assert native['bank']==sha('s97-acoustic.npz')
    assert ledger['fit']==native['fit']==sha('s97-fit.json')
    assert sha('s97-maps.npz')==fit['maps']
    assert fit['selected']==[24,9] and len(native['inputs'])==1536
    for f,v in {**ledger['files'],**fit['code']}.items():
        assert sha(f)==v
    if not model:
        assert ledger['model']==sha('s97-model-stop.json')
        return
    lock=doc('lock')
    seal=doc('seal')
    assert ledger['model']==sha('s97-lock.json')
    assert lock['native']==ledger['native'] and lock['fit']==ledger['fit']
    assert seal['truth']==sha('s97-truth.json')
    assert lock['preflight']==seal['preflight']==sha('s97-preflight.json')
    assert doc('preflight')['scripts']==fit['code']
    for k,ext in [('events','.npz'),('predictions','.npz'),('seal','.json')]:
        assert lock[k]==sha('s97-'+k+ext)


def target(d,r):
    gen=np.random.default_rng([26123197,d,100*r+1])
    polarity=gen.integers(0,2,30)
    g=gen.uniform(4,5,30)*np.where(polarity,1,-1)
    interior=gen.random(30)<1/20
    sparse=g.copy()
    sparse[interior]=gen.uniform(-4,4,30)[interior]
    dense=gen.uniform(-5,5,30)
    clock=np.random.default_rng([26123197,d,100*r+3])
    ticks=np.cumsum([clock.integers(35000,36501),*clock.integers(2850,3251,29)])
    return ticks*88200,np.stack((g,sparse,dense)),interior


def check(row,**values):
    assert row.keys()==values.keys()
    for key,y in values.items():
        x=row[key]
        if isinstance(y,str):
            assert x==y,(key,x,y)
        else:
            assert abs(float(x)-float(y))<1e-8,(key,x,y)


def analytic(q,c):
    cuts=[-5,-4,4,5]+[(v-a)/w for a,_,w in q for v in (-.1,.1)]
    cuts=sorted(set(cuts))
    p=0.
    for a,b in zip(cuts,cuts[1:]):
        x=(a+b)/2
        if abs(x)>=5 or all(abs(t+w*x)>=.1 for t,_,w in q):
            continue
        density=[.5,.475,.1] if abs(x)>4 else [0.,1/160,.1]
        p+=density[c]*(b-a)
    return p


def eligible(times):
    n=len(times[0])
    return n>=10 and all(len(t)==n for t in times) and all(max(v)-min(v)<=98784000 for v in zip(*times))


def aligned(times,t):
    return eligible(times) and all(len(v)==30 and max(abs(v-t))<=49392000 for v in times)


def score(q,arr):
    return np.column_stack(arr)@q[:,2:].T+q[:,0]


def occupancy(m):
    rows=table('occupancy')
    sums=table('summary')
    assert len(rows)==228 and len(sums)==12
    bykey={}
    expected=set()
    errors=[]
    with np.load(ROOT/'s97-acoustic.npz',allow_pickle=False) as ac:
        for d,c in np.ndindex(24,3):
            panel='GRF'[c]
            i=int(c==1)
            use=m['active'][d,i]
            q=m['L'][d,i]
            p=analytic(q,c) if use else None
            hits={a:[] for a in 'UL'}
            for r in range(10):
                key=f'{d}_{r}_{c}_'
                times=[ac[key+'t'+j] for j in '01']
                u=[ac[key+'u'+j] for j in '01']
                expected.update(key+n for n in ['t0','t1','u0','u1'])
                if not use:
                    continue
                t,y,_=target(d,r)
                if eligible(times):
                    expected.add(key+'scores')
                    estimates=score(m['U'][d,i],u)
                    errors.append(float(abs(estimates-ac[key+'scores'].T).max()))
                if aligned(times,t):
                    hits['U'].extend(estimates)
                hits['L'].extend(score(q,[y[c,None,:].T]))
                if r not in (1,9):
                    continue
                n=30*(1+r)
                for a in 'UL':
                    vals=abs(np.asarray(hits[a]).reshape(-1,2))
                    core=vals<.1
                    full=vals<m[a][d,i,:,1]
                    empty=len(vals)==n and not np.any(core)
                    bykey[d,panel,a,n]=dict(draw=d,panel=panel,arm=a,n=n,covered=len(vals)==n,observed=len(vals),
                        left=sum(core[:,0]),right=sum(core[:,1]),hits=sum(map(any,core)),
                        full_left=sum(full[:,0]),full_right=sum(full[:,1]),full_hits=sum(map(any,full)),
                        survives=empty,physical_mass=p,physical_empty=round((1-p)**n,10))
        assert expected==set(ac.files)
    assert max(errors)<1.e-7
    assert len(bykey)==len(rows)==len({(v['draw'],v['panel'],v['arm'],v['n']) for v in rows})
    for v in rows:
        check(v,**bykey[int(v['draw']),v['panel'],v['arm'],int(v['n'])])
    gates={}
    for j,(a,c,n) in enumerate((a,c,n) for a in 'UL' for c in 'GRF' for n in (60,300)):
        group=[v for (d,p,b,k),v in bykey.items() if (b,p,k)==(a,c,n)]
        def total(k):
            return sum(row[k] for row in group)
        k=total('survives')
        size=len(group)
        assert size==(9 if c=='R' else 24)
        lo,hi=limit(k,size)
        check(sums[j],arm=a,panel=c,n=n,selected=size,covered=total('covered'),events=total('observed'),
              hits=total('hits'),full_hits=total('full_hits'),full_empty=sum(v['covered'] and not v['full_hits'] for v in group),
              survives=k,low=lo,high=hi,expected_physical_empty=round(total('physical_empty'),7))
        if n==300:
            gates[a]=bool(gates.get(a,True) and total('covered')==size and (k>=20 if c=='G' else k<=1))
    gates['passed']=all(gates.values())
    assert doc('native-gates')==gates
    return max(errors)

def stats(x,y):
    if len(set(y))<2:
        return None
    n=sum(y)
    m=len(y)-n
    # Average rank via two endpoints of a tied block, one-based.
    v=sorted(x.tolist())
    ranks=sum((1+v.index(u)+len(v)-v[::-1].index(u))/2 for u in x[y])
    auc=(ranks-n*(n+1)/2)/(n*m)
    ba=.5+np.sign(x[y]).sum()/(4*n)-np.sign(x[~y]).sum()/(4*m)
    return float(auc),float(ba)


def probe(m):
    idx=np.random.default_rng([26123197,24,91]).permutation(384).reshape(24,4,2,2)
    meta=doc('truth')
    assert np.array_equal(idx,meta['index'])
    arms='UHDJKTX'
    errors=[]
    noise=table('noise')
    rows=table('probe')
    sums=table('transfer')
    assert [len(v) for v in [noise,rows,sums]]==[24,504,21]
    n=0
    deltas=[]
    blocks={(a,p):[] for a in arms for p in 'GRF'}
    with np.load(ROOT/'s97-events.npz',allow_pickle=False) as bank,np.load(ROOT/'s97-predictions.npz',allow_pickle=False) as pred:
        assert len(pred.files)==192 and len(bank.files)==3072
        for d in range(24):
            sounds={}
            spans={}
            for r in (0,1):
                t,y,mask=target(d,r)
                assert dict(samples=(t//88200).tolist(),delays=y.tolist(),bridge=mask.tolist())==meta['settings'][d][r]
                for c in range(4):
                    ids=idx[d,c,:,r]
                    def vectors(a):
                        return [bank[str(i)+'_'+a] for i in ids]
                    ticks=vectors('wh')+vectors('ac')
                    spans[c,r]=ticks
                    z=pred[f'{d}_{r}_{c}']
                    if not eligible(ticks):
                        assert z.shape==(7,2,0)
                        sounds[c,r]=None
                        continue
                    assert z.shape==(7,2,len(ticks[0]))
                    scores={}
                    for l,a in enumerate(arms):
                        q=m[a][d] if a!='U' else m[a][d,0]
                        v=score(q,vectors('H' if a=='X' else a)).T
                        errors.append(float(abs(v-z[l]).max()))
                        scores[a]=v
                    sounds[c,r]=scores if c==3 or aligned(ticks,t) else None
            good=all(sounds[3,r] is not None for r in (0,1))
            n+=int(good)
            tally={f'{det}{r}{3*j}':len(spans[3,r][k*2+j]) for k,det in enumerate(('wh','ac')) for r,j in np.ndindex(2,2)}
            check(noise[d],draw=d,eligible=good,**tally)
            for c,p in enumerate('GRF'):
                lows={}
                for l,a in enumerate(arms):
                    pairs=[]
                    for r in (0,1):
                        s=sounds[c,r]
                        if s is None:
                            continue
                        for j in (0,1):
                            side=target(d,r)[1][c]>0 if a=='U' else s['U'][j]>0
                            val=stats(s[a][j],side)
                            if val is not None:
                                pairs.append(val)
                    ok=len(pairs)==4
                    if not ok:
                        pairs=[(-1.,-1.)]
                    auc,ba=zip(*pairs)
                    def avg(v):
                        return round(sum(v)/len(v),9)
                    val=dict(draw=d,panel=p,arm=a,defined=ok,pass_draw=ok and min(auc)>=.8 and min(ba)>=.75,
                             mean_auc=avg(auc),mean_ba=avg(ba),worst_auc=round(min(auc),9),worst_ba=round(min(ba),9))
                    check(rows[21*d+7*c+l],**val)
                    blocks[a,p].append(val)
                    lows[a]=min(auc)
                if c==0 and min(lows['H'],lows['D'])>=0:
                    deltas.append(lows['H']-lows['D'])
    assert max(errors)<1e-7
    counts={}
    for row,((a,p),block) in zip(sums,blocks.items()):
        k=sum(v['pass_draw'] for v in block)
        keep=[v for v in block if v['defined']]
        if p=='G':
            counts[a]=k
        def avg(key):
            return sum(v[key] for v in keep)/len(keep) if keep else -1.
        lo,hi=limit(k)
        checks=dict(arm=a,panel=p,defined=len(keep),success=k,low=lo,high=hi)
        for stat,key in [('mean_auc','mean_auc'),('mean_ba','mean_ba'),('mean_worst_auc','worst_auc')]:
            assert abs(avg(key)-float(row[stat]))<5.2e-8
            checks[stat]=float(row[stat])
        check(row,**checks)
    k=sum(diff>0 for diff in deltas)
    l=sum(diff<0 for diff in deltas)
    p=sum(math.comb(k+l,w) for w in range(k,k+l+1))/2**(k+l)
    md=median(deltas) if deltas else -1.
    ctrl=counts['U']>=20 and counts['X']<2 and counts['T']<2 and n<=1
    good=ctrl and counts['H']>=20
    more=len(deltas)==24 and md>=1/20 and p<1/20
    assert doc('probe-gates')==dict(success=counts,noise=n,control=ctrl,guided=good,defined=len(deltas),
                                      wins=k,losses=l,median_delta=round(md,9),sign_p=round(p,10),
                                      paired_gate=more,increment=more and good)
    return max(errors)


def main():
    start=time.process_time()
    model=(ROOT/'s97-lock.json').exists()
    assert model!=(ROOT/'s97-model-stop.json').exists()
    hashes(model)
    with np.load(ROOT/'s97-maps.npz',allow_pickle=False) as saved:
        m=dict(saved)
    assert m['active'].sum(0).tolist()==[24,9]
    errors=[occupancy(m)]
    if model:
        errors.append(probe(m))
    print('PASS S97 independent replay, A and B' if model else 'PASS S97 independent replay A only',
          'max score errors',errors,'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
