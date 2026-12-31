"""S101 cross-recording check of a fixed sampling-grid prediction on S99 I."""
import sys,hashlib,csv,json,io,math
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from scipy.stats import binomtest
ROOT=Path(__file__).resolve().parent
AXES='HDJKUT'
OLS='s99-'
INPUTS=[OLS+v for v in ('truth.json','blind.npz','events.npz','lock.json','seal.json','ledger.json','summary.csv')]
CODE=['s101-plan.md','s101_probe.py','s101_examples.py']
ANCHOR='013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'
CORRS=['base','shifted','ignored','difference','pooled','advantage']


def sha(n):
    with (ROOT/n).open('rb') as f:
        v=hashlib.sha256()
        while block:=f.read(1048576):
            v.update(block)
        return v.hexdigest()


def jsonfile(n):
    return json.loads((ROOT/(OLS+n+'.json')).read_bytes())


def store(n,raw,check):
    if check:
        assert (ROOT/n).read_bytes()==raw
    else:
        with (ROOT/n).open('xb') as f:
            f.write(raw)


def encode(v):
    return (json.dumps(v,indent=1,allow_nan=False)+'\n').encode()


def tab(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def inputs():
    z={n:sha(n) for n in INPUTS+CODE}
    assert z['s99-ledger.json']==ANCHOR
    rec=jsonfile('ledger')
    lock=jsonfile('lock')
    assert rec['lock']==z['s99-lock.json'] and rec['files']['s99-summary.csv']==z['s99-summary.csv']
    assert rec['truth']==z['s99-truth.json']==jsonfile('seal')['truth']
    assert lock['seal']==z['s99-seal.json'] and lock['events']==z['s99-events.npz']
    assert lock['predictions']==z['s99-blind.npz']
    return z


def center(x):
    return x-x.mean(axis=0)


def normalize(x):
    y=center(x)
    f=np.linalg.norm(y)
    assert f>0.
    return y/f


def design(t,j):
    phase=(2*np.pi*147/40960)*(t-24000+160*j)
    return center(np.column_stack((np.cos(phase),np.sin(phase))))


def fit(C,x):
    b,_,rank,_=np.linalg.lstsq(np.vstack(C),np.concatenate(x),rcond=None)
    assert rank==2 and np.isfinite(b).all()
    return b


def corr(x,y):
    v,w=center(x),center(y)
    if min(np.linalg.norm(v),np.linalg.norm(w))<=1e-12:
        return None
    return float(normalize(v)@normalize(w))


def lag(x):
    z=center(x)
    if np.linalg.norm(z)<=1e-12:
        return None
    a,b=z[:-1],z[1:]
    return float(-2*(a@b)/(a@a+b@b))


def diagnose(x0,x3,q0,q3):
    x=(x0+x3)/2
    residual=x-(q0+q3)/2
    shift,ignored=corr(x3,q3),corr(x3,q0)
    change=corr(x3-x0,q3-q0)
    pooled=corr(x,(q0+q3)/2)
    advantage=None if shift is None or ignored is None else shift-ignored
    a,b=lag(x),lag(residual)
    good=None not in (shift,advantage,change,pooled) and shift>=.50 and advantage>=.25 and change>=.50 and pooled>=.50
    return dict(base=corr(x0,q0),shifted=shift,ignored=ignored,difference=change,pooled=pooled,advantage=advantage,
                passed=int(good),orig=a,residual=b,drop=a-b if a is not None and b is not None else None,
                energy=float(x@x),error=float(residual@residual))


def sign(rows,name):
    vals=[x[name] for x in rows if x[name] is not None]
    yes=sum(x>0 for x in vals)
    no=sum(x<0 for x in vals)
    p=float(binomtest(yes,yes+no,alternative='greater').pvalue) if yes+no else 1.
    return {name+'_wins':yes,name+'_losses':no,name+'_p':p}


def summarize(rows):
    def values(n):
        return [v[n] for v in rows if v[n] is not None]
    ratio=1-sum(values('error'))/sum(values('energy'))
    out=dict(success=sum(values('passed')),explained=ratio)
    for k in CORRS:
        vals=values(k)
        out[k]=float(np.median(vals)) if vals else None
        out['n_'+k]=len(vals)
    for k in ('orig','residual','drop'):
        v=values(k)
        out[k]=float(np.mean(v)) if v else None
        out['n_'+k]=len(v)
    out.update(sign(rows,'advantage'))
    out.update(sign(rows,'drop'))
    out['substantial']=int(out['n_drop']==24 and ratio>=.20 and out['drop']>=.075 and
                           abs(out['residual'])<=.1 and out['drop_wins']>=17)
    return out


def main(check):
    hashes=inputs()
    if not check:
        store('s101-start.json',encode(hashes),False)
    truth=jsonfile('truth')
    idx=np.random.default_rng([26123199,24,91]).permutation(480).reshape(24,5,2,2)
    assert np.array_equal(idx,truth['index'])
    with (ROOT/'s99-summary.csv').open() as f:
        original={(row['arm'],int(row['fold'])):float(row['L']) for row in csv.DictReader(f) if row['panel']=='I'}
    axes={}
    bank={}
    clock={}
    archive={}
    with np.load(ROOT/'s99-events.npz',allow_pickle=False) as ev,np.load(ROOT/'s99-blind.npz',allow_pickle=False) as pred:
        for a in AXES:
            axes[a]=pred[a]
            assert axes[a].shape[0]==2 and np.allclose(np.linalg.norm(axes[a],axis=1),1)
        for d,r in np.ndindex(24,2):
            ids=idx[d,3,:,r]
            t=np.asarray(truth['settings'][d][r]['samples'])
            times=np.stack([ev[f'{i}_{a}'] for i in ids for a in ('wh','ac')])
            assert times.shape==(4,30) and np.all(np.diff(times)>0)
            assert np.ptp(times,axis=0).max()<=98784000 and abs(times-t*88200).max()<=49392000
            clock[d,r]=[design(t,j) for j in (0,3)]
            for a in AXES:
                z=np.stack([normalize(ev[f'{i}_{a}']) for i in ids])
                bank[d,r,a]=z
                observed=normalize(z.mean(0))@axes[a][1-r]
                archived=pred[f'{ids[0]}_{a}']
                assert np.max(abs(observed-archived))<1.e-7
                archive[d,r,a]=archived
    rows=[]
    summary=[]
    for a in AXES:
        for r in (0,1):
            t=1-r
            w=axes[a][t]
            b=fit([clock[d,t][0] for d in range(24)],[bank[d,t,a][0]@w for d in range(24)])
            part=[]
            for d in range(24):
                x0,x3=bank[d,r,a]@w
                assert np.max(abs(normalize(x0+x3)-normalize(archive[d,r,a])))<1e-7
                q0,q3=[matrix@b for matrix in clock[d,r]]
                part.append(dict(arm=a,fold=r,draw=d,**diagnose(x0,x3,q0,q3)))
            rows.extend(part)
            out=summarize(part)
            assert abs(out['orig']-original[a,r])<1e-7
            summary.append(dict(arm=a,fold=r,b_cos=float(b[0]),b_sin=float(b[1]),**out))
    h=[v for v in summary if v['arm']=='H']
    control=max(v['success'] for v in summary if v['arm'] in 'UT')<=1
    phase=control and all(v['success']>=18 for v in h)
    gates=dict(controls=control,phase=phase,contribution=phase and all(v['substantial'] for v in h))
    reports={'s101-draws.csv':tab(rows),'s101-summary.csv':tab(summary),'s101-gates.json':encode(gates)}
    for name,data in reports.items():
        store(name,data,check)
    assert hashes==inputs()
    store('s101-ledger.json',encode(dict(inputs=hashes,outputs={n:sha(n) for n in reports})),check)
    print('PASS S101 registered diagnostic',sha('s101-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
