"""S122 scoring after sealing projections. No component choice."""
from pathlib import Path
from math import comb,log10
from decimal import Decimal
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,index,tab,encode,output
from s121_score import assess,timing
from s122_lock import pins,ARMS


def sign_test(x,y):
    # x: fitted axis, draw, rendering, placement, slot. y has one sign per slot.
    assert x.ndim==5 and y.shape==x.shape[1:3]+x.shape[-1:]
    assert np.all(abs(y)>0)
    vote=(x.min((0,3))>0).astype(int)-(x.max((0,3))<0).astype(int)
    good=int((vote*y>0).sum())
    bad=int((vote*y<0).sum())
    n=good+bad
    wins=max(good,bad)
    num=min(1<<n,2*sum(comb(n,j) for j in range(n-wins+1)))
    den=1<<n
    passed=bool(5*n>=3*y.size and 5*wins>=3*n and 40*num<=den)
    return dict(total=y.size,eligible=n,forward=good,reverse=bad,orientation=1 if good>=bad else -1,
                coverage=n/y.size,accuracy=wins/n if n else 0.,p=format(Decimal(num)/Decimal(den),'.12e'),
                log10p=log10(num)-log10(den),passed=int(passed))


def stable(info,metric,early,late):
    r=[float(np.corrcoef(early[:,:,:,j].ravel(),late[:,:,:,j].ravel())[0,1]) for j in range(2)]
    assert np.isfinite(r).all()
    isolated=all(v['values'][1]>0 and v['gap']>=.01 for v in info[:3])
    passed=isolated and metric['halves']>=.5 and min(r)>=.7
    return dict(isolated=isolated,r0=r[0],r30=r[1],stable=passed)


def verdict(st,sg,coords,directions):
    sign_controls=all(sg[a]['passed'] for a in ['U','Y']) and not any(sg[a]['passed'] for a in ['T','M'])
    coord_controls=(coords['H1']==[False,True] and coords['Y']==[True,False] and coords['M']==[False,True]
                    and coords['U'][0] and not any(coords['T']))
    sign=bool(st['stable'] and sign_controls and sg['all']['passed'])
    signed=bool(st['stable'] and coord_controls and coords['H2'][0])
    agree=directions['H2']==sg['all']['orientation']
    return dict(stability=st,sign_controls=sign_controls,coordinate_controls=coord_controls,
                sign=sign,signed=signed,consistent=agree,shared=sign and signed and agree,
                temporal_claim=False,unit_claim=False)


def main(check):
    start=time.process_time()
    spec=read('s122-lock.json')
    assert all(spec[k]==v for k,v in pins(False).items())
    assert all(digest(n)==h for n,h in spec['files'].items())
    truth=read('s99-truth.json')
    ids=index(99)
    assert np.array_equal(ids.ravel(),np.ravel(truth['index']))
    loc=ids[:,:4].transpose(0,3,1,2)
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        for bank in [99,102]:
            ix=index(bank)
            keep=p[f'keep{bank}']
            assert keep[ix[:,:4]].all() and not keep[ix[:,4]].any()
    y=np.array([[truth['settings'][d][r]['delays'] for r in range(2)] for d in range(24)])/5
    y=np.repeat(y[:,:,:,None,:],2,axis=3)
    m=2*abs(y)-1
    ranks=np.load(ROOT/'s122-ranks.npy',allow_pickle=False)
    old=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    bank={a:v[loc]/(n+1.) for a,n,v in zip(ARMS,spec['training'],ranks)}
    bank.update(U=old[3,0][loc]/23041.,T=old[4,0][loc]/23041.,Y=y,M=m)
    bank['P']=np.sign(bank['H2'])*(1-bank['H1'])/2
    info=read('s122-fit.json')
    st=stable(info,spec['cosines'],bank['E2'],bank['L2'])
    summaries=[]
    draws=[]
    temporal=[]
    directions={}
    targets={}
    sg={}
    for a,z in bank.items():
        labels=[]
        for name,t in [('signed',y),('folded',m)]:
            result,records=assess(z,t)
            if name=='signed':
                directions[a]=result['polarity']
            labels.append(bool(result['passed']))
            summaries.append(dict(arm=a,target=name,**result))
            draws.extend(dict(arm=a,target=name,**r) for r in records)
        targets[a]=labels
        temporal.extend(dict(arm=a,**v) for v in timing(z))
        sg[a]=sign_test(z[None,:,:,3],y[:,:,3,0])
    sg['all']=sign_test(np.stack([bank[a][:,:,3] for a in ['H2','E2','L2']]),y[:,:,3,0])
    status=verdict(st,sg,targets,directions)
    files={'s122-skills.csv':tab(summaries),'s122-draws.csv':tab(draws),
           's122-signs.csv':tab([dict(arm=a,**r) for a,r in sg.items()]),
           's122-temporal.csv':tab(temporal),'s122-gates.json':encode(status)}
    for n,b in files.items():
        output(n,b,check)
    ledger=dict(lock=digest('s122-lock.json'),outputs={n:digest(n) for n in files})
    output('s122-ledger.json',encode(ledger),check)
    print('PASS S122 evaluation',digest('s122-ledger.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
