"""S109 audit using 435 unordered observations and direct mean vectors."""
from pathlib import Path
from decimal import Decimal
import csv,hashlib,itertools,json,math,statistics as st,sys,time
import numpy as np
from threadpoolctl import threadpool_limits

BASE=Path(__file__).resolve().parent
LABELS=list('FPQDJKGTU')+['linear','smooth40','step','smooth400']
VALUES='total linear extra residual direction'.split()
SUPPORT=('all','five')
SEEDS={102:261231102,99:26123199}
I,J=np.triu_indices(30,1)
X=np.eye(30)[I]+np.eye(30)[J]
E=np.eye(len(I))-X@np.linalg.solve(X.T@X,X.T)
D=len(I)-np.linalg.matrix_rank(X)
assert D==405 and np.max(abs(E@E-E))<1e-12
WORST=0.


def sha(name):
    h=hashlib.sha256()
    with (BASE/name).open('rb') as fp:
        for z in iter(lambda:fp.read(4194304),b''):
            h.update(z)
    return h.hexdigest()


def obj(n):
    return json.loads((BASE/n).read_bytes())


def rows(n):
    return list(csv.DictReader((BASE/n).read_text().splitlines()))


def verify(row,**ref):
    global WORST
    assert set(row)==set(ref)
    for k,v in ref.items():
        if isinstance(v,str):
            assert row[k]==v
        elif isinstance(v,(int,np.integer)):
            assert Decimal(row[k])==int(v)
        else:
            err=abs(float(row[k])-v)
            assert err<1.e-7,(k,v,row[k],err)
            WORST=max(WORST,err)


def integrity():
    h=obj('s109-lock.json')
    a=obj('s109-ledger.json')
    assert a['lock']==sha('s109-lock.json') and len(a['outputs'])==7 and len(h)==12
    for n,v in {**h,**a['outputs']}.items():
        assert sha(n)==v
    assert h['s108-ledger.json']=='9837951023685dd9d940f0cb495c6b3fab47bbaac3da56f77974cd6ec046a9a3'
    old=obj('s108-ledger.json')
    assert old['lock']==h['s108-lock.json']
    k=obj('s108-lock.json')
    assert k['grams']==h['s108-blind.npz']
    for b in SEEDS:
        f=f's{b}-truth.json'
        assert k['files'][f]==h[f]
    for f in ('s108-signs.csv','s108-noise.csv','s108-gates.json'):
        assert old['outputs'][f]==h[f]
    assert len(rows('s108-noise.csv'))==288 and not any(int(v['eligible']) for v in rows('s108-noise.csv'))
    assert obj('s108-gates.json')['quiet'] and obj('s108-gates.json')['coverage']


def norm(a):
    return math.sqrt(float(a@a))


def normalize(a):
    assert norm(a)>1.e-12
    return a/norm(a)


def direct(x):
    def transform(w):
        return E@(w[I]*w[J])
    z=np.where(x>0,1.,-1.)
    u=np.array([math.tanh(40*v) for v in x])
    fast=np.array([math.tanh(400*v) for v in x])
    l=transform(x)
    h=transform(u)
    s=transform(z)/math.sqrt(435)
    v=transform(x+u)-l-h
    design=np.column_stack([normalize(l),normalize(v),normalize(h)])
    coefs,_,rank,sv=np.linalg.lstsq(design,s,rcond=None)
    assert rank==3 and sv[2]>1e-9*sv[0]
    linear=l*((s@l)/(l@l))
    allfit=design@coefs
    tail=s-allfit
    r=norm(tail)
    targets=np.stack([s,linear,allfit-linear,tail,tail/r if r>1e-10 else np.zeros(435)])
    ideals=np.stack([normalize(w) for w in (l,h,s,transform(fast))])
    delta=ideals[2]-ideals[1]
    cos=1-.5*norm(delta)**2
    facts=dict(min_us=5000*min(abs(x)),near=sum(int(abs(y)*5000<=125) for y in x),s_norm=norm(s),
               cosine=cos,res_bound=r,remaining=(r/norm(s))**2,low=int(r<=1e-10),ratio=sv[2]/sv[0])
    return targets,ideals,facts,(norm(delta),float(delta@ideals[2]))


def audit_bank(bank,z,book,prior):
    k=4 if bank==102 else 2
    seed=SEEDS[bank]
    raw=z[f'gram{bank}']
    m=obj(f's{bank}-truth.json')
    perm=np.random.Generator(np.random.PCG64([seed,24,91])).permutation(240*k)
    assert np.array_equal(perm,np.ravel(m['index']))
    valid=z[f'valid{bank}']
    assert int(valid.sum())==192*k
    out={}
    metrics=[]
    gaps=[]
    for d,r in itertools.product(range(24),range(2)):
        bits=np.random.PCG64([seed,d,100*r+7]).random_raw(30)
        x=np.array([(int(a)>>11)*2.**-52-1 for a in bits])
        assert max(abs(5*x-m['settings'][d][r]['delays'][3]))<1e-12
        target,ideal,facts,gap=direct(x)
        verify(next(book['design']),bank=bank,draw=d,path=r,**facts)
        metrics.append(facts)
        gaps.append(gap)
        pos=2*k*(5*d+3)+r
        locs=[perm[pos+2*j] for j in range(k)]
        assert valid[locs].all()
        arr=raw[locs]
        pairs=(arr[...,I,J]+arr[...,J,I])/2
        edge=pairs@E
        lengths=np.sqrt(np.square(edge).sum(-1,keepdims=True))
        assert np.min(lengths)>1.e-12
        scaled=edge/lengths
        for j,s in enumerate(SUPPORT):
            scores=np.vstack([(scaled[:,j]@target.T).mean(axis=0),ideal@target.T])
            for arm,vals in zip(LABELS,scores):
                verify(next(book['paths']),bank=bank,draw=d,path=r,support=s,arm=arm,**dict(zip(VALUES,vals)))
                out[d,r,s,arm]=vals
            out[d,r,s,'P-J']=out[d,r,s,'P']-out[d,r,s,'J']
    for key in metrics[0]:
        col=[a[key] for a in metrics]
        verify(next(book['overview']),bank=bank,metric=key,minimum=min(col),median=st.median(col),
               mean=st.mean(col),maximum=max(col),total=math.fsum(col))
    normal=st.NormalDist()
    cut=normal.inv_cdf(.95)
    for obs,g in zip(('full','scalar'),zip(*gaps)):
        scale=math.sqrt(D*math.fsum(v*v for v in g))
        for strength in [.03,.1,1.]:
            gap=strength*scale
            p=1-normal.cdf(cut-gap)
            verify(next(book['oracle']),bank=bank,observation=obs,strength=strength,separation=gap,
                   power=p,need80=(cut-normal.inv_cdf(.2))/scale)
    flags={}
    for s in SUPPORT:
        for label in LABELS+['P-J']:
            items=[]
            for d in range(24):
                vec=.5*(out[d,0,s,label]+out[d,1,s,label])
                items.append(vec)
                verify(next(book['draws']),bank=bank,support=s,arm=label,draw=d,**dict(zip(VALUES,vec)))
            stats={a:st.mean(col) for a,col in zip(VALUES,zip(*items))}
            if label in LABELS[:9]:
                assert abs(stats['total']-prior.pop((bank,s,label)))<1e-7
            v=[y[3] for y in items]
            lo=[st.mean(v[:i]+v[i+1:]) for i in range(24)]
            wins=sum(1 for x in v if x>1e-10)
            yes=bool(wins>=18 and st.mean(v)>=.005)
            verify(next(book['summary']),bank=bank,support=s,arm=label,**stats,
                   wins=wins,loo_low=min(lo),loo_high=max(lo),flag=int(yes))
            flags[s,label]=yes
    return [dict(bank=bank,support=s,controls=flags[s,'step'] and
                 not any(flags[s,a] for a in ['linear','smooth40','G','T']),
                 primary=flags[s,'P'],contrast=flags[s,'P-J'],steep=flags[s,'smooth400']) for s in SUPPORT]


def main():
    start=time.process_time()
    integrity()
    book={k:iter(rows('s109-'+k+'.csv')) for k in ('paths','draws','summary','design','overview','oracle')}
    prior={(int(z['bank']),z['support'],z['arm']):float(z['stat']) for z in rows('s108-signs.csv')}
    assert len(prior)==36
    cells=[]
    with np.load(BASE/'s108-blind.npz',allow_pickle=False) as z:
        for b in SEEDS:
            cells.extend(audit_bank(b,z,book,prior))
    assert not prior and all(next(it,None) is None for it in book.values())
    gates=obj('s109-gates.json')
    u,w=np.polynomial.legendre.leggauss(180)
    t=np.tanh(20*(u+1))
    assert abs(gates.pop('population_cosine')-(t@w/2)**2/((t*t)@w/2))<1e-10
    ok=all(c['controls'] for c in cells)
    pos=ok and all(c['primary'] for c in cells)
    assert gates==dict(cells=cells,controls=ok,qualifies=pos,
                       increment=pos and all(c['contrast'] for c in cells),
                       continuous_counterexample=all(c['steep'] for c in cells))
    cpu=time.process_time()-start
    assert cpu<600
    print('PASS S109 independent edges, 96 paths, 36 S108 means, 56 summaries, 12 power cases, gates. Worst',WORST,'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main()
