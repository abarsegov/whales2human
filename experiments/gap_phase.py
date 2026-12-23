"""GP-02. python -IB gap_phase.py CU_INPUTS MAY_INPUTS"""
from collections import defaultdict
from math import log
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gap_direction import ct,clock,reflect,score,H,S

TEST = [0,1,8999,17999]
B,N,EF,ER,HF,HR,GF,GR,EX = range(9)


def organize(rows):
    own = [v for v in rows if v.wearer]
    other = [v for v in rows if not v.wearer]
    return ({v.line:(v,own[i-1] if i else None) for i,v in enumerate(own)},own,other,
            np.array([r.start for r in own]),np.array([r.start for r in other]))


def design(parts,line,t,beta):
    lookup,_,other,s,r = parts
    anchor,prev = lookup[line]
    c = anchor.end+t
    interval = anchor.start-prev.start if prev is not None else -1
    valid = 3*H<=2*interval<=16*H
    err = np.abs(c-anchor.start+9*H//20-interval)/H if valid else np.full(len(c),4.)
    age = np.log1p(t/H)
    ids = np.searchsorted(s,c)
    f = [1.,age,age*age,err<=.5,float(not valid),
         np.log1p(ids-np.searchsorted(s,c-60*H)),
         np.log1p(np.searchsorted(r,c-2*H)-np.searchsorted(r,c-60*H)),
         np.log1p(ids-np.searchsorted(s,c-12*H)),
         (anchor.end-anchor.start)/H,np.minimum(4.,err)]
    def linear(w):
        out = np.full(len(t),w[0])
        for a,b in zip(w[1:10],f[1:]):
            out += a*b
        return out
    # Mark all inclusive integer cutoff intervals with an available second click.
    q = np.zeros(len(t),bool)
    for row in other:
        if len(row.marks)<2:
            continue
        lo = max(0,row.marks[1]+1-c[0])
        hi = min(len(t),row.start+H+1-c[0])
        if hi>lo:
            q[lo:hi] = True
    return linear(beta['base']),linear(beta['Q']),q


def vectorized(pair,left,right,length,beta):
    result = np.zeros((9,S))
    w = beta['Q'][10]*log(2)
    for start in range(S,min(length,99*S),6*S):
        t = np.arange(start,min(start+6*S,length,99*S))
        y = length<=t+S
        f0,f1,f = design(pair[0],left,t,beta)
        r0,r1,r = design(pair[1],right,t,beta)
        def ll(x):
            return -np.logaddexp(0,np.where(y,-x,x))
        a,b = ll(f1+w*f),ll(r1+w*r)
        swap = .5*((a-ll(f1+w*r))+(ll(r1+w*f)-b))
        for row,x in zip(result,(np.ones(len(t)),y,f,r,y&f,y&r,a-ll(f0),b-ll(r0),swap)):
            chunks,extra = divmod(len(t),S)
            row += x[:chunks*S].reshape(chunks,S).sum(axis=0)
            if extra:
                row[:extra] += x[-extra:]
    return result


def slow(pair,left,right,length,off,beta):
    x,z,y = [],[],[]
    for k in range(1,99):
        t = k*S+off
        if t>=length:
            break
        y.append(float(t+S>=length))
        for line,parts,features in zip((left,right),pair,(x,z)):
            lookup,own,other = parts[:3]
            p,prev = lookup[line]
            features.append(ct.annotation_features(p.end+t,p,prev,own,other))
    if not y:
        return np.zeros(9)
    x,z,y = np.array(x),np.array(z),np.array(y)
    a,b = score((x,y,None,None),beta,z[:,10]),score((z,y,None,None),beta,x[:,10])
    f,r = x[:,10]>0,z[:,10]>0
    return np.array([len(y),y.sum(),f.sum(),r.sum(),y@f,y@r,(a['Q']-a['base']).sum(),
                     (b['Q']-b['base']).sum(),.5*((a['Q']-a['swap'])+(b['swap']-b['Q'])).sum()])


def main(curoot,may):
    data = {k:(n,rows) for k,n,rows in ct.recordings(may)}
    ix = sorted(set(clock(data,False))&set(clock(data,True)))
    assert len(ix)==127
    X,Y,_ = ct.training(curoot)
    beta = {k:ct.cu.fit(X[:,list(range(10))+ct.ARMS[k]],Y[:,0]) for k in ('base','Q')}
    out = defaultdict(lambda:np.zeros((9,S)))
    cache = {}
    for key,left,right in ix:
        n,rows = data[key]
        if key not in cache:
            cache[key] = organize(rows),organize(reflect(rows,n))
        pair = cache[key]
        length = pair[0][0][right][0].start-pair[0][0][left][0].end
        assert length==pair[1][0][left][0].start-pair[1][0][right][0].end
        values = vectorized(pair,left,right,length,beta)
        for phase in TEST:
            check = slow(pair,left,right,length,phase,beta)
            np.testing.assert_allclose(values[:,phase],check,atol=1e-9,rtol=0)
        out[key] += values
    total = sum(out.values())
    np.testing.assert_array_equal(total[:6,0],[2656,121,173,171,22,13])
    np.testing.assert_allclose(total[6:,0]/121,[.039437171,-.020052882,.060643458],atol=1e-9,rtol=0)
    print('check GP-01 and 127 gaps at phases',*TEST)
    def show(name,x):
        print(name,'min median max',*(round(float(v),9) for v in [x.min(),np.median(x),x.max()]))
    supported = np.ones(S,bool)
    positive = np.ones(S,bool)
    directed = np.ones(S,bool)
    for d in ['pool']+sorted(set(ct.DATES.values())):
        x = total if d=='pool' else sum(a for k,a in out.items() if ct.DATES[k[:6]]==d)
        assert (x[N]>0).all()
        for label,idx in zip(['bins','hits','fw','rw','fw hits','rw hits'],range(6)):
            show(d+' '+label,x[idx])
        for label,idx in [('forward',GF),('reverse',GR),('exchanged',EX)]:
            show(d+' '+label,x[idx]/x[N])
        gap = (x[GF]-x[GR])/x[N]
        show(d+' gap',gap)
        print('phase counts',d,'nonpositive gap',int((gap<=0).sum()),'below .010',int((gap<.010).sum()))
        if d=='pool':
            directed &= gap>=.010
        else:
            supported &= (x[N]>=20)&(x[HF]>=5)&(x[HR]>=5)
            positive &= x[GF]>0
            directed &= gap>0
    worst = []
    for key,x in sorted(out.items()):
        a = total-x
        assert (a[N]>0).all()
        contrast = (a[GF]-a[GR])/a[N]
        worst.append(contrast)
        print('delete',key,'minimum',f'{contrast.min():+.8f}','nonpositive',int((contrast<=0).sum()))
    deletes = np.min(worst,axis=0)>0
    print('phase counts all',S,'support',int(supported.sum()),'direction',int(directed.sum()),
          'positive forward',int(positive.sum()),'delete positive',int(deletes.sum()),
          'joint',int((directed&supported&positive&deletes).sum()))
    print('decision phase robustness',bool(directed.all()))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
