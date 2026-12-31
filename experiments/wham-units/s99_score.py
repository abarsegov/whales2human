"""S99 post-lock testing of temporal structure."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_common import ARMS,COND,TICK,CODE,h,ident,index,load,matched,tab,put,encode


def lag(x):
    a,b=x[:-1],x[1:]
    l=-2*(a@b)/(a@a+b@b)
    k=-np.mean(np.sign(a)*np.sign(b))
    assert np.isfinite(l+k)
    return float(l),float(k),float(k-l)


def paired(x):
    w=int((x>0).sum())
    l=int((x<0).sum())
    p=binomtest(w,w+l,alternative='greater').pvalue if w+l else 1.
    return w,l,float(p)


def main(check):
    lock=load('s99-lock.json')
    assert lock==dict(events=h('s99-events.npz'),predictions=h('s99-blind.npz'),
                     seal=h('s99-seal.json'),preflight=h('s99-preflight.json'))
    assert load('s99-preflight.json')['scripts']==ident(CODE)
    seal=load('s99-seal.json')
    assert seal['preflight']==lock['preflight'] and seal['truth']==h('s99-truth.json')
    truth=load('s99-truth.json')
    idx=index()
    assert np.array_equal(idx,truth['index'])
    data={}
    rows=[]
    noises=[]
    with np.load(ROOT/'s99-events.npz',allow_pickle=False) as z,np.load(ROOT/'s99-blind.npz',allow_pickle=False) as pred:
        arms=[a for a in ARMS if pred[a].size]+['L0']
        for d,r,c in np.ndindex(24,2,5):
            ids=idx[d,c,:,r]
            t=[z[f'{v}_{a}'] for a in ('wh','ac') for v in ids]
            eligible=matched(*t)
            for a in arms[:-1]:
                assert (pred[f'{ids[0]}_{a}'].size>0)==eligible
            if c==4:
                noises.append(dict(draw=d,fold=r,wh0=len(t[0]),wh3=len(t[1]),ac0=len(t[2]),ac3=len(t[3]),eligible=int(eligible)))
                continue
            meta=truth['settings'][d][r]
            assert eligible and all(len(v)==30 and np.max(abs(v-np.array(meta['samples'])*88200))<=35*TICK for v in t)
            y=np.asarray(meta['delays'][c])
            for a in arms:
                x=y-y.mean() if a=='L0' else pred[f'{ids[0]}_{a}']
                assert len(x)==30 and np.isfinite(x).all()
                l,b,q=lag(x)
                same=float(np.mean(np.sign(x)*np.sign(y)))
                data[a,r,c,d]=[l,b,q,same]
                rows.append(dict(draw=d,fold=r,arm=a,panel=COND[c],L=l,B=b,Q=q,agreement_signed=same))
    sums=[]
    comparisons=[]
    additional=[]
    passes={}
    detail={}
    for a in arms:
        passes[a]=[]
        for r in range(2):
            x=np.asarray([[data[a,r,c,d] for d in range(24)] for c in range(4)])
            avg=x.mean(1)
            for c in range(4):
                l,b,q=avg[c,:3]
                sums.append(dict(arm=a,fold=r,panel=COND[c],L=l,B=b,Q=q))
            contrast=x[0,:,2]-x[1,:,2]
            detail[a,r]=contrast
            wc,lc,pc=paired(contrast)
            ws,ls,ps=paired(x[0,:,2]-x[2,:,2])
            passed=bool(min(avg[0,0],avg[1,0])>=.20 and avg[0,2]>=.05 and avg[1,2]<=-.05 and
                        wc>=18 and np.max(abs(avg[3,:2]))<=.10)
            alias=bool(avg[2,0]>=.20 and avg[2,2]>=.05)
            passes[a].append([passed,not alias and ws>=18])
            comparisons.append(dict(arm=a,fold=r,agreement=.5+.5*abs(x[:,:,3].mean()),
                wins_C=wc,losses_C=lc,p_C=pc,wins_S=ws,losses_S=ls,p_S=ps,
                order=int(passed),S_like_G=int(alias),smooth_pass=int(not alias and ws>=18)))
    if 'H' in arms and 'D' in arms:
        for r in (0,1):
            diff=detail['H',r]-detail['D',r]
            w,l,p=paired(diff)
            med=float(np.median(diff))
            additional.append(dict(fold=r,median=med,wins=w,losses=l,p=p,passed=int(med>=.05 and p<.05)))
    n=[sum(v['eligible'] for v in noises if v['fold']==r) for r in (0,1)]
    order=bool(max(n)<=1 and all(a in arms for a in ['H','T','U','L0']) and
               all(b[0] for a in ['H','U','L0'] for b in passes[a]) and not any(b[0] for b in passes['T']))
    specific=order and all(b[1] for a in ['H','U','L0'] for b in passes[a])
    gates=dict(stopped=[a for a in ARMS if a not in arms],coverage=True,noise=n,order=order,
        paired=additional,increment=order and len(additional)==2 and all(v['passed'] for v in additional),
        sample_specificity=specific)
    reports={'records.csv':tab(rows),'summary.csv':tab(sums),'noise.csv':tab(noises),
             'comparisons.csv':tab(comparisons),'gates.json':encode(gates)}
    for n,v in reports.items():
        put('s99-'+n,v,check)
    summary=dict(lock=h('s99-lock.json'),truth=h('s99-truth.json'),files=ident(['s99-'+n for n in reports]))
    put('s99-ledger.json',encode(summary),check)
    print('PASS S99 registered scores',h('s99-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
