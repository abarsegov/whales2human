"""S109 continuous-template decomposition on archived S108 matrices only."""
import csv,hashlib,io,json,math,sys,time
from pathlib import Path
import numpy as np
from scipy.special import ndtr,ndtri
from scipy.integrate import quad
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
ARMS=tuple('FPQDJKGTU')+('linear','smooth40','step','smooth400')
SUP=('all','five')
BANKS={102:4,99:2}
DIM=405
KEYS=('total','linear','extra','residual','direction')
METRICS=('min_us','near','s_norm','cosine','res_bound','remaining','low','ratio')
SOURCES=['s109-plan.md','s109_score.py','s109_examples.py','s109_verify.py']
LEDGER='9837951023685dd9d940f0cb495c6b3fab47bbaac3da56f77974cd6ec046a9a3'


def digest(n):
    g=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        while b:=f.read(2**20):
            g.update(b)
    return g.hexdigest()


def read(n):
    return json.loads((ROOT/n).read_bytes())


def table(n):
    return list(csv.DictReader((ROOT/n).read_text().splitlines()))


def encode(x):
    return (json.dumps(x,indent=1,allow_nan=False)+'\n').encode()


def tab(rows):
    o=io.StringIO()
    w=csv.DictWriter(o,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return o.getvalue().encode()


def output(name,buf,check):
    if check:
        assert (ROOT/name).read_bytes()==buf,name
    else:
        with (ROOT/name).open('xb') as fp:
            fp.write(buf)


def pins():
    ref=read('s108-ledger.json')
    old=read('s108-lock.json')
    kv={'s108-ledger.json':LEDGER,'s108-lock.json':ref['lock'],'s108-blind.npz':old['grams']}
    for n in ['s108-noise.csv','s108-signs.csv','s108-gates.json']:
        kv[n]=ref['outputs'][n]
    for n in ['s99-truth.json','s102-truth.json']:
        kv[n]=old['files'][n]
    assert all(digest(n)==s for n,s in kv.items())
    stop=read('s108-gates.json')
    assert stop['coverage'] and stop['quiet'] and not stop['residual_geometry'] and not stop['codec_increment']
    noise=table('s108-noise.csv')
    assert len(noise)==288 and all(int(z['eligible'])==0 for z in noise)
    return {**kv,**{n:digest(n) for n in SOURCES}}


def center(a):
    m=np.array(a,dtype=float,copy=True)
    assert m.shape[-2:]==(30,30) and np.isfinite(m).all()
    assert np.allclose(m,m.swapaxes(-1,-2),atol=1e-9,rtol=1e-9)
    i=np.arange(30)
    m[...,i,i]=0.
    r=m.sum(axis=-1)
    m-=(r[...,None,:]+r[..., :,None])/28
    m+=r.sum(axis=-1)[...,None,None]/(29*28)
    m[...,i,i]=0.
    return m.reshape(m.shape[:-2]+(900,))


def unit(a):
    size=np.linalg.norm(a,axis=-1,keepdims=True)
    assert np.isfinite(size).all() and np.min(size)>1.e-12
    return a/size


def parts(x):
    assert x.shape==(30,) and np.all((abs(x)>0)&(abs(x)<=1))
    t=np.tanh(40*x)
    z=np.sign(x)
    u=np.tanh(400*x)
    def prod(y):
        return center(np.outer(y,y))
    l,h,s,v=map(prod,(x,t,z,u))
    s/=math.sqrt(870)
    m=center(np.outer(x,t)+np.outer(t,x))
    design=unit(np.stack((l,m,h))).T
    sv=np.linalg.svd(design,compute_uv=False)
    ratio=sv[-1]/sv[0]
    assert ratio>1.e-9
    q,_=np.linalg.qr(design)
    a=q[:,0]*(q[:,0]@s)
    b=q[:,1:]@(q[:,1:].T@s)
    r=s-a-b
    rho=np.linalg.norm(r)
    n=np.linalg.norm(s)
    assert n>1.e-12 and n<=1+1.e-10 and np.max(abs(design.T@r))<1.e-10
    assert abs(a@b)<1.e-10 and abs(a@a+b@b+r@r-n*n)<1.e-10
    low=rho<=1.e-10
    contrasts=np.stack([s,a,b,r,np.zeros_like(r) if low else r/rho])
    ideals=unit(np.stack([l,h,s,v]))
    scores=ideals@contrasts.T
    assert np.max(abs(scores[:2,3]))<1.e-10 and abs(scores[2,3]-rho**2/n)<1.e-10
    assert np.allclose(scores[:,0],scores[:,1:4].sum(1),rtol=0,atol=1.e-10)
    facts=dict(min_us=float(abs(x).min()*5000),near=int((abs(x)<=.025).sum()),s_norm=float(n),
               cosine=float(ideals[1]@ideals[2]),res_bound=float(rho),
               remaining=float((rho/n)**2),low=int(low),ratio=float(ratio))
    assert -1-1.e-12<=facts['cosine']<=1+1.e-12
    return contrasts,ideals,facts


def evaluate(raw,x):
    target,controls,design=parts(x)
    w=center(raw)
    assert np.all(np.linalg.norm(w,axis=-1)>1.e-12*np.linalg.norm(raw,axis=(-1,-2)))
    # Normalize by placement, then average without renormalization.
    folds=unit(w).mean(0)
    assert folds.shape==(2,9,900)
    observed=np.concatenate([folds,np.broadcast_to(controls,(2,4,900))],axis=1)
    vals=observed@target.T
    assert np.isfinite(vals).all() and abs(vals).max()<=1+1.e-10
    assert abs(vals[...,0]-vals[...,1:4].sum(-1)).max()<1.e-10
    assert abs(vals[...,3]).max()<=design['res_bound']+1.e-10
    return vals,design


def bank_paths(p,b,k):
    truth=read(f's{b}-truth.json')
    seed=int('261231'+str(b))
    ids=np.random.default_rng([seed,24,91]).permutation(240*k).reshape(24,5,k,2)
    assert np.array_equal(ids,truth['index'])
    mask=p[f'valid{b}']
    assert mask[ids[:,:4]].all() and not mask[ids[:,4]].any()
    assert np.isin(p[f'size{b}'][mask],[5,6]).all()
    assert all((p[f'{key}{b}'][mask]==30).all() for key in ('wh','ac'))
    matrices=p[f'gram{b}']
    assert matrices.shape==(240*k,2,9,30,30)
    info=[]
    vals=np.empty((24,2,2,13,5))
    for d,r in np.ndindex(24,2):
        x=np.array(truth['settings'][d][r]['delays'][3])/5
        regen=np.random.default_rng([seed,d,100*r+7]).uniform(-1,1,30)
        assert np.max(abs(x-regen))<1.e-12
        vals[d,r],facts=evaluate(matrices[ids[d,3,:,r]],x)
        info.append(dict(bank=b,draw=d,path=r,**facts))
    return vals,info


def summarize(data):
    draws=data.mean(1)
    assert draws.shape==(24,2,13,5)
    diff=draws[:,:,1:2]-draws[:,:,4:5]
    return np.concatenate([draws,diff],axis=2)


def record(a):
    assert a.shape==(24,5)
    y=a[:,3]
    loo=(y.sum()-y)/23
    mean=dict(zip(KEYS,map(float,a.mean(0))))
    wins=int((y>1.e-10).sum())
    return dict(**mean,wins=wins,loo_low=float(loo.min()),loo_high=float(loo.max()),
                flag=int(mean['residual']>=.005 and wins>=18))


def decision(rows):
    assert len(rows)==56
    gates=[]
    for b in BANKS:
        for s in SUP:
            flags={v['arm']:bool(v['flag']) for v in rows if v['bank']==b and v['support']==s}
            assert len(flags)==14
            control=flags['step'] and not any(flags[a] for a in ['linear','smooth40','G','T'])
            gates.append(dict(bank=b,support=s,controls=control,primary=flags['P'],
                              contrast=flags['P-J'],steep=flags['smooth400']))
    good=all(z['controls'] for z in gates)
    found=good and all(z['primary'] for z in gates)
    return dict(cells=gates,controls=good,qualifies=found,
                increment=found and all(z['contrast'] for z in gates),
                continuous_counterexample=all(z['steep'] for z in gates))


def oracle(b,facts):
    assert len(facts)==48
    c=np.array([v['cosine'] for v in facts])
    out=[]
    for obs,m in [('full',2*(1-c)),('scalar',(1-c)**2)]:
        rate=math.sqrt(DIM*float(m.sum()))
        assert rate>0
        for level in (.03,.1,1.):
            out.append(dict(bank=b,observation=obs,strength=level,separation=level*rate,
                            power=float(ndtr(level*rate-ndtri(.95))),need80=float((ndtri(.95)+ndtri(.8))/rate)))
    return out


def reference():
    formula=(math.log(math.cosh(40))/40)**2/(1-math.tanh(40)/40)
    a,b=[quad(lambda x:math.tanh(40*x)**j,0,1,epsabs=1e-13,epsrel=1e-13)[0] for j in (1,2)]
    assert abs(a*a/b-formula)<1.e-12
    return formula

def main(check):
    start=time.process_time()
    files=pins()
    output('s109-lock.json',encode(files),check)
    previous={(int(r['bank']),r['support'],r['arm']):float(r['stat']) for r in table('s108-signs.csv')}
    assert len(previous)==36
    paths,results,records,designs,powers,overview=[],[],[],[],[],[]
    with np.load(ROOT/'s108-blind.npz',allow_pickle=False) as p:
        for b,k in BANKS.items():
            data,facts=bank_paths(p,b,k)
            designs+=facts
            powers+=oracle(b,facts)
            for key in METRICS:
                col=[f[key] for f in facts]
                overview.append(dict(bank=b,metric=key,minimum=min(col),median=float(np.median(col)),
                                     mean=float(np.mean(col)),maximum=max(col),total=float(sum(col))))
            for d,r,j,h in np.ndindex(24,2,2,13):
                paths.append(dict(bank=b,draw=d,path=r,support=SUP[j],arm=ARMS[h],
                                  **dict(zip(KEYS,data[d,r,j,h]))))
            grouped=summarize(data)
            for j,s in enumerate(SUP):
                for h,arm in enumerate(ARMS+('P-J',)):
                    line=grouped[:,j,h]
                    for d,item in enumerate(line):
                        records.append(dict(bank=b,support=s,arm=arm,draw=d,**dict(zip(KEYS,item))))
                    row=record(line)
                    if h<9:
                        assert abs(row['total']-previous.pop((b,s,arm)))<1.e-10
                    results.append(dict(bank=b,support=s,arm=arm,**row))
    assert not previous and len(paths)==2496 and len(records)==1344 and len(designs)==96
    gates=decision(results)
    gates['population_cosine']=reference()
    tables=dict(paths=paths,draws=records,summary=results,design=designs,overview=overview,oracle=powers)
    names={}
    for name,rows in tables.items():
        content=tab(rows)
        assert not any(y in content for y in (b',nan',b',inf',b',-inf'))
        names['s109-'+name+'.csv']=content
    names['s109-gates.json']=encode(gates)
    for n,buf in names.items():
        output(n,buf,check)
    assert pins()==files
    ledger=dict(lock=digest('s109-lock.json'),outputs={n:digest(n) for n in names})
    output('s109-ledger.json',encode(ledger),check)
    cpu=time.process_time()-start
    assert cpu<600
    print('PASS S109 decomposition',digest('s109-ledger.json'),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
