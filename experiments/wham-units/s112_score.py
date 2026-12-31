"""S112 score the locked one-recording projections only."""
from pathlib import Path
import sys,math,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,ARMS,TICK,sources,index,digest,read,encode,tab,output

BANDS=('broad','near','all')
EPS=1.e-9


def data(p):
    noise=[]
    for bank in (102,99):
        ix=index(bank)
        truth=read(f's{bank}-truth.json')
        assert np.array_equal(ix,truth['index'])
        times=p[f'times{bank}']
        counts=p[f'counts{bank}']
        keep=p[f'keep{bank}']
        assert keep[ix[:,:4]].all() and not keep[ix[:,4]].any()
        target=np.empty((24,2,4,30))
        for d,r in np.ndindex(24,2):
            source=truth['settings'][d][r]
            ticks=np.array(source['samples'])*88200
            target[d,r]=np.asarray(source['delays'])*1000
            for c in range(5):
                ids=ix[d,c,:,r]
                if c==4:
                    for j,i in enumerate(ids):
                        noise.append(dict(bank=bank,draw=d,render=r,placement=j,wh=int(counts[i,0]),
                                          ac=int(counts[i,1]),eligible=int(keep[i])))
                else:
                    assert (counts[ids]==30).all() and abs(times[ids]-ticks).max()<=35*TICK
                    assert np.ptp(times[ids].reshape(-1,30),axis=0).max()<=70*TICK
    assert len(noise)==288 and not any(x['eligible'] for x in noise)
    # Last iteration is S99. Axes: draw, rendering, law, event, placement.
    assert bank==99
    assert abs(target).max()<=5000
    scores={}
    for a in ARMS:
        raw=p[a]
        assert np.isfinite(raw).all() and not np.any(raw[~keep])
        assert abs(np.mean(raw[keep]**2,axis=1)-1).max()<1.e-9
        assert abs(raw[keep].mean(axis=1)).max()<1.e-7
        scores[a]=raw[ix[:,:4]].transpose(0,3,1,4,2)
    return target,scores,noise


def differences(y,p,task):
    if task=='I':
        i,j=np.triu_indices(30,1)
        z=y[:,:,3]
        u=p[:,:,3]
        delta=z[...,i]-z[...,j]
        score=u[...,i,:]-u[...,j,:]
    else:
        assert task=='matched'
        i,j=np.triu_indices(4,1)
        delta=(y[:,:,i,:]-y[:,:,j,:]).reshape(24,2,-1)
        score=(p[:,:,i]-p[:,:,j]).reshape(24,2,-1,2)
    assert delta.shape==(24,2,435 if task=='I' else 180) and (delta!=0).all()
    return abs(delta),score*np.sign(delta)[...,None]


def orders(g,x,band):
    m={'broad':g>1000,'near':g<=250,'all':g>0}[band]
    c=(x>EPS).all(-1)
    r=(x< -EPS).all(-1)
    t=(abs(x)<=EPS).any(-1)
    n=m.sum(-1)
    pos,neg,tie=[(a&m).sum(-1) for a in (c,r,t)]
    mix=n-pos-neg-tie
    assert (mix>=0).all()
    den=np.maximum(1,n)
    return np.stack((n,pos,neg,tie,mix),-1),pos/den,neg/den


def paired(a,b):
    return a[:,0]*a[:,1]+b[:,0]*b[:,1]


def cross(c,r,signs):
    # For rendering pairs across different draws, use the sum and difference coordinates.
    stable=(c+r).sum(1)
    signed=(signs*(c-r).reshape(1,48)).reshape(len(signs),24,2).sum(-1)
    def distinct(s):
        return s.sum(axis=-1)**2-(s*s).sum(axis=-1)
    return (distinct(stable)+distinct(signed))/(2*24*23*4)


def aggregate(arm,task,band,counts,c,r,flips):
    q=paired(c,r)
    x=float(cross(c,r,np.ones((1,48)))[0])
    assert x>=-1e-12 and x<=1+1e-12
    exceed=prob=None
    if task=='I':
        null=cross(c,r,flips)
        exceed=int(np.sum(null>=x-1.e-12))
        prob=(1+exceed)/8192
    wins=int((q>=.64).sum())
    yes=None
    if band=='broad' and task=='I':
        yes=int(wins>=18 and x>=.64 and prob<=.0125)
    n,ok,rev,tie,mix=map(int,counts.sum(axis=(0,1)))
    row=dict(arm=arm,task=task,band=band,pairs=n,empty=int((counts[...,0]==0).sum()),C=ok,R=rev,
             ties=tie,discordant=mix,pooled_stable=(ok+rev)/n if n else 0.,
             avg_stable=float(np.mean(c+r)),avg_q=float(q.mean()),median_q=float(np.median(q)),
             successes=wins,X=x,exceed=exceed,p=prob,passes=yes)
    return row,q


def decision(main,qs):
    controls=bool(main['U'] and not main['T'])
    transfer=bool(main['H'] and controls)
    diff=[]
    for other in ('B','D'):
        d=qs['H']-qs[other]
        md=float(np.median(d))
        wins=int((d>1.e-10).sum())
        diff.append(dict(against=other,median=md,wins=wins,advantage=transfer and md>=.05 and wins>=18))
    return dict(controls=controls,transfer=transfer,contrasts=diff)


def main(check):
    start=time.process_time()
    lock=read('s112-lock.json')
    assert sources(False)==(lock['files'],lock['bulk']) and digest('s112-blind.npz')==lock['projections']
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        y,scores,noise=data(p)
    flips=np.where(np.random.default_rng(261231112).random((8191,48))<.5,-1.,1.)
    rows=[]
    details=[]
    flags,qs={},{}
    for arm,v in scores.items():
        for task in ('I','matched'):
            g,z=differences(y,v,task)
            for band in BANDS:
                counts,c,r=orders(g,z,band)
                row,q=aggregate(arm,task,band,counts,c,r,flips)
                rows.append(row)
                for i in range(24):
                    line=dict(arm=arm,task=task,band=band,draw=i)
                    for f in (0,1):
                        for h,col in zip(('n','C','R','tie','discordant'),counts[i,f]):
                            line[h+str(f)]=int(col)
                    line['Q']=float(q[i])
                    details.append(line)
                if row['passes'] is not None:
                    flags[arm]=row['passes']
                    qs[arm]=q
    assert len(rows)==30 and len(details)==720
    files={'s112-gates.json':encode(decision(flags,qs))}
    for name,items in [('summary',rows),('draws',details),('noise',noise)]:
        assert all(math.isfinite(x) for a in items for x in a.values() if isinstance(x,float))
        files['s112-'+name+'.csv']=tab(items)
    for name,buf in files.items():
        output(name,buf,check)
    meta=dict(lock=digest('s112-lock.json'),outputs={n:digest(n) for n in files})
    output('s112-ledger.json',encode(meta),check)
    elapsed=time.process_time()-start
    assert elapsed<900
    print('PASS S112 orientation-free scoring',digest('s112-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
