"""S102 post-lock testing of temporal structure."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s102_common import ARMS,COND,TICK,CODE,h,ident,index,load,matched,tab,put,encode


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


def concord(x,y):
    den=x@x+y@y
    return float(2*(x@y)/den) if den>0 else None


def views(x,y):
    # Parseval terms for the real Fourier basis of four equally spaced phases.
    a,b,c,d=x
    joint=concord((a+c)/2,(b+d)/2)
    allpairs=[concord(m,n) for j,m in enumerate(x) for n in x[:j]]
    worst=min(allpairs) if None not in allpairs else None
    total=np.square(x).sum()
    one=(np.square(a-c).sum()+np.square(b-d).sum())/(2*total)
    two=np.square(a-b+c-d).sum()/(4*total)
    z=x.mean(0)
    yy=y-y.mean()
    rho=abs(z@yy)/(np.linalg.norm(z)*np.linalg.norm(yy))
    assert abs(one+two+4*(z@z)/total-1.)<1.e-10
    return dict(opposite=joint,single=worst,first=float(one),second=float(two),rho=float(rho))


def describe(rows):
    out={}
    for k,cut in [('opposite',.80),('single',.80),('first',None),('second',None),('rho',.70)]:
        v=[t[k] for t in rows if t[k] is not None]
        out[k]=float(np.median(v)) if v else None
        if cut is not None:
            out[k+'_n']=len(v)
            out[k+'_wins']=sum(t>=cut for t in v)
    out['agreement']=float(.5+.5*abs(np.mean([z['agreement_signed'] for z in rows])))
    return out


def transfer(stats,arms,n):
    summaries=[]
    info={}
    for a in arms:
        for r,c in np.ndindex(2,4):
            block=describe([stats[a,r,c,d] for d in range(24)])
            summaries.append(dict(arm=a,fold=r,panel=COND[c],**block))
            info[a,r,c]=block
    def stable(k):
        return 'H' in arms and all(info['H',r,c][k+'_wins']>=18 for r,c in np.ndindex(2,4))
    def mark(a,r):
        b=info[a,r,3]
        return b['agreement']>=.8 and b['rho_wins']>=18
    basis=stable('opposite') and max(n)<=1
    physical=basis and set('HUT').issubset(arms) and all(mark(a,r)==(a!='T') for a in 'HUT' for r in (0,1))
    extra=[]
    if set('HD').issubset(arms):
        for r in (0,1):
            diff=np.asarray([stats['H',r,3,d]['rho']-stats['D',r,3,d]['rho'] for d in range(24)])
            w,l,p=paired(diff)
            med=float(np.median(diff))
            extra.append(dict(fold=r,median=med,wins=w,losses=l,p=p,passed=int(med>=.05 and p<.05)))
    return summaries,dict(pair_stable=stable('opposite'),single_stable=stable('single'),
        physical=physical,physical_paired=extra,
        physical_increment=physical and len(extra)==2 and all(x['passed'] for x in extra))


def main(check):
    lock=load('s102-lock.json')
    assert lock==dict(events=h('s102-events.npz'),predictions=h('s102-blind.npz'),
                     seal=h('s102-seal.json'),preflight=h('s102-preflight.json'))
    assert load('s102-preflight.json')['scripts']==ident(CODE)
    seal=load('s102-seal.json')
    assert seal['preflight']==lock['preflight'] and seal['truth']==h('s102-truth.json')
    truth=load('s102-truth.json')
    idx=index()
    assert np.array_equal(idx,truth['index'])
    data={}
    stats={}
    rows=[]
    noises=[]
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as z,np.load(ROOT/'s102-blind.npz',allow_pickle=False) as pred:
        arms=[a for a in ARMS if pred[a].size]+['L0']
        for d,r,c in np.ndindex(24,2,5):
            ids=idx[d,c,:,r]
            t=[z[f'{v}_{a}'] for a in ('wh','ac') for v in ids]
            eligible=matched(*t)
            for a in arms[:-1]:
                assert (pred[f'{ids[0]}_{a}'].size>0)==eligible
            if c==4:
                noises.append(dict(draw=d,fold=r,eligible=int(eligible),**{name+str(64*j):len(t[2*j+b]) for b,name in enumerate(('wh','ac')) for j in range(4)}))
                continue
            meta=truth['settings'][d][r]
            assert eligible and all(len(v)==30 and np.max(abs(v-np.array(meta['samples'])*88200))<=35*TICK for v in t)
            y=np.asarray(meta['delays'][c])
            for a in arms:
                v=np.tile(y-y.mean(),(4,1)) if a=='L0' else pred[f'{ids[0]}_{a}']
                assert v.shape==(4,30)
                x=v.mean(0)
                assert len(x)==30 and np.isfinite(x).all()
                l,b,q=lag(x)
                same=float(np.mean(np.sign(x)*np.sign(y)))
                data[a,r,c,d]=[l,b,q,same]
                row=dict(draw=d,fold=r,arm=a,panel=COND[c],L=l,B=b,Q=q,agreement_signed=same,**views(v,y))
                stats[a,r,c,d]=row
                rows.append(row)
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
    view_rows,report=transfer(stats,arms[:-1],n)
    gates.update(report)
    gates['stable_order']=order and gates['pair_stable']
    gates['candidate']=specific and gates['physical']
    reports={'stability.csv':tab(view_rows),'records.csv':tab(rows),'summary.csv':tab(sums),'noise.csv':tab(noises),
             'comparisons.csv':tab(comparisons),'gates.json':encode(gates)}
    for n,v in reports.items():
        put('s102-'+n,v,check)
    summary=dict(lock=h('s102-lock.json'),truth=h('s102-truth.json'),files=ident(['s102-'+n for n in reports]))
    put('s102-ledger.json',encode(summary),check)
    print('PASS S102 registered scores',h('s102-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
