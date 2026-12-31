"""S104 predeclared analysis of the sealed anonymous study projections."""
import sys,itertools,math
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from scipy.stats import binomtest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s104_common import ROOT,ARMS,K,COND,TICK,h,load,inputs,encode,tab,put,ident,index,supported

ALL=ARMS+('L0',)


def lag(x):
    l,r=x[:-1],x[1:]
    L=float(-2*(l@r)/(l@l+r@r))
    B=float(-np.mean(np.sign(l)*np.sign(r)))
    return L,B,B-L


def concordance(x,y):
    s=x@x+y@y
    assert s>0.
    return float(2*(x@y)/s)


def association(x,y):
    v=x-x.mean()
    w=y-y.mean()
    assert np.linalg.norm(v)*np.linalg.norm(w)>0
    return float(abs(v@w)/(np.linalg.norm(v)*np.linalg.norm(w)))


def measure(m,t):
    # m is centered within each placement. t is signed delay in ms.
    assert m.shape in ((4,30),(2,30)) and np.isfinite(m).all()
    single=min(concordance(x,y) for x,y in itertools.combinations(m,2))
    opposite=weakest=None
    if len(m)==4:
        a,b,c,d=m
        opposite=concordance(a+c,b+d)
        weakest=min(opposite,concordance(a+b,c+d),concordance(a+d,b+c))
    p=m.mean(0)
    z=m[0]
    scale=np.sqrt(3*np.mean(z*z))
    assert scale>0 and np.linalg.norm(p)>0
    near=np.abs(z/scale)<=.025
    actual=np.abs(t)<=.125
    result=dict(single=single,opposite=opposite,weakest=weakest,
        energy=float(np.square(m-p).sum()/np.square(m).sum()),norm=float(np.linalg.norm(p)),
        rho=min(association(v,t) for v in m),pooled=association(p,t),
        sign=float(np.mean(np.sign(m)*np.sign(t))),hit=int((near&actual).sum()),
        flagged=int(near.sum()),actual=int(actual.sum()))
    for suffix,x in zip(('mean','zero'),(p,z)):
        for label,val in zip('LBQ',lag(x)):
            result[label+suffix]=val
    return result


def matched(m,t):
    # paired only after the lock. Axis order is law, placement, event.
    x=m-m.mean(axis=-1,keepdims=True)
    y=t-t.mean(axis=-1,keepdims=True)
    y=(y-y.mean(axis=0)).ravel()
    z=(x-x.mean(axis=0)).transpose(1,0,2).reshape(m.shape[1],-1)
    n=np.linalg.norm(z,axis=1)
    b=np.sqrt((x*x).sum(axis=(0,2)))
    e=ratio(float(n@n),float(b@b))
    out=dict(fraction=e,concordance=None,correlation=None,orientation=None,success=0)
    if (n<=1.e-12*b).any() or np.linalg.norm(y)==0:
        return out
    c=min(concordance(u,v) for u,v in itertools.combinations(z,2))
    r=np.array([np.sign(v@y)*association(v,y) for v in z])
    low=float(min(abs(r)))
    sign=int((r>0).all())-int((r<0).all())
    return dict(fraction=e,concordance=c,correlation=low,orientation=sign,
                success=int(c>=.8 and low>=.7 and e>=.25 and sign!=0))


def collect():
    scores_by_law={}
    truth_by_law={}
    paired={}
    results={}
    noise=[]
    with np.load(ROOT/'s104-blind.npz',allow_pickle=False) as pred:
        for bank,ks in K.items():
            idx=index(bank)
            truth=load(f's{bank}-truth.json')
            assert np.array_equal(idx,truth['index'])
            with np.load(ROOT/f's{bank}-events.npz',allow_pickle=False) as z:
                for d,r,c in np.ndindex(24,2,5):
                    group=dict(zip(ks,idx[d,c,:,r]))
                    stamps={(k,a):z[f'{i}_{a}'] for k,i in group.items() for a in ('wh','ac')}
                    for (k,a),v in stamps.items():
                        assert len(v)==pred[f'{bank}_{a}'][group[k]]
                    eligible=bool(supported(list(stamps.values())))
                    scores={a:pred[f'{bank}_{group[0]}_{a}'] for a in ARMS}
                    assert all((v.size>0)==eligible for v in scores.values())
                    if c==4:
                        for k in ks:
                            noise.append(dict(bank=bank,fold=r,draw=d,k=k,
                                wh=len(stamps[k,'wh']),ac=len(stamps[k,'ac']),eligible=int(eligible)))
                        continue
                    meta=truth['settings'][d][r]
                    ticks=np.array(meta['samples'])*88200
                    assert eligible and all(len(v)==30 and abs(ticks-v).max()<=35*TICK for v in stamps.values())
                    t=np.asarray(meta['delays'][c])
                    scores['L0']=np.tile(t-t.mean(),(len(ks),1))
                    truth_by_law[bank,r,d,c]=t
                    for a,m in scores.items():
                        scores_by_law[bank,r,a,d,c]=m
                        results[bank,r,a,COND[c],d]=dict(bank=bank,fold=r,arm=a,panel=COND[c],draw=d,**measure(m,t))
            for d,r in np.ndindex(24,2):
                truth_m=np.stack([truth_by_law[bank,r,d,c] for c in range(4)])
                for a in ALL:
                    pred_m=np.stack([scores_by_law[bank,r,a,d,c] for c in range(4)])
                    paired[bank,r,a,d]=dict(bank=bank,fold=r,arm=a,draw=d,**matched(pred_m,truth_m))
    return results,noise,paired


def med(v):
    return float(np.median(v))


def test(v):
    w=sum(x>0 for x in v)
    l=sum(x<0 for x in v)
    p=float(binomtest(w,w+l,alternative='greater').pvalue) if w+l else 1.
    return w,l,p


def ratio(a,b):
    return a/b if b else None


def analysis(data,noise,paired):
    contrasts=[]
    signs={}
    stats=[]
    lagtests=[]
    checks=[]
    captures=[]
    conditions=[]
    for bank in K:
        for r in range(2):
            matches={}
            stable={}
            physical={}
            calib={}
            order={}
            specific={}
            def samples(a,c):
                return [data[bank,r,a,c,d] for d in range(24)]
            def values(a,c,col):
                return [s[col] for s in samples(a,c)]
            def avg(c,col):
                return float(np.mean(values(a,c,col)))
            for a in ALL:
                group=[paired[bank,r,a,d] for d in range(24)]
                row=dict(bank=bank,fold=r,arm=a)
                for col in ('fraction','concordance','correlation'):
                    vv=[x[col] for x in group if x[col] is not None]
                    row[col]=med(vv) if vv else None
                    row[col+'_n']=len(vv)
                row['oriented']=sum(x['orientation'] in (-1,1) for x in group)
                row['success']=sum(x['success'] for x in group)
                matches[a]=row['success']>=18
                contrasts.append(row)
                stable[a]=True
                for c in 'GCSI':
                    row=dict(bank=bank,fold=r,arm=a,panel=c)
                    for col in ('single','opposite','weakest','energy','norm','rho','pooled'):
                        v=values(a,c,col)
                        row[col]=None if v[0] is None else med(v)
                        if col in ('single','opposite','weakest','rho'):
                            row[col+'_n']=None if v[0] is None else sum(t>=(.70 if col=='rho' else .8) for t in v)
                    row['signed']=avg(c,'sign')
                    row['agreement']=.5+.5*abs(row['signed'])
                    if a=='H' and c=='I':
                        signs[bank,r]=row['signed']
                    for mode in ('mean','zero'):
                        for m in 'LBQ':
                            row[m+mode]=avg(c,m+mode)
                    stats.append(row)
                    stable[a]=stable[a] and row['single_n']>=18 and (bank==99 or row['opposite_n']>=18)
                    if c=='I':
                        physical[a]=row['rho_n']>=18 and row['agreement']>=.80
                hit,flag,actual=[sum(sum(values(a,c,key)) for c in 'GCSI') for key in ('hit','flagged','actual')]
                ppv,tpr=ratio(hit,flag),ratio(hit,actual)
                calib[a]=bool(ppv is not None and tpr is not None and min(ppv,tpr)>=.50)
                captures.append(dict(bank=bank,fold=r,arm=a,hit=hit,flagged=flag,actual=actual,
                    precision=ppv,recall=tpr,resolved=int(calib[a])))
                for mode in ('mean','zero'):
                    L,B,Q=[x+mode for x in 'LBQ']
                    def compare(c):
                        return test([x-y for x,y in zip(values(a,'G',Q),values(a,c,Q))])
                    w,l,p=compare('C')
                    u,v,q=compare('S')
                    ok=(min(avg('G',L),avg('C',L))>=.2 and avg('G',Q)>=.05 and avg('C',Q)<=-.05 and
                        w>=18 and max(abs(avg('I',L)),abs(avg('I',B)))<=.1)
                    alias=avg('S',L)>=.2 and avg('S',Q)>=.05
                    order[a,mode]=ok
                    specific[a,mode]=not alias and u>=18
                    lagtests.append(dict(bank=bank,fold=r,arm=a,view=mode,C_wins=w,C_losses=l,C_p=p,
                        S_wins=u,S_losses=v,S_p=q,order=int(ok),alias=int(alias),specific=int(specific[a,mode])))
            def compare_arms(a,b,col):
                u=values(a,'I',col)
                v=values(b,'I',col)
                delta=[x-y for x,y in zip(u,v)]
                win,loss,p=test(delta)
                result=dict(bank=bank,fold=r,contrast=a+'-'+b,metric=col,
                            median=med(delta),wins=win,losses=loss,p=p,norm_ratio=None)
                if col=='single':
                    result['norm_ratio']=med([x/y for x,y in zip(values(a,'I','norm'),values(b,'I','norm'))])
                checks.append(result)
                return result
            gains=compare_arms('H','P','single')
            compare_arms('H','J','single')
            extra=compare_arms('H','D','rho')
            paired_ok=matches['H'] and matches['U'] and not matches['T']
            n=sum(s['eligible'] for s in noise if s['bank']==bank and s['fold']==r and s['k']==0)
            recovery=physical['H'] and physical['U'] and not physical['T']
            good_lag=all(order[a,m]==(a!='T') for a in ('H','U','L0','T') for m in ('mean','zero'))
            robust=(n<=1 and stable['H'] and gains['median']>=.1 and gains['wins']>=18
                    and gains['norm_ratio']>=.5 and recovery and paired_ok)
            conditions.append(dict(bank=bank,fold=r,eligible_noise=n,stable=stable['H'],
                 gain=gains['median']>=.1 and gains['wins']>=18,retained=gains['norm_ratio']>=.5,
                 physical=recovery,matched=paired_ok,robust=robust,extra=extra['median']>=.05 and extra['p']<.05,
                 order=good_lag,specificity=all(specific[a,m] for a in ('H','U','L0') for m in ('mean','zero')),
                 resolution=calib['H']))
    for row in conditions:
        r=row['fold']
        row['transfer']=signs[102,r]*signs[99,r]>0
        row['robust']=row['robust'] and row['transfer']
    robust=all(x['robust'] for x in conditions)
    gates=dict(coverage=True,by_bank_and_fold=conditions,robust=robust,
               increment=robust and all(x['extra'] for x in conditions),
               candidate=robust and all(x['order'] and x['specificity'] and x['resolution'] for x in conditions))
    return dict(matched=contrasts,summary=stats,order=lagtests,contrasts=checks,resolution=captures),gates


def main(check):
    lock=load('s104-lock.json')
    assert lock['files']==inputs() and lock['predictions']==h('s104-blind.npz')
    data,noise,paired=collect()
    tabs,gates=analysis(data,noise,paired)
    tables=dict(tabs,noise=noise,draws=list(paired.values()),records=list(data.values()))
    outputs={f's104-{n}.csv':tab(rows) for n,rows in tables.items()}
    outputs['s104-gates.json']=encode(gates)
    for n,v in outputs.items():
        put(n,v,check)
    put('s104-ledger.json',encode(dict(lock=h('s104-lock.json'),outputs=ident(outputs))),check)
    print('PASS S104 registered diagnostics',h('s104-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
