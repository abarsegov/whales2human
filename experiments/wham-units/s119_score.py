"""S119 matched prospective power and separate archival pilot."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.stats import binom,beta,binomtest
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,output,tab,encode,index,sources
from s118_lock import lag
from s119_core import N,BATCH,block,affine,direction,exact
from s119_lock import check_pins,pack
COUNT=16384
SIZES=[48,192,768]
PAIRS=['GS','GI']


def critical(n):
    x=int(binom.isf(.025,n,.5))+1
    assert binom.sf(x-1,n,.5)<=.025<binom.sf(x-2,n,.5)
    return x


def generate():
    base=np.empty((COUNT,4,5,2))
    dense=np.empty((256,5,2))
    for b in range(COUNT//BATCH):
        x=block(b)
        assert np.array_equal(abs(x),np.broadcast_to(abs(x[:,:1]),x.shape))
        y=x.reshape(-1,N)
        part=base[BATCH*b:BATCH*(b+1)]
        part[:,0]=exact(x)
        part[:,1]=affine(y).reshape(BATCH,5,2)
        part[:,2]=-lag(x)[...,None]
        part[:,3]=affine(abs(x[:,0]))[:,None,:]
        if b<2:
            dense[BATCH*b:BATCH*(b+1)]=affine(y,32).reshape(BATCH,5,2)
    assert np.isfinite(base).all() and np.isfinite(dense).all()
    return base,dense


def probability(win):
    q=.01/20
    l=beta.ppf(q,win,COUNT-win+1) if win else 0.
    u=beta.ppf(1-q,win+1,COUNT-win) if win<COUNT else 1.
    return np.array([l,win/COUNT,u])


def simulate(z,hi):
    rows=[]
    forecast=[]
    bounds={}
    null=True
    placebo=True
    stable=True
    for i,a in enumerate('EALMX'):
        for j,pair in enumerate(PAIRS):
            c,d=(0,j+1) if a!='X' else (j+1,j+3)
            x=z[:,i if i<4 else 1]
            delta=direction(x[:,c,j]-x[:,d,j])
            wins=int((delta==1).sum())
            losses=int((delta==-1).sum())
            lo,mid,up=probability(wins)
            changed=None
            p=None
            if a in 'AX':
                check=direction(hi[:,c,j]-hi[:,d,j])
                changed=int((check!=delta[:len(hi)]).sum())
                stable=stable and changed<=len(hi)*.01
            if a=='X':
                p=binomtest(wins,wins+losses).pvalue if wins+losses else 1.
                null=null and p>.005
            if a=='M':
                placebo=placebo and wins+losses==0
            key=pair if a!='X' else ('SS' if j==0 else 'II')
            rows.append(dict(method=a,pair=key,wins=wins,losses=losses,ties=COUNT-wins-losses,
                             low=lo,rate=mid,high=up,null_p=p,changed=changed))
            if a=='X':
                continue
            for n in SIZES:
                k=critical(n)
                vals=binom.sf(k-1,n,[lo,mid,up])
                forecast.append(dict(method=a,pair=key,n=n,critical=k,
                                     low=vals[0],power=vals[1],high=vals[2]))
                if a=='A':
                    bounds[n,j]=vals
    joint=[]
    for n in SIZES:
        v,w=(bounds[n,j] for j in range(2))
        joint.append(dict(n=n,low=float(max(0.,v[0]+w[0]-1)),high=float(min(v[2],w[2]))))
    result=dict(null=bool(null),placebo=bool(placebo),stable=bool(stable),joint=joint,
                adequate=joint[0]['low']>=.8)
    return rows,forecast,result


def archive():
    prior=read('s112-lock.json')
    assert sources(False)==(prior['files'],prior['bulk'])
    ids=index(99)
    truth=read('s99-truth.json')
    assert np.array_equal(ids.ravel(),np.ravel(truth['index']))
    loc=ids[:,:4].transpose(0,3,1,2).reshape(48,4,2)
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        keep=p['keep99']
        assert keep[loc].all() and (p['counts99'][loc]==30).all() and not keep[ids[:,4]].any()
    lock=np.load(ROOT/'s119-blind.npy',allow_pickle=False)
    y=np.array([truth['settings'][d][r]['delays'] for d in range(24) for r in range(2)])
    values=np.zeros((7,48,4,2,2,2))
    values[:5]=lock[:,loc]
    for i,x in enumerate([y,abs(y)],5):
        for j,level in enumerate((16,32)):
            u=affine(x.reshape(-1,N),level).reshape(48,4,2)
            values[i,:,:,:,j,:]=u[:,:,None,:]
    return values


def pilot(values):
    rows=[]
    hits={}
    stable=True
    for a,x in zip('HBDUTYM',values):
        hits[a]=[]
        for j,c in enumerate([2,3]):
            signs=direction(x[:,0,:,:,j]-x[:,c,:,:,j])
            victory=(signs==1).all(1)
            w,w2=map(int,victory.sum(0))
            losses=int((signs[:,:,0]==-1).all(1).sum())
            u,v=map(int,(signs[:,:,0]==1).sum(0))
            p=float(binom.sf(w-1,48,.5))
            changed=int((victory[:,0]!=victory[:,1]).sum())
            stable=stable and changed<=1 and ((w>=critical(48))==(w2>=critical(48)))
            hits[a].append(p<=.025)
            rows.append(dict(arm=a,pair=PAIRS[j],wins0=u,wins30=v,wins=w,losses=losses,
                             other=48-w-losses,p=p,dense=w2,changed=changed))
    controls=all(hits['Y']) and not any(hits['T']+hits['M'])
    return rows,dict(controls=controls,stable=stable,hits=hits)


def main(check):
    start=time.process_time()
    assert read('s119-lock.json')==dict(**check_pins(),scores=digest('s119-blind.npy'),eligible=384)
    x,dense=generate()
    tally,forecast,sim=simulate(x,dense)
    actual=archive()
    report,obs=pilot(actual)
    valid=sim['null'] and sim['placebo'] and sim['stable'] and obs['stable']
    permit=valid and sim['adequate'] and obs['controls'] and all(obs['hits']['H'])
    gates=dict(simulation=sim,pilot=obs,checks=valid,followup=permit,unit_claim=False)
    files={'s119-sim.npy':pack(x),'s119-dense.npy':pack(dense),'s119-archive.npy':pack(actual),
           's119-pairs.csv':tab(tally),'s119-power.csv':tab(forecast),'s119-pilot.csv':tab(report),
           's119-gates.json':encode(gates)}
    for n,b in files.items():
        output(n,b,check)
    result=dict(lock=digest('s119-lock.json'),outputs={n:digest(n) for n in files})
    output('s119-ledger.json',encode(result),check)
    elapsed=time.process_time()-start
    assert elapsed<1800
    print('PASS S119 calculations',digest('s119-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
