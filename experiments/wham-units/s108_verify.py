"""Independent S108 regeneration, upper-triangle regression and metric verification."""
from pathlib import Path
import sys,csv,math,json,hashlib,itertools,statistics as st
import numpy as np
from threadpoolctl import threadpool_limits
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
C='GCSIN'
ARMS='FPQDJKGTU'
SEEDS={102:261231102,99:26123199}
PLACEMENTS={102:[0,64,128,192],99:[0,3]}


def read(n):
    return json.loads((ROOT/n).read_bytes())


def table(name):
    with (ROOT/f's108-{name}.csv').open() as f:
        return list(csv.DictReader(f))


def sha(name):
    h=hashlib.sha256()
    with (ROOT/name).open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):
            h.update(block)
    return h.hexdigest()


def check_files():
    ledger=read('s108-ledger.json')
    lock=read('s108-lock.json')
    assert ledger['lock']==sha('s108-lock.json')
    assert lock['grams']==sha('s108-blind.npz')
    files=lock['files']
    assert len(files)==18 and len(ledger['outputs'])==6
    audit=read('s108-framecheck.json')
    assert audit['code']==sha('s108_framecheck.py') and audit['grams']==lock['grams']
    assert audit['rows']==20736 and audit['worst']<=1.e-7
    for n,v in {**ledger['outputs'],**files}.items():
        assert v==sha(n),n
    assert files['s102-stop.json']=='bba58ea54ae189cbe6545bc123a1e838f41ae35d82f2b314c80d54b5470130e5'
    assert read('s102-stop.json')['registered_result']=='STOP'
    assert files['s102-ledger.json']=='77b62db8b1ab045461d180a0d10a5e892617c0b3ae0115346b90a5c4383d58d2'
    assert files['s99-ledger.json']=='013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'
    digests=[]
    for b in SEEDS:
        p=f's{b}-'
        l,k,s,t=[read(p+v+'.json') for v in ('ledger','lock','seal','preflight')]
        assert l['lock']==files[p+'lock.json']
        assert k['events']==files[p+'events.npz'] and k['seal']==files[p+'seal.json']
        assert s['truth']==l['truth']==files[p+'truth.json']
        assert s['preflight']==k['preflight']==files[p+'preflight.json']
        digests+=t['pairs']+t['engineering']
    assert len(digests)==1446 and all(len(set(q))==1446 for q in zip(*digests))
    return True


@lru_cache(None)
def MOMENTS():
    t,w=np.polynomial.legendre.leggauss(160)
    x=(t+1)/2
    z=np.tanh(40*x)
    a,b=np.linalg.solve([[w@z/2,.5],[(w*x)@z/2,1/3]],[1.,.5])
    return float(a),float(b),None,None


def targets(b,d,r):
    def gen(stream):
        return np.random.Generator(np.random.PCG64([SEEDS[b],d,100*r+stream]))
    A,B,_,_=MOMENTS()
    def f(v):
        return A*math.tanh(40*v)+B*v
    g=gen(1)
    signs=[]
    previous=1.
    for i in range(30):
        if g.random() < (.9 if i else .5):
            previous=-previous
        signs.append(previous)
    step=[s*g.random() for s in signs]
    g=gen(2)
    rho=(1-math.sqrt(5))/2
    z=g.standard_normal()
    c=[math.erf(z/math.sqrt(2))]
    for j in range(29):
        z=rho*z+math.sqrt(1-rho*rho)*g.standard_normal()
        c.append(math.erf(z/math.sqrt(2)))
    g=gen(4)
    s=[2*g.random()-1]
    for j in range(29):
        while True:
            v,h=2*g.random(2)-1
            if h<=-.8*f(s[-1])*f(v):
                s.append(v)
                break
    i=2*gen(7).random(30)-1
    g=gen(3)
    ticks=[int(g.integers(35000,36501))]
    for k in g.integers(2850,3251,size=29):
        ticks.append(ticks[-1]+int(k))
    return dict(delays=(np.array([step,c,s,i])*5).tolist(),samples=ticks)


def check(row,**reference):
    assert set(row)==set(reference)
    for k,v in reference.items():
        if v is None:
            assert row[k] in (None,'')
        elif isinstance(v,str):
            assert row[k]==v
        else:
            assert abs(float(row[k])-float(v))<1e-7,(k,row[k],v)


def sign_test(x):
    wins=sum(v>0 for v in x)
    losses=sum(v<0 for v in x)
    n=int(wins+losses)
    return int(wins),int(losses),sum(math.comb(n,i) for i in range(wins,n+1))/2**n


def survey(p):
    nrows=table('noise')
    quiet=True
    ids={}
    physical={}
    for b,k in PLACEMENTS.items():
        z=np.random.Generator(np.random.PCG64([SEEDS[b],24,91])).permutation(240*len(k))
        old=read(f's{b}-truth.json')
        assert z.tolist()==np.ravel(old['index']).tolist()
        valid=p[f'valid{b}']
        wh=p[f'wh{b}']
        ac=p[f'ac{b}']
        ids[b]=[]
        physical[b]=[]
        with np.load(ROOT/f's{b}-events.npz',allow_pickle=False) as ev:
            assert len(ev.files)==8*len(z)
            for d,r in np.ndindex(24,2):
                meta=targets(b,d,r)
                assert meta['samples']==old['settings'][d][r]['samples']
                delta=np.array(meta['delays'])
                assert np.max(abs(delta-old['settings'][d][r]['delays']))<1.e-12
                for c in range(5):
                    pos=(5*d+c)*len(k)*2+r
                    q=[int(z[pos+2*j]) for j in range(len(k))]
                    stamps=[ev[str(i)+'_'+a] for i in q for a in ('wh','ac')]
                    assert all(t.dtype==np.int64 and (np.diff(t)>0).all() for t in stamps)
                    n=len(stamps[0])
                    ready=(n>=10 and all(len(u)==n for u in stamps) and
                        all(max(s)-min(s)<=98784000 for s in zip(*stamps)))
                    assert all(valid[i]==ready for i in q)
                    assert not ready or n==30
                    for j,i in enumerate(q):
                        assert wh[i]==len(stamps[2*j]) and ac[i]==len(stamps[2*j+1])
                        if c==4:
                            check(nrows.pop(0),bank=b,draw=d,fold=r,k=k[j],wh=wh[i],ac=ac[i],eligible=ready)
                            if ready:
                                quiet=False
                    if c==4:
                        continue
                    assert ready and n==30
                    assert all(abs(int(t)-x*88200)<=49392000 for u in stamps for t,x in zip(u,meta['samples']))
                    ids[b].append(q)
                    physical[b].append(delta[c]*1000)
    assert not nrows
    return ids,physical,quiet


# Unordered event pairs as observations. Regress their similarities on both endpoint indicators.
I,J=np.triu_indices(30,1)
lookup=np.zeros((30,30),int)
lookup[I,J]=lookup[J,I]=np.arange(435)
B=np.eye(30)[I]+np.eye(30)[J]
UNIT=np.linalg.qr(B,mode='reduced')[0]
SUPPORT=('all','five')


def residual(matrices):
    original=matrices.shape[:-2]
    data=matrices.reshape(-1,30,30)
    u=(data[:,I,J]+data[:,J,I])*.5
    r=u-(u@UNIT)@UNIT.T
    length=np.sqrt(np.sum(r*r,axis=1))
    bad=length*np.sqrt(2)<=1.e-12*np.sqrt(np.square(data).sum((1,2)))
    r[bad]=0.
    r[~bad]/=length[~bad,None]
    return r.reshape(original+(435,)),bad.reshape(original)


def simulate(W,y,b,d,r):
    # The upper PCG64 bit determines which half of the unit interval is sampled.
    raw=np.random.PCG64([261231108,b,d,r]).random_raw((4095,30))
    plus=(raw>>63).astype(float)
    trial=np.vstack([np.sign(y),2*plus-1])
    uv=trial[:,I]*trial[:,J]
    A=W.sum(axis=0).reshape(18,435)
    return (A@uv.T).reshape(2,9,4096)/(len(W)*math.sqrt(435))


def calculations(p,b,indices,truth,draws,randomization):
    n=len(PLACEMENTS[b])
    g=p[f'gram{b}']
    sizes=p[f'size{b}']
    ids=np.array(indices).reshape(24,2,4,n)
    y=np.asarray(truth).reshape(24,2,4,30)
    signals=np.zeros((2,9,4096))
    computed={}
    for d in range(24):
        stats={}
        for c in range(4):
            arr=g[ids[d,:,c,:]]
            vectors,bad=residual(arr)
            pairs=[]
            for one in vectors:
                for a,t in itertools.combinations(one,2):
                    pairs.append((a*t).sum(-1))
            stats['stability_'+C[c]]=np.min(pairs,axis=0)
            stats['degenerate_'+C[c]]=bad.sum(axis=(0,1))
        # Last law is I. Work independently on each draw, including the repeated placements.
        ys=y[d,:,3,:]
        for r in range(2):
            signals+=simulate(vectors[r],ys[r],b,d,r)
        order=np.argsort(ys,axis=-1)
        loc=[lookup[q[I],q[J]] for q in order]
        ideal=np.stack([np.outer(z,z) for z in ys])
        line=residual(ideal)[0]
        mag=residual(np.abs(ideal))[0]
        trace=arr.diagonal(axis1=-2,axis2=-1).sum(-1)
        for si,s in enumerate(SUPPORT):
            for j,name in enumerate(ARMS):
                vec=vectors[:,:,si,j]
                u,v=vec
                ranks=[np.dot(a[loc[0]],t[loc[1]]) for a,t in zip(u,v)]
                slots=[np.dot(a,t) for a,t in zip(u,v)]
                def target_score(z):
                    return min(float(w@z[r]) for r in range(2) for w in vec[r])
                frac=None
                if name in 'QK':
                    frac=st.fmean((trace[:,:,si,j]/trace[:,:,si,j-2]).ravel())
                six=np.count_nonzero(sizes[ids[d,:,3]]==6)/(2*n*30)
                row=dict(bank=b,support=s,arm=name,draw=d,six=six,residual_energy=frac,
                         physical=target_score(line),magnitude=target_score(mag),rank=min(ranks),
                         slot=max(slots),gain=min(a-t for a,t in zip(ranks,slots)))
                row.update({k:m[si,j] for k,m in stats.items()})
                row['joint']=int(not row['degenerate_I'] and row['stability_I']>=.5 and
                                 row['physical']>=.2 and row['rank']>=.1 and row['gain']>=.1)
                check(draws.pop(0),**row)
                computed[s,name,d]=row
    significance={}
    for i,s in enumerate(SUPPORT):
        for j,a in enumerate(ARMS):
            obs,*sims=signals[i,j]/48
            exceed=sum(float(x)>=obs-1.e-12 for x in sims)
            prob=(int(exceed)+1)/4096
            pass_sign=prob<=.0125
            check(randomization.pop(0),bank=b,support=s,arm=a,stat=obs,null_mean=st.fmean(sims),
                  exceed=exceed,p=prob,passed=int(pass_sign))
            significance[s,a]=pass_sign
    return computed,significance


def aggregate(computed,signs,b,summary,contrasts):
    out=[]
    for s in SUPPORT:
        passes={}
        for a in ARMS:
            rows=[computed[s,a,d] for d in range(24)]
            result=dict(bank=b,support=s,arm=a)
            for key in set(rows[0])-{'bank','support','arm','draw'}:
                values=[u[key] for u in rows]
                result[key]=(sum(values) if key.startswith('degenerate') or key=='joint'
                             else None if values[0] is None else st.median(values))
            check(summary.pop(0),**result)
            passes[a]=result['joint']>=18
        for alt in ['K','P']:
            diff=[computed[s,'Q',d]['physical']-computed[s,alt,d]['physical'] for d in range(24)]
            w,l,prob=sign_test(diff)
            med=st.median(diff)
            check(contrasts.pop(0),bank=b,support=s,contrast='Q-'+alt,median=med,wins=w,losses=l,p=prob)
            if alt=='K':
                gain=w>=18 and med>=.05
        out.append(dict(bank=b,support=s,geometry=passes['Q'],positive=passes['U'],
                        negative=not passes['G'] and not passes['T'],sign=signs[s,'Q'],
                        positive_sign=signs[s,'U'],gain=gain))
    return out


def main():
    assert check_files()
    draws,summary,contrasts,signs=[table(k) for k in ('draws','summary','contrasts','signs')]
    cells=[]
    with np.load(ROOT/'s108-blind.npz',allow_pickle=False) as p:
        assert len(p.files)==10
        ids,y,quiet=survey(p)
        for b in SEEDS:
            data,test=calculations(p,b,ids[b],y[b],draws,signs)
            cells.extend(aggregate(data,test,b,summary,contrasts))
    assert not draws and not summary and not contrasts and not signs
    passed=quiet and all(x['geometry'] and x['positive'] and x['negative'] and x['sign'] and x['positive_sign'] for x in cells)
    assert read('s108-gates.json')==dict(coverage=True,quiet=quiet,cells=cells,residual_geometry=passed,
                                        codec_increment=passed and all(x['gain'] for x in cells))
    print('PASS S108 independent pair regression, 864 draws, 36 sign tests, 8 comparisons, coverage and gates')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
