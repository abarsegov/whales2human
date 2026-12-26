"""SP-01 to SP-03. Synthetic recorder rotation from neighbouring ship segments."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

from ship_cases import cases

PIN = '3bd865f70509ad5f6f16506e7b2e662a891c42c1008f449db21848b9c2c26a9f'


def ships(path, lag):
    assert sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==PIN
    good = defaultdict(dict)
    seen = set()
    with path.open() as f:
        for row in csv.DictReader(f):
            k = (row['recorder'], row['recording'],row['ship'])
            t = float(row['from_s'])
            assert (k,t) not in seen
            seen.add((k,t))
            if float(row['by_wrong_place'])<.2 and abs(float(row['left_over']))<3:
                good[k][t] = float(row['left_over'])
    return [(k,t,v[t],v[t+lag]) for k,v in sorted(good.items())
            for t in sorted(v) if t+lag in v]


def literal(cases, donors, pair):
    num = den = 0.
    clip = lambda value:max(-3.,min(3.,value))
    for row,idx,(early,late) in zip(cases,donors,pair):
        s,e = row[2]
        newer = clip((s+late/60)/e)
        h = cases[idx][3]
        for cosine,rate,error,_ in h:
            x = newer*cosine*clip((rate+early/60)/error)/np.sqrt(len(h))
            num += x
            den += abs(x)
    return num/den


class Model:
    def __init__(self,c,u):
        self.c = c
        self.s = literal(c,range(len(c)),np.zeros((len(c),2)))
        recordings = list(dict.fromkeys(r[:2] for r in c))
        self.sites = np.array([site.upper() for site,hour in recordings])
        self.rec = np.array([recordings.index(x[:2]) for x in c])
        pools = []
        for i,row in enumerate(c):
            choices = [k for k,r in enumerate(c) if u[i]!=u[k] and row[0]==r[0]]
            pools.append(choices or list(np.flatnonzero(u!=u[i])))
        self.sizes = np.array(list(map(len,pools)))
        self.pool = np.array([p+[-1]*(max(self.sizes)-len(p)) for p in pools])
        self.columns = np.arange(len(c))

    def prepare(self,rates):
        self.rates = rates
        z = np.array([r[2] for r in self.c])
        self.new = np.clip((z[:,0]+rates[:,1,None]/60)/z[:,1],-3,3)
        self.hun = np.zeros_like(self.new)
        self.mag = np.zeros_like(self.new)
        for k,item in enumerate(self.c):
            hunters = item[3]
            for cosine,s,e,_ in hunters:
                y = cosine*np.clip((s+rates[:,0]/60)/e,-3,3)/np.sqrt(len(hunters))
                self.hun[:,k] += y
                self.mag[:,k] += abs(y)

    def simulate(self,distributions,n,rng,verify=False):
        # Same synthetic pair for every newcomer in a recording.
        ru = rng.random((n,len(self.sites)))
        pick = np.empty(ru.shape,dtype=int)
        for mask,prob in distributions:
            cumulative = np.cumsum(prob/prob.sum())
            cumulative[-1] = 1.
            pick[:,mask] = np.searchsorted(cumulative,ru[:,mask],side='right')
        i = pick[:,self.rec]
        j = self.pool[self.columns,(rng.random(i.shape)*self.sizes).astype(int)]
        assert j.min()>=0
        z = self.new[i,self.columns]
        out = (z*self.hun[i,j]).sum(1)/(abs(z)*self.mag[i,j]).sum(1)
        if verify:
            for k in range(min(6,n)):
                assert abs(out[k]-literal(self.c,j[k],self.rates[i[k]]))<1e-10
        assert np.isfinite(out).all()
        return out


class Sampling:
    def __init__(self,model,rows,lag,method):
        self.model,self.method = model,method
        take, used = [],set()
        for r in (rows[::-1] if method=='last' else rows):
            k,t = r[:2]
            if method in ('first','last') and k in used:
                continue
            if method=='disjoint' and ((k,t) in used or (k,t+lag) in used):
                continue
            if method=='omitJAX' and k[0][:3]=='JAX':
                continue
            used.update([k,(k,t),(k,t+lag)])
            take.append(r)
        take.sort()
        keys = sorted({r[0] for r in take})
        self.p = np.array([keys.index(r[0]) for r in take])
        self.strata = np.array([k[0][:3] for k in keys])
        self.site = self.strata[self.p]
        rates = np.array([r[2:] for r in take])
        model.prepare(rates[:,::-1] if method=='reverse' else rates)
        self.count = np.bincount(self.p)
        self.sites = sorted(set(self.strata))
        self.masks = {s:np.flatnonzero(self.strata==s) for s in self.sites}
        self.stratified = method in ('site','local','balanced')
        self.by_site = method in ('local','balanced')

    def weights(self,rng=None):
        copies = np.ones(len(self.count))
        if rng is not None:
            groups = self.masks.values() if self.stratified else [np.arange(len(copies))]
            for group in groups:
                copies[group] = np.bincount(rng.integers(len(group),size=len(group)),minlength=len(group))
        weights = copies[self.p]
        if self.method in ('passage','site','balanced'):
            weights /= self.count[self.p]
        if self.method in ('site','balanced'):
            for s in self.sites:
                mask = self.site==s
                weights[mask] /= weights[mask].sum()
        same = np.zeros(len(self.model.sites),dtype=bool)
        result = []
        if self.by_site:
            for s in self.sites:
                here = self.model.sites==s
                if np.any(here):
                    result.append((here,weights*(self.site==s)))
                    same |= here
        if not same.all():
            result.append((~same,weights))
        return result

    def run(self,seed,big):
        n,k,f = (40000,400,800) if big else (20000,200,400)
        rand = np.random.default_rng(seed)
        x = np.concatenate([self.model.simulate(self.weights(),1000,rand,q==0) for q in range(n//1000)])
        rates = []
        for b in range(k):
            w = self.weights(np.random.default_rng(seed+1000+b))
            y = self.model.simulate(w,f,np.random.default_rng(seed+2000+b))
            rates.append(np.mean(y>=self.model.s))
        p,q = np.mean(x>=self.model.s),np.quantile(rates,.95)
        print(self.method,'pairs/passages',len(self.p),len(self.count),f'mean {x.mean():.5f} tail {p:.5f} '
              f'boot95 {q:.5f} pass {p<.025 and q<.05}',flush=True)
        return p,q


def main(root,path,mode):
    c,u,lags = cases(root)
    model = Model(c,u)
    print('newcomers, recordings, encounters, comparisons, score',
          len(c),len(model.sites),len(set(u)),len(lags),round(model.s,7))
    print('case sites',dict(Counter(x[0] for x in c)))
    print('median-time lags min/median/max, below 180, above 360',
          np.quantile(lags,[0,.5,1]),sum(lags<180),sum(lags>360))
    assert round(model.s,3)==.328
    methods = {'replay':['pairs'], 'pair':['passage','first','last','disjoint','reverse','site','omitJAX'],
               'site':['local','balanced']}[mode]
    for lag in [180,360]:
        rows = ships(path,lag)
        n = Counter(x[0] for x in rows)
        assert (len(rows),len(n)) == ((110,59) if lag==180 else (53,36))
        v = np.array([x[2:] for x in rows])
        print('lag',lag,'pairs per passage',dict(Counter(n.values())), 'sites',dict(Counter(x[0][0][:3] for x in rows)))
        print('mean product, correlation',round(v.prod(1).mean(),6), round(np.corrcoef(v.T)[0,1],6))
        for method in methods:
            study = Sampling(model,rows,lag,method)
            p,q = study.run(317500+lag,False)
            if method=='pairs':
                ref = .0025 if lag==180 else .007
                print('within 3 combined SE',abs(p-ref)<=3*np.sqrt(ref*(1-ref)/4000+p*(1-p)/20000))
            if p>=.020 or q>=.045:
                print('second stream',end=' ')
                study.run(717500+lag,True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
