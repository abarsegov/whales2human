"""S130 within-record ordering. Equal weight per supported recording then per draw."""
from pathlib import Path
from fractions import Fraction as F
from math import comb
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,output,digest,tab,encode
from s130_lock import archive,CUTS,cells,match,lock

ARMS='HVUDTRYQ'
BOTH=['ww','wt','wc','tw','tt','tc','cw','ct','cc']


def features(x,ids):
    m=np.load(ROOT/'s122-ranks.npy',allow_pickle=False)
    s=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    assert m.shape==(6,480,30) and s.shape==(5,4,480,30)
    assert np.array_equal(m[0],s[0,0]) and max(abs(m).max(),abs(s).max())<=23040
    h=-m[0,ids]
    def dup(v):
        return np.repeat(v[:,:,None,:],2,axis=2)
    return np.stack([h,abs(m[1,ids]),abs(s[3,0,ids]),abs(m[5,ids]),s[4,0,ids],
                     np.roll(h,15,axis=-1),dup(abs(x)),dup(cells(x))])


def histogram(truth,values,i,j):
    signs=np.sign(values[...,i]-values[...,j])*np.sign(abs(truth[i])-abs(truth[j]))
    which=4+3*signs[:,0].astype(int)+signs[:,1].astype(int)
    return np.array([np.bincount(v,minlength=9) for v in which])


def measures(hist):
    n=sum(hist)
    mat=np.array(hist).reshape(3,3)
    a=int(mat[2].sum()-mat[0].sum())
    b=int(mat[:,2].sum()-mat[:,0].sum())
    return tuple(F(int(v),int(n)) for v in (a,b,hist[8],hist[0]))


def avg(rows):
    return tuple(sum(a)/len(rows) for a in zip(*rows))


def tail(n,k):
    return min(F(1),F(2*sum(comb(n,i) for i in range(k,n+1)),2**n))


def stats(by_draw,polarity):
    xs={}
    for d,(a,b,c,w) in by_draw.items():
        xs[d]=(a,b,c,w) if polarity>0 else (-a,-b,w,c)
    wins=sum(int(a>0 and b>0 and c>w) for a,b,c,w in xs.values())
    p=tail(len(xs),wins)
    fields={}
    all_halves=True
    adequate=False
    for prefix,keys in [('all',range(24)),('first',range(12)),('second',range(12,24))]:
        data=[xs[d] for d in keys if d in xs]
        if data:
            a,b,c,w=avg(data)
            out=((1+a)/2,(1+b)/2,c,w,1-c-w)
            if prefix=='all':
                adequate=min(a,b)>=F(1,5) and c>=F(1,2)
            else:
                all_halves&=min(a,b)>0 and c>w
        else:
            out=[None]*5
            all_halves=False
        for key,val in zip(['p0','p30','cc','ww','unresolved'],out):
            fields[prefix+'_'+key]=None if val is None else float(val)
    return wins,p,adequate and all_halves and p<=F(1,100),fields


def score(x,z,info):
    records=[]
    summaries=[]
    flags=[]
    for k,row in enumerate(info):
        bins={key:{} for key in ARMS}
        for d,r in np.ndindex(24,2):
            i,j,_=match(x[d,r],k)
            if not len(i):
                continue
            observed=histogram(x[d,r],z[:,d,r],i,j)
            assert observed[-2,8]==len(i) and observed[-1,4]==len(i)
            for name,block in zip(ARMS,observed):
                rec=dict(upper_us=CUTS[k],method=name,draw=d,record=r)
                rec.update(zip(BOTH,map(int,block)))
                records.append(rec)
                bins[name].setdefault(d,[]).append(measures(block))
        eligible=bool(row['eligible'])
        bypass={}
        fail={}
        for name in ARMS:
            table={d:avg(v) for d,v in bins[name].items()}
            assert len(table)==row['draws']
            wins,p,rule,summary=stats(table,1)
            losses,q,reverse,_=stats(table,-1)
            bypass[name]=bool(eligible and rule)
            fail[name]=bool(eligible and reverse)
            summaries.append(dict(upper_us=CUTS[k],method=name,draws=len(table),
                         wins=wins,reverse=losses,p=float(p),reverse_p=float(q),**summary,
                         forward_rule=int(bypass[name]),reverse_rule=int(fail[name])))
        assert not eligible or bypass['Y']
        assert not (bypass['Q'] or fail['Q'])
        alarm=any(bypass[n] or fail[n] for n in 'TR')
        status=('unsupported' if not eligible else 'control_stop' if alarm else
                'passed' if bypass['H'] else 'failed')
        flags.append(dict(upper_us=CUTS[k],eligible=eligible,nuisance_alarm=alarm,primary=status))
    return records,summaries,dict(ranges=flags,units=False,external=False)


def main(check):
    report=lock(True)
    x,index=archive()
    z=features(x,index)
    assert z.shape==(8,24,2,2,30)
    records,rows,gates=score(x,z,report)
    data={'s130-records.csv':tab(records),'s130-results.csv':tab(rows),'s130-gates.json':encode(gates)}
    for k,v in data.items():
        output(k,v,check)
    ledger=dict(lock=digest('s130-lock.json'),outputs={n:digest(n) for n in data})
    output('s130-ledger.json',encode(ledger),check)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    started=time.process_time()
    with threadpool_limits(1):
        main('--check' in sys.argv)
    print('PASS S130 evaluation',digest('s130-ledger.json'),'CPU',round(time.process_time()-started,3))
