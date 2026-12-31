"""Independent S101 replay with modular phases and scalar normal equations."""
import csv,hashlib,json,math,statistics
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
ARMS='HDJKUT'


def read(name):
    return json.loads((ROOT/name).read_bytes())


def digest(name):
    h=hashlib.sha256()
    with (ROOT/name).open('rb') as f:
        for piece in iter(lambda:f.read(2**20),b''):
            h.update(piece)
    return h.hexdigest()


def table(name):
    with (ROOT/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def audit():
    chain=read('s101-ledger.json')
    files={**chain['inputs'],**chain['outputs']}
    assert len(files)==13 and all(digest(n)==v for n,v in files.items())
    assert files['s99-ledger.json']=='013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'
    old=read('s99-ledger.json')
    assert old['lock']==files['s99-lock.json']=='36c513d567acda1339768618babbadb0282340f2f7f823acc41560db03ae0ebb'
    assert old['truth']==files['s99-truth.json']==read('s99-seal.json')['truth']
    assert old['files']['s99-summary.csv']==files['s99-summary.csv']
    lock=read('s99-lock.json')
    assert lock['events']==files['s99-events.npz'] and lock['seal']==files['s99-seal.json']
    assert lock['predictions']==files['s99-blind.npz']=='d579f489ecbba83eef9f278aab740d9c9ac3e41c34a467aaa405f6c31dc14197'


def dot(x,y):
    return math.fsum(float(a)*float(b) for a,b in zip(x,y,strict=True))


def cen(x):
    return np.array(x)-statistics.fmean(x)


def norm(z):
    x=z-z.sum(0)/len(z)
    return x/math.sqrt(np.sum(x*x))


def score(x,y):
    a,b=cen(x),cen(y)
    aa,bb=dot(a,a),dot(b,b)
    if min(aa,bb)>1e-24:
        return dot(a,b)/math.sqrt(aa*bb)


def L(x):
    a=cen(x)
    s=dot(a,a)
    if s>1e-24:
        return -dot(a[:-1],a[1:])/(s-.5*(a[0]**2+a[-1]**2))


def phases(samples,shift):
    p=[math.tau*(((int(z)-24000+shift)*147)%40960)/40960 for z in samples]
    return cen(list(map(math.cos,p))),cen(list(map(math.sin,p)))


def solve(training):
    c,s,y=(np.hstack(z) for z in zip(*training))
    a,b,d=dot(c,c),dot(s,s),dot(c,s)
    v,u=dot(c,y),dot(s,y)
    det=a*b-d*d
    assert det>0.
    return (b*v-d*u)/det,(a*u-d*v)/det


def compare(row,values):
    assert set(row)==set(values)
    for k,x in values.items():
        v=row[k]
        if x is None:
            assert v=='',k
        elif isinstance(x,(int,str)):
            assert str(x)==v,(k,v,x)
        else:
            assert abs(float(v)-x)<1e-7,(k,v,x)


def load_pairs():
    truth=read('s99-truth.json')
    ids=np.random.Generator(np.random.PCG64([26123199,24,91])).permutation(480)
    assert ids.tolist()==np.ravel(truth['index']).tolist()
    predictors,projections={},{}
    with np.load(ROOT/'s99-events.npz',allow_pickle=False) as bank,np.load(ROOT/'s99-blind.npz',allow_pickle=False) as sealed:
        for d,r in np.ndindex(24,2):
            g=np.random.default_rng([26123199,d,100*r+3])
            t=np.cumsum([g.integers(35000,36501),*g.integers(2850,3251,29)])
            assert t.tolist()==truth['settings'][d][r]['samples']
            predictors[d,r]=[phases(t,h) for h in (0,480)]
            k=20*d+12+r
            which=ids[[k,k+2]]
            stamps=[bank[f'{i}_{mode}'] for mode in ('wh','ac') for i in which]
            assert all(len(u)==30 and all(b>a for a,b in zip(u,u[1:])) for u in stamps)
            for s,group in zip(t,zip(*stamps)):
                assert max(group)-min(group)<=98784000
                assert max(abs(int(v)-88200*int(s)) for v in group)<=49392000
            for a in ARMS:
                x,y=[norm(bank[f'{i}_{a}']) for i in which]
                for train in range(2):
                    w=sealed[a][train]
                    assert abs(dot(w,w)-1)<1e-7
                    z=[np.einsum('ij,j->i',m,w) for m in (x,y)]
                    projections[d,r,a,train]=z
                    if r!=train:
                        orig=sealed[f'{which[0]}_{a}']
                        assert max(abs(norm(x+y)@w-orig))<1e-7
                        assert max(abs(norm(z[0]+z[1])-norm(orig)))<1e-7
    return predictors,projections


def row_for(x,y,p,q):
    avg=(x+y)*.5
    pred=(p+q)*.5
    res=avg-pred
    cr=score(y,q)
    ci=score(y,p)
    adv=None if cr is None or ci is None else cr-ci
    delta=score(y-x,q-p)
    both=score(avg,pred)
    a,b=L(avg),L(res)
    ok=all(v is not None and v>=lim for v,lim in [(cr,.5),(adv,.25),(delta,.5),(both,.5)])
    return dict(base=score(x,p),shifted=cr,ignored=ci,difference=delta,pooled=both,advantage=adv,
                orig=a,residual=b,drop=None if a is None or b is None else a-b,passed=int(ok),
                energy=dot(avg,avg),error=dot(res,res))


def summarize(rows):
    out=dict(success=sum(t['passed'] for t in rows),
             explained=1-math.fsum(t['error'] for t in rows)/math.fsum(t['energy'] for t in rows))
    for k in 'orig residual drop base shifted ignored difference pooled advantage'.split():
        values=[v[k] for v in rows if v[k] is not None]
        out['n_'+k]=len(values)
        fn=statistics.fmean if k in ('orig','residual','drop') else statistics.median
        out[k]=fn(values) if values else None
        if k in ('drop','advantage'):
            n=sum(int(x!=0) for x in values)
            w=sum(int(x>0) for x in values)
            out[k+'_wins']=w
            out[k+'_losses']=n-w
            out[k+'_p']=sum(math.comb(n,i) for i in range(w,n+1))/2**n
    out['substantial']=int(out['n_drop']==24 and out['explained']>=.2 and out['drop_wins']>=17 and
                           abs(out['residual'])<=.1 and out['drop']>=.075)
    return out


def main():
    audit()
    C,X=load_pairs()
    raw=table('s101-draws.csv')
    summary=table('s101-summary.csv')
    assert len(raw)==288 and len(summary)==12
    original={(v['arm'],int(v['fold'])):float(v['L']) for v in table('s99-summary.csv') if v['panel']=='I'}
    outcomes={}
    for a in ARMS:
        for test in range(2):
            train=1-test
            alpha,beta=solve([(*C[d,train][0],X[d,train,a,train][0]) for d in range(24)])
            per=[]
            for d in range(24):
                predicted=[alpha*c+beta*s for c,s in C[d,test]]
                stats=row_for(*X[d,test,a,train],*predicted)
                compare(raw.pop(0),dict(arm=a,fold=test,draw=d,**stats))
                per.append(stats)
            block=summarize(per)
            compare(summary.pop(0),dict(arm=a,fold=test,b_cos=alpha,b_sin=beta,**block))
            assert abs(block['orig']-original[a,test])<1e-7
            outcomes[a,test]=block
    controls=all(outcomes[a,r]['success']<2 for a in 'TU' for r in range(2))
    phase=controls and min(outcomes['H',r]['success'] for r in range(2))>=18
    contribution=phase and all(outcomes['H',r]['substantial']==1 for r in range(2))
    assert read('s101-gates.json')==dict(controls=controls,phase=phase,contribution=contribution)
    print('PASS S101 independent modular clocks, 288 rows, 12 fits and all decisions')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(1):
        main()
