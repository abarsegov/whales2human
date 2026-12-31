"""Restore labels only after sealing all ordinal distances, locations and calls."""
from pathlib import Path
import sys,time
import numpy as np
from math import comb
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s138_common import ROOT,output,encode,read,digest,pins,index,groups,tab,US
from s138_blind import METHODS,SCALE


def tail(k):
    assert 0<=k<=16
    return sum(comb(16,n) for n in range(k,17))


def checked():
    blind=read('s138-blind.json')
    assert blind['lock']==digest('s138-lock.json') and blind['methods']==METHODS and blind['scale']==SCALE
    for k in ('distances','decisions'):
        assert blind[k]==digest('s138-'+k+'.npy')
    base=read('s138-lock.json')
    assert base['code']==pins() and base['seal']==digest('s138-seal.json')
    assert base['events']==digest('s138-events.npz') and base['groups']==digest('s138-groups.npy')
    seal=read('s138-seal.json')
    assert seal['truth']==digest('s138-truth.json') and seal['preflight']==digest('s138-preflight.json')
    return [np.load(ROOT/f's138-{k}.npy',allow_pickle=False) for k in ('groups','distances','decisions')]


def audit(blinded):
    ids=index()
    truth=read('s138-truth.json')
    assert np.array_equal(truth['index'],ids)
    target=[]
    mapping=[]
    rows=[]
    with np.load(ROOT/'s138-events.npz',allow_pickle=False) as z:
        for d,r in np.ndindex(8,2):
            i=2*d+r
            assert np.array_equal(groups(ids,d,r),blinded[i])
            perm=np.random.default_rng([261231138,d,100*r+8]).permutation(3)
            mapping.append(np.argsort(perm))
            meta=truth['settings'][d][r]
            t=meta['site']
            assert np.flatnonzero(np.ptp(meta['delays'],axis=0)).tolist()==[t]
            target.append(t)
            expect=np.array(meta['samples'])*88200
            noise=[]
            tracks=[]
            for j in range(2):
                for a in ('wh','ac'):
                    get=lambda c:z[str(ids[d,c,j,r])+'_'+a]
                    x=np.stack([get(c) for c in range(18)])
                    assert x.shape==(18,30) and np.all(np.diff(x,axis=1)>0)
                    n=get(18)
                    assert np.all(np.diff(n)>0)
                    noise.append(n)
                    tracks.extend(list(x))
                    err=int(np.max(abs(x-expect)))
                    assert err<=35*US
                    rows.append(dict(context=i,ms=j*30,detector=a,noise=len(n),max_error=err,
                         site_range=int(np.ptp(x[:,t])),other_max=int(np.ptp(np.delete(x,t,1),axis=0).max())))
            assert np.ptp(np.stack(tracks),axis=0).max()<=70*US
            assert min(map(len,noise))<10 or len(set(map(len,noise)))!=1 or np.ptp(np.stack(noise),axis=0).max()>70*US
    return target,mapping,rows


def classify(dist,chosen,targets,mapping):
    rows=[]
    good=np.zeros((5,16,3,2),bool)
    for a,i,p,j in np.ndindex(5,16,3,2):
        b=mapping[i][p]
        t=targets[i]
        loc,floor,k=map(int,chosen[a,i,b,j])
        x,y,z,l,r,u,v=map(int,dist[a,i,b,j,t])
        ok=loc==t and k==(2 if p==2 else 1)
        good[a,i,p,j]=ok
        rows.append(dict(method=METHODS[a],context=i,sweep='LSJ'[p],ms=30*j,target=t,selected=loc,
                         above=floor,call='AGJ'[k],located=int(loc==t),correct=int(ok),
                         c1=x/SCALE,c3=y/SCALE,c9=z/SCALE,s1=(l+r)/(2*SCALE),s3=(u+v)/(2*SCALE)))
    return rows,good


def summarize(good,rows):
    summary=[]
    for a,m in enumerate(METHODS):
        for p,label in enumerate('LSJ'):
            subset=[r for r in rows if r['method']==m and r['sweep']==label]
            for j in (0,1,2):
                if j<2:
                    v=[r for r in subset if r['ms']==30*j]
                    loc=sum(r['located'] for r in v)
                    g,s,b=[sum(r['call']==c for r in v) for c in 'GJA']
                    both=int(good[a,:,p,j].sum())
                else:
                    loc=sum(x['located'] and y['located'] for x,y in zip(subset[::2],subset[1::2]))
                    g,s=[sum(x['call']==y['call']==c for x,y in zip(subset[::2],subset[1::2])) for c in 'GJ']
                    b=16-g-s
                    both=int(good[a,:,p].all(1).sum())
                summary.append(dict(method=m,sweep=label,placement=('0','30','both')[j],
                                    located=loc,graded=g,switch=s,unresolved=b,correct=both))
    allok=good.all(axis=(2,3))
    trials=[dict(context=i,**{m:int(allok[a,i]) for a,m in enumerate(METHODS)},
                 joint=int(allok[0,i] and allok[1,i])) for i in range(16)]
    k=sum(row['joint'] for row in trials)
    n=tail(k)
    usable=int(allok[3].sum())>=13
    gates=dict(complete={m:int(allok[a].sum()) for a,m in enumerate(METHODS)},joint=k,tail=n,
               denominator=65536,usable=usable,passed=usable and 40*n<=65536)
    return summary,trials,gates


def main(check):
    tic=time.process_time()
    ids,d,c=checked()
    target,mapping,det=audit(ids)
    calls,ok=classify(d,c,target,mapping)
    summary,trials,gates=summarize(ok,calls)
    hashes={}
    for k,v in dict(detectors=det,calls=calls,summary=summary,trials=trials,gates=gates).items():
        name='s138-'+k+('.json' if k=='gates' else '.csv')
        output(name,encode(v) if k=='gates' else tab(v),check)
        hashes[name]=digest(name)
    output('s138-ledger.json',encode(dict(blind=digest('s138-blind.json'),outputs=hashes)),check)
    print('PASS S138 score',digest('s138-ledger.json'),'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
