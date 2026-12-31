"""S123. One frozen range audit and separate physical information reference."""
from pathlib import Path
import sys,time,csv
from decimal import Decimal
from math import comb,log10
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,output,encode,tab,index
from s123_info import information,binary,f,CUTS

PRIOR='b2b630c88ad38e8cb71c2e709c8ef1cb896415aa7b43a3ca8be328aaba18aa0d'
CODE=['s123-plan.md','s123_info.py','s123_score.py','s123_examples.py']
ARMS=['H1','H2','E2','L2','B2','D2']
RANGES=[('prefix',0,r) for r in CUTS[1:]]+[('bin',l,r) for l,r in zip(CUTS,[125,250,1000,5000])]+[('all',0,5000)]


def pins():
    assert digest('s122-ledger.json')==PRIOR
    prior=read('s122-ledger.json')
    assert prior['lock']==digest('s122-lock.json')
    spec=read('s122-lock.json')
    assert spec['previous']==digest('s121-ledger.json')
    assert read('s121-ledger.json')['lock']==digest('s121-lock.json')
    own=read('s121-lock.json')
    assert own['ranks']==digest('s121-ranks.npy')
    assert own['axis']==digest('s112-lock.json')
    orig=read('s112-lock.json')
    assert orig['projections']==digest('s112-blind.npz')
    assert own['prior']==digest('s120-ledger.json')
    assert read('s120-ledger.json')['prior']==digest('s119-ledger.json')
    assert read('s119-ledger.json')['lock']==digest('s119-lock.json')
    assert read('s119-lock.json')['code']['s119_core.py']==digest('s119_core.py')
    for n,h in {**prior['outputs'],**spec['files'],**orig['files']}.items():
        assert digest(n)==h,n
    assert read('s122-gates.json')['shared']
    return dict(prior=PRIOR,code={n:digest(n) for n in CODE})


def tails(n,wins):
    num=min(1<<n,2*sum(comb(n,j) for j in range(wins,n+1)))
    den=1<<n
    return format(Decimal(num)/Decimal(den),'.12e'),log10(num)-log10(den),80*num<=den


def report(values):
    n=values.size
    assert n>0
    right=int((values==1).sum())
    wrong=int((values==-1).sum())
    used=right+wrong
    p,lg,ok=tails(used,max(right,wrong))
    return dict(total=n,correct=right,wrong=wrong,unanswered=n-used,coverage=used/n,
                accuracy=right/used if used else None,net=(right-wrong)/n,
                p=p,log10p=lg,passed=int(ok and 5*used>=3*n and 5*right>=3*used))


def consensus(x):
    return (x.min(0)>0).astype(int)-(x.max(0)<0).astype(int)


def reconstruct():
    ix=index(99)
    truth=read('s99-truth.json')
    assert np.array_equal(ix.ravel(),np.ravel(truth['index']))
    ids=ix[:,:4].transpose(0,3,1,2)
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        assert p['keep99'][ids].all() and not p['keep99'][ix[:,4]].any()
        assert (p['counts99'][ids]==30).all()
    y=np.array([[truth['settings'][d][r]['delays'] for r in range(2)] for d in range(24)])*1000
    assert y.shape==(24,2,4,30) and (abs(y)>0).all() and (abs(y)<5000).all()
    ranks=np.load(ROOT/'s122-ranks.npy',allow_pickle=False)
    old=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    def pred(x):
        return x[ids].transpose(3,0,1,2,4)
    bank={a:pred(x) for a,x in zip(ARMS,ranks)}
    bank.update(U=pred(old[3,0]),T=pred(old[4,0]),Y=y[None],M=(abs(y)-2500)[None])
    bank['P']=np.sign(bank['H2'])*(23041-bank['H1'])
    bank['all']=np.concatenate([bank[a] for a in ['H2','E2','L2']])
    prev={r['arm']:r for r in csv.DictReader((ROOT/'s122-signs.csv').read_text().splitlines())}
    assert set(bank)==set(prev)
    calls={}
    for a,x in bank.items():
        vote=consensus(x)
        row=prev[a]
        v=vote[:,:,3]*y[:,:,3]
        assert int((v>0).sum())==int(row['forward']) and int((v<0).sum())==int(row['reverse'])
        assert np.count_nonzero(v)==int(row['eligible'])
        calls[a]=vote*int(row['orientation'])
    return y,calls


def contrast(v,m):
    z=v.reshape(24,60)
    near=m.reshape(24,60)<=1000
    nn=near.sum(1)
    nf=60-nn
    assert (nn>0).all() and (nf>0).all()
    sn=(z*near).sum(1)
    sf=(z*~near).sum(1)
    numerator=sf*nn-sn*nf
    d=numerator/(nf*nn)
    positive=int((numerator>0).sum())
    negative=int((numerator<0).sum())
    p,lg,ok=tails(24,max(positive,negative))
    median=float(np.median(d))
    row=dict(better=positive,worse=negative,ties=24-positive-negative,median=median,p=p,log10p=lg,
             passed=int(ok and positive>negative and median>=.20))
    draws=[dict(draw=j,near_n=int(nn[j]),far_n=int(nf[j]),near=sn[j]/nn[j],far=sf[j]/nf[j],diff=d[j])
           for j in range(24)]
    return row,draws


def edges(y,calls):
    rows=[]
    for j,c in [(0,'G'),(2,'S'),(3,'I')]:
        m=f(abs(y[:,:,j])/5000)
        kl=binary(.8,.8*m[...,:-1]*m[...,1:])
        assert kl.size==1392 and kl.min()>=-1e-13
        for a in ['all','H2','U']:
            x=calls[a][:,:,j]*np.sign(y[:,:,j])
            score=x[...,:-1]*x[...,1:]
            item=dict(arm=a,law=c,total=score.size,weight=kl.sum())
            for k,tag in [(1,'correct'),(-1,'wrong'),(0,'missing')]:
                mask=score==k
                item[tag]=int(mask.sum())
                item[tag+'_share']=kl[mask].sum()/kl.sum()
            rows.append(item)
    return rows


def main(check):
    start=time.process_time()
    log=pins()
    y,calls=reconstruct()
    m=abs(y[:,:,3])
    rows=[]
    draws=[]
    comparisons=[]
    prefix={}
    for a,x in calls.items():
        val=x[:,:,3]*np.sign(y[:,:,3]).astype(int)
        prefix[a]=[]
        for tag,l,r in RANGES:
            z=report(val[(m>l)&(m<=r)])
            rows.append(dict(arm=a,scope=tag,lo_us=l,hi_us=r,**z))
            if tag=='prefix':
                prefix[a].append(bool(z['passed']))
        if a in ['all','U']:
            row,bydraw=contrast(val,m)
            comparisons.append(dict(arm=a,**row))
            draws.extend(dict(arm=a,**v) for v in bydraw)
    controls=all(prefix['Y']+prefix['U']) and not any(prefix['T']+prefix['M'])
    better=bool(next(r['passed'] for r in comparisons if r['arm']=='all'))
    gate=dict(controls=controls,prefixes=prefix,near=[controls and x for x in prefix['all']],
              outer_gain=controls and better,temporal_claim=False,unit_claim=False)
    files={'s123-ranges.csv':tab(rows),'s123-contrast.csv':tab(comparisons),'s123-draws.csv':tab(draws),
           's123-edges.csv':tab(edges(y,calls)),'s123-information.csv':tab(information()),
           's123-gates.json':encode(gate)}
    for k,v in files.items():
        output(k,v,check)
    log['outputs']={k:digest(k) for k in files}
    output('s123-ledger.json',encode(log),check)
    print('PASS S123 evaluation',digest('s123-ledger.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
