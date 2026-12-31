"""Reconstruct S134 without importing its scoring functions."""
from fractions import Fraction as Q
from collections import Counter
from itertools import product
from pathlib import Path
import csv,json,hashlib,time,sys
import numpy as np
P=Path(__file__).resolve().parent


def get(name):
    return json.loads((P/name).read_bytes())


def sha(name):
    return hashlib.sha256((P/name).read_bytes()).hexdigest()


def records(key):
    with (P/f's134-{key}.csv').open(encoding='ascii',newline='') as f:
        return list(csv.DictReader(f))


def compare(row,**values):
    assert row=={k:str(v) for k,v in values.items()},(row,values)


def source():
    pin=get('s134-ledger.json')
    assert set(pin)=={'inputs','code','outputs'}
    for group in pin.values():
        for n,v in group.items():
            assert sha(n)==v
    assert sha('s131-lock.json')==get('s131-ledger.json')['lock']
    base=get('s131-lock.json')
    assert sha('s131-ranks.npy')==base['ranks'] and sha('s131-seal.json')==base['seal']
    assert sha('s131-truth.json')==get('s131-seal.json')['truth']
    info=get('s131-truth.json')
    data=np.load(P/'s131-ranks.npy',allow_pickle=False)
    for label in ('I','B','M'):
        k=int(label=='I')
        for method,num,orientation in [('H2',1,1),('U',2,-1)]:
            assert all(v['h' if num==1 else 'u']==orientation for v in get('s125-lock.json')['splits'])
            banks=[]
            for i,draw in enumerate(info['settings']):
                pair=[]
                for r,line in enumerate(draw):
                    delay=line['delays'][k]
                    indices=range(30)
                    if label=='M':
                        def code(j):
                            return (delay[j]>0,sum(abs(delay[j])>v for v in (.125,.25,1.,3.)))
                        indices=sorted(indices,key=code)
                        assert Counter(map(code,indices))==Counter({z:3 for z in product([False,True],range(5))})
                    for j in indices:
                        codes=[]
                        for p in range(2):
                            rank=int(data[num,info['index'][i][k][p][r],j])
                            sign=(rank>0)-(rank<0)
                            codes.append(orientation*sign*(1 if delay[j]>0 else -1))
                        pair.append(codes)
                banks.append(pair)
            arr=np.array(banks,dtype=np.int16)
            assert arr.shape==(24,60,2)
            yield dict(design=label,method=method),arr[:,:,0],arr[:,:,1]


def count(a,b):
    names={-1:'W',0:'N',1:'C'}
    freq=Counter(names[x]+names[y] for x,y in zip(a.flatten(),b.flatten()))
    tab={i+j:freq[i+j] for i,j in product('WNC',repeat=2)}
    n=sum(freq.values())
    agree=freq['WW']+freq['CC']
    conflict=freq['CW']+freq['WC']
    d=sum(v for k,v in freq.items() if 'N' in k)
    assert n==agree+conflict+d
    def mean(i):
        return Q(sum(v*('WNC'.index(k[i])-1) for k,v in freq.items()),n)
    m=mean(0)*mean(1)
    q=Q(agree-conflict,n)
    return dict(**tab,n=n,agreement=agree,wrong=freq['WW'],
          wrong_given_agreement=Q(freq['WW'],agree) if agree else '',
          conflicts=conflict,unavailable=d,mean0=mean(0),mean30=mean(1),product=m,
          joint=q,gap=q-m,factor=m/q if q else '')


def centered(x,y):
    num=Q(int((x*y).sum()),x.size)
    den=Q(int((x.sum(0)*y.sum(0)).sum()),x.size*len(x))
    return num,den,num-den


def empirical():
    events,tests,draws=map(lambda s:iter(records(s)),('events','tests','draws'))
    observed=np.load(P/'s134-scores.npy',allow_pickle=False)
    assert observed.shape==(32768,6) and observed.dtype==np.dtype('<i2')
    rng=np.random.default_rng(261231134)
    perms=np.tile(np.arange(24),(32768,1))
    for p in perms[1:]:
        rng.shuffle(p)
    rejects={}
    for i,(keys,x,y) in enumerate(source()):
        if keys['design']!='M':
            compare(next(events),**keys,**count(x,y))
        for j in range(24):
            compare(next(draws),**keys,draw=j,self_dot=int(sum(x[j]*y[j])),
                    row_sum=int(sum(x[j]*y.sum(0))),column_sum=int(sum(y[j]*x.sum(0))),
                    **count(x[j],y[j]))
        q,base,delta=centered(x,y)
        halves=[centered(xx,yy)[2] for xx,yy in zip(np.split(x,2),np.split(y,2))]
        # Regenerate each event product directly, no matrix of pair scores.
        totals=[]
        for block in np.split(perms,64):
            totals.extend((x[None]*y[block]).sum(axis=(1,2)).tolist())
        assert np.array_equal(totals,observed[:,i]) and Q(totals[0],1440)==q
        hits=sum(abs(Q(t,1440)-base)>=abs(delta) for t in totals)
        p=Q(hits,32768)
        flagged=p*120<=1
        compare(next(tests),**keys,paired=q,center=base,excess=delta,first=halves[0],
                second=halves[1],tail=hits,p=p,flagged=int(flagged),
                shared=int(flagged and min(halves)>0))
        if keys['method']=='H2' and keys['design']!='M':
            rejects[keys['design']]=flagged
    assert all(next(s,None) is None for s in (events,tests,draws))
    assert get('s134-gates.json')==dict(rejected=rejects,calibration_applied=False,units=False,field=False)


def theory():
    # Sum every possible hidden sharp sign path for every reported word.
    h=hashlib.sha256()
    pairs=list(product([-1,1],repeat=2))
    for n in range(1,5):
        denom=2*10**(n-1)*50**n
        mass=0
        for word in product(pairs,repeat=n):
            num=0
            for path in product([-1,1],repeat=n):
                w=9**sum(a!=b for a,b in zip(path,path[1:]))
                for (a,b),s in zip(word,path):
                    w*= (9 if a==s else 1)*(4 if b==s else 1)
                num+=w
            mass+=num
            h.update((str(Q(num,denom))+'\n').encode('ascii'))
        assert mass==denom
    rows=records('bounds')
    assert len(rows)==3
    rho=Q(4,5)
    for row,c in zip(rows,map(Q,['.805','.801','.8001'])):
        L=c*c/(2*(c-rho))
        # Negative area on [0,rho/L] balances positive area, since mean is fixed.
        e=rho*(rho/L)/2
        excess=(c-rho)*(3*rho-c)/3
        assert excess>0 and Q(row['true_excess'])==c*c-2*c**3/(3*L)-rho**2
        compare(row,cap=c,L=L,true_excess=excess,first_error=e,uniform_upper=5*e,
                paired_words=340,word_hash=h.hexdigest())
        for v,z in product([-c,-rho,0,rho,c],[-1,1]):
            p=(1-Q(v))/2
            q=(1-rho*z)/2
            cells=(min(p,q),max(0,p-q),max(0,q-p),1-max(p,q))
            assert sum(cells)==1 and cells[0]+cells[1]==p and cells[0]+cells[2]==q
            assert cells[1]+cells[2]==abs(p-q)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    start=time.process_time()
    theory()
    empirical()
    print('PASS S134 independent 196608 permutation results, all decisions and 340 words, CPU',
          round(time.process_time()-start,3))
