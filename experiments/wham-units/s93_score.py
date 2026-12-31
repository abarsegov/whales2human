"""S93. Evaluation is allowed only after the independent feature lock."""
import sys
import io
import csv
from pathlib import Path
import numpy as np
from scipy.stats import beta
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s93_lock import LOCK,DATA,S,ARMS,DETECTOR,read,sha,bind,chain,index,put,packed

UP,DOWN=np.indices((8,8))
DIAG=UP==DOWN
SAME=UP%2==DOWN%2
WHOLE=SAME & (abs(UP-DOWN)==4)
FRAC=SAME & ~WHOLE & ~DIAG
CROSS=~SAME
MASKS={'all':np.ones((8,8),bool),'diagonal':DIAG,'whole':WHOLE,'fractional':FRAC,'cross':CROSS}
assert [m.sum() for m in MASKS.values()]==[64,8,8,16,32]
LABEL=ROOT/'s89-truth.json'


def checked(d,meta,peaks):
    def rng(s):
        return np.random.default_rng([26123089,d,s])
    b=np.r_[[1/1024]*7,np.arange(1,16,2)/30]
    u=rng(1).permutation(np.r_[-b,b])
    inv=[]
    for r in range(2):
        ids=rng(2).permutation(30) if r else np.arange(30)
        g=rng(3+100*r)
        t=g.integers(35000,36501)+np.r_[0,g.integers(2850,3251,29).cumsum()]
        assert meta[d][r]==dict(u=u.tolist(),ids=ids.tolist(),samples=t.tolist())
        assert np.all(abs(peaks[d,:,:,r::2]-t*S)<=560*S)
        inv.append(np.argsort(ids))
    return u,inv


def gate(delta,mask):
    # delta shape (pairs, 8 inner views, 8 outer views)
    a=delta[:,mask]
    strict=int((a>0).all(axis=1).sum())
    score=2*(a>0).sum(axis=0)+(a==0).sum(axis=0)
    worst=int(score.min())
    ok=int(worst*2>=3*len(a) and strict*2>=len(a))
    return ok,worst,strict


def row(x,u):
    inner=abs(u)==1/1024
    a,b=np.where(inner[:,None] & ~inner[None,:])
    assert len(a)==224
    all_d=x[:,b].T[:,None,:]-x[:,a].T[:,:,None]
    d=all_d[(u[a]*u[b])>0]
    assert len(d)==112
    good,worst,n=gate(d,MASKS['all'])
    same,_,_=gate(d,DIAG)
    both,_,_=gate(all_d,MASKS['all'])
    scores=2*(d>0).sum(0)+(d==0).sum(0)
    return dict(passed=good,min2=worst,strict=n,diag_pass=same,all_signs=both,
                perfect=int(all_d.min()>0),ties=int((d==0).sum()),
                **{k:int(scores[m].sum()) for k,m in MASKS.items()},
                **{f'k{k}':int(scores.diagonal()[j*2:j*2+2].sum()) for j,k in enumerate((0,3,256,259))})


def csvbytes(rows):
    stream=io.StringIO()
    w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue().encode()


def summarize(a,c,rows,zero):
    subset=[t for t in rows if t['arm']==a and t['panel']==c]
    assert len(subset)==24
    def total(n):
        return sum(t[n] for t in subset)
    def avg(n,m):
        return round(total(n)/(24*224*m),8)
    return dict(arm=a,panel=c,passed=total('passed'),
                auc_pass=sum(int(t['min2']>=168) for t in subset),
                strict_pass=sum(int(t['strict']>=56) for t in subset),
                diag_pass=total('diag_pass'),all_signs=total('all_signs'),perfect=total('perfect'),
                mean_min=avg('min2',1),mean_strict=round(total('strict')/24,6),
                ties=total('ties'),zero_weights=zero,
                **{n:avg(n,int(m.sum())) for n,m in MASKS.items()},
                reverse=round(1-total('all')/(24*224*64),8),
                **{f'k{k}':avg(f'k{k}',2) for k in (0,3,256,259)})


def evaluate():
    seal,_=chain()
    assert read(LOCK.name)==bind()
    assert sha(LABEL)==seal['truth']
    truth=read(LABEL.name)
    assert np.array_equal(index(),truth['index'])
    with np.load(DATA,allow_pickle=False) as z:
        q,peaks,counts,powers=[z[n] for n in ('q','peaks','counts','powers')]
    rows=[]
    for d in range(24):
        u,inv=checked(d,truth['settings'],peaks)
        for i,a in enumerate(ARMS):
            for j,c in enumerate('PBS'):
                x=np.stack([q[d,i,j,v,inv[v%2]] for v in range(8)])
                rows.append(dict(draw=d,arm=a,panel=c,**row(x,u)))
    noise={}
    for m,det in enumerate(('wh','ac')):
        ns=counts[:,m,3]
        noise[det]=dict(minimum=int(ns.min()),maximum=int(ns.max()),total=int(ns.sum()),
                        views30=int((ns>=30).sum()),draws=int((ns>=30).all(1).sum()))
    summaries=[]
    results={}
    for i,a in enumerate(ARMS):
        ts=[summarize(a,c,rows,int((powers[:,i,j].sum(-1)==0).sum()) if i<4 else 0)
            for j,c in enumerate('PBS')]
        summaries.extend(ts)
        p,b,s=[x['passed'] for x in ts]
        lo=float(beta.ppf(.05,p,25-p)) if p else 0.
        n=noise[('wh','ac')[DETECTOR[i]]]['draws']
        results[a]=dict(P=p,B=b,S=s,N=n,lower95=round(lo,9),
                        numerical=bool(p>=20 and lo>.5 and max(b,s,n)<=1))
    cal=results['U']['numerical']
    phase=max(results['W']['P'],results['A']['P'])<20
    output=dict(noise=noise,arms=results,calibration=cal,phase_safeguard=phase,
                supported=bool(cal and phase and results['H']['numerical']))
    return {'s93-draws.csv':csvbytes(rows),'s93-summary.csv':csvbytes(summaries),
            's93-gates.json':packed(output)}


def main(check):
    reports=evaluate()
    for n,b in reports.items():
        put(ROOT/n,b,check)
    out=packed(dict(lock=sha(LOCK),truth=sha(LABEL),files={n:sha(ROOT/n) for n in reports}))
    put(ROOT/'s93-ledger.json',out,check)
    print('PASS S93 scored 576 draw rows',sha(ROOT/'s93-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions and optional --check')
    main(len(sys.argv)>1)
