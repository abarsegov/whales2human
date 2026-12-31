"""S97. Independent recording occupancy and cross-modal prediction after lock."""
from pathlib import Path
import sys
import math
import numpy as np
from scipy.stats import beta,binomtest
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s97_common import ARMS,COND,TICK,h,ident,index,load,models,native,tab,put,encode


def targets(d,r):
    def gen(j):
        return np.random.Generator(np.random.PCG64([26123197,d,100*r+j]))
    a=gen(1)
    pol=2*a.integers(2,size=30)-1
    g=pol*(4+a.random(30))
    b=a.random(30)<.05
    alt=-4.+8.*a.random(30)
    dense=-5.+10.*a.random(30)
    clock=gen(3)
    t=[int(clock.integers(35000,36501))]
    for step in clock.integers(2850,3251,29):
        t.append(t[-1]+int(step))
    return dict(delays=[g.tolist(),np.where(b,alt,g).tolist(),dense.tolist()],bridge=b.tolist(),samples=t)


def interval(k,n=24):
    lo=beta.ppf(.025,k,n-k+1) if k else 0.
    hi=beta.ppf(.975,k+1,n-k) if k<n else 1.
    return [round(float(v),7) for v in (lo,hi)]


def mass(q,c):
    # Accepted latent maps are increasing after orientation.
    a,b=sorted([((-.1-t[0])/t[2],(.1-t[0])/t[2]) for t in q])
    segments=[a,b] if b[0]>a[1] else [(a[0],max(a[1],b[1]))]
    def length(lo,hi):
        return sum(max(0.,min(v,hi)-max(u,lo)) for u,v in segments)
    outer=(length(-5,-4)+length(4,5))/2
    if c==0:
        return outer
    if c==1:
        return .95*outer+.05*length(-4,4)/8
    return length(-5,5)/10


def occupancy():
    m=models()
    rows=[]
    summary=[]
    gates={}
    with np.load(ROOT/'s97-acoustic.npz',allow_pickle=False) as z:
        for d,c in np.ndindex(24,3):
            index_c=int(c==1)
            if not m['active'][d,index_c]:
                continue
            good=[]
            scores={'U':[],'L':[]}
            q=m['L'][d,index_c]
            p=float(mass(q,c))
            for r in range(10):
                key=f'{d}_{r}_{c}'
                target=targets(d,r)
                t=np.asarray(target['samples'])*88200
                valid=key+'_scores' in z and all(len(z[key+f'_t{j}'])==30 and
                    np.max(abs(z[key+f'_t{j}']-t))<=35*TICK for j in range(2))
                good.append(valid)
                if valid:
                    scores['U'].append(z[key+'_scores'])
                else:
                    scores['U'].append(np.empty((2,0)))
                scores['L'].append(np.stack([v[0]+np.array(target['delays'][c])*v[2] for v in q]))
            for arm in 'UL':
                radius=m[arm][d,index_c,:,1,None]
                for n in (60,300):
                    a=np.abs(np.concatenate(scores[arm][:n//30],axis=1))
                    covered=int(arm=='L' or all(good[:n//30]))
                    core=a<.10
                    full=a<radius
                    num=int(core.any(0).sum())
                    rows.append(dict(draw=d,panel=COND[c],arm=arm,n=n,covered=covered,observed=a.shape[1],
                        left=int(core[0].sum()),right=int(core[1].sum()),hits=num,
                        full_left=int(full[0].sum()),full_right=int(full[1].sum()),full_hits=int(full.any(0).sum()),
                        survives=int(covered and not num),physical_mass=round(p,10),physical_empty=round((1-p)**n,10)))
    for arm in 'UL':
        passed=[]
        for panel in 'GRF':
            for n in (60,300):
                block=[r for r in rows if (r['panel'],r['n'],r['arm'])==(panel,n,arm)]
                def total(k):
                    return sum(v[k] for v in block)
                k=total('survives')
                assert len(block)==(9 if panel=='R' else 24)
                lo,hi=interval(k,len(block))
                summary.append(dict(arm=arm,panel=panel,n=n,selected=len(block),covered=total('covered'),
                    events=total('observed'),hits=total('hits'),full_hits=total('full_hits'),
                    full_empty=sum(int(v['covered'] and not v['full_hits']) for v in block),survives=k,
                    low=lo,high=hi,expected_physical_empty=round(sum(v['physical_empty'] for v in block),7)))
                if n==300:
                    passed.append(total('covered')==len(block) and (k>=20 if panel=='G' else k<=1))
        gates[arm]=all(passed)
    gates['passed']=all(gates.values())
    return {'occupancy.csv':tab(rows),'summary.csv':tab(summary),'native-gates.json':encode(gates)}


def metrics(x,y):
    y=np.asarray(y,bool)
    if not y.any() or y.all():
        return None
    a=x[y]
    b=x[~y]
    diff=a[:,None]-b[None,:]
    auc=np.mean((diff>0)+.5*(diff==0))
    ba=.5*(np.mean((a>0)+.5*(a==0))+np.mean((b<0)+.5*(b==0)))
    return float(auc),float(ba)


def probe():
    lock=load('s97-lock.json')
    assert lock==dict(fit=h('s97-fit.json'),native=h('s97-native.json'),events=h('s97-events.npz'),
                     predictions=h('s97-predictions.npz'),seal=h('s97-seal.json'),preflight=h('s97-preflight.json'))
    assert load('s97-seal.json')['truth']==h('s97-truth.json')
    idx=index()
    truth=load('s97-truth.json')
    assert np.array_equal(idx,truth['index'])
    rows=[]
    noises=[]
    counts=[]
    deltas=[]
    with np.load(ROOT/'s97-predictions.npz',allow_pickle=False) as pred,np.load(ROOT/'s97-events.npz',allow_pickle=False) as z:
        for d in range(24):
            meta=[targets(d,r) for r in range(2)]
            assert meta==truth['settings'][d]
            nz=[len(z[f'{i}_{det}']) for det in ('wh','ac') for i in idx[d,3].T.ravel()]
            eligible=int(all(pred[f'{d}_{r}_3'].shape[-1]>=10 for r in range(2)))
            noises.append(dict(draw=d,**dict(zip(['wh00','wh03','wh10','wh13','ac00','ac03','ac10','ac13'],nz)),eligible=eligible))
            if any(not any(v['bridge']) for v in meta):
                for r in range(2):
                    if not any(meta[r]['bridge']):
                        assert np.array_equal(pred[f'{d}_{r}_0'],pred[f'{d}_{r}_1'])
            for c in range(3):
                valid=True
                out={a:[] for a in 'U'+ARMS}
                for r in range(2):
                    scores=pred[f'{d}_{r}_{c}']
                    target=np.array(meta[r]['delays'][c])>0
                    t=np.array(meta[r]['samples'])*88200
                    valid=valid and scores.shape==(7,2,30)
                    for i in idx[d,c,:,r]:
                        for det in ('wh','ac'):
                            times=z[f'{i}_{det}']
                            valid=valid and len(times)==30 and bool(np.max(abs(times-t))<=35*TICK)
                    if valid:
                        for j in range(2):
                            for l,a in enumerate('U'+ARMS):
                                out[a].append(metrics(scores[l,j],target if not l else scores[0,j]>0))
                mins={}
                for a,v in out.items():
                    ok=bool(valid and len(v)==4 and None not in v)
                    auc,ba=np.array(v).T if ok else (np.full(4,-1.),np.full(4,-1.))
                    mins[a]=float(auc.min())
                    row=dict(draw=d,panel=COND[c],arm=a,defined=int(ok),
                        pass_draw=int(ok and auc.min()>=.80 and ba.min()>=.75),
                        mean_auc=round(float(auc.mean()),9),mean_ba=round(float(ba.mean()),9),
                        worst_auc=round(mins[a],9),worst_ba=round(float(ba.min()),9))
                    rows.append(row)
                if c==0 and min(mins['H'],mins['D'])>=0:
                    deltas.append(mins['H']-mins['D'])
    success={}
    for a in 'U'+ARMS:
        for panel in 'GRF':
            sub=[v for v in rows if v['arm']==a and v['panel']==panel]
            keep=[v for v in sub if v['defined']]
            def avg(k):
                return round(float(np.mean([r[k] for r in keep])),7) if keep else -1.
            count=sum(v['pass_draw'] for v in sub)
            if panel=='G':
                success[a]=count
            lo,hi=interval(count)
            counts.append(dict(arm=a,panel=panel,defined=len(keep),success=count,low=lo,high=hi,
                               mean_auc=avg('mean_auc'),mean_ba=avg('mean_ba'),mean_worst_auc=avg('worst_auc')))
    yes=sum(v>0 for v in deltas)
    no=sum(v<0 for v in deltas)
    pp=float(binomtest(yes,yes+no,.5,alternative='greater').pvalue) if yes+no else 1.
    md=float(np.median(deltas)) if deltas else -1.
    n=sum(v['eligible'] for v in noises)
    control=success['U']>=20 and max(success['T'],success['X'],n)<=1
    supported=control and success['H']>=20
    effect=len(deltas)==24 and md>=.05 and pp<.05
    gates=dict(success=success,noise=n,control=control,guided=supported,defined=len(deltas),wins=yes,losses=no,
               median_delta=round(md,9),sign_p=round(pp,10),paired_gate=effect,increment=effect and supported)
    return {'transfer.csv':tab(counts),'probe.csv':tab(rows),'noise.csv':tab(noises),'probe-gates.json':encode(gates)}


def main(check,only_native):
    native()
    if only_native:
        assert (ROOT/'s97-model-stop.json').exists() and not (ROOT/'s97-lock.json').exists()
    reports=occupancy()
    if not only_native:
        reports.update(probe())
    for n,v in reports.items():
        put('s97-'+n,v,check)
    record=dict(native=h('s97-native.json'),fit=h('s97-fit.json'),
                model=h('s97-model-stop.json' if only_native else 's97-lock.json'),
                files=ident(['s97-'+n for n in reports]))
    put('s97-ledger.json',encode(record),check)
    print('PASS S97 registered scores',h('s97-ledger.json'))


if __name__=='__main__':
    if not __debug__ or any(v not in ('--check','--native') for v in sys.argv[1:]):
        raise ValueError('Use assertions')
    main('--check' in sys.argv,'--native' in sys.argv)
