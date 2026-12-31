"""S114. Scores only, whole draws split, no classes or delays in the detector."""
from pathlib import Path
import sys,time,math
import numpy as np
from scipy.special import ndtr
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,sources,output,tab,encode,index

ARM='HBDUT'
SIM='PQJLGN'
PANELS=256
CODE=['s114-plan.md','s114-clarification.md','s114_score.py','s114_examples.py']
PIN='1e5344ff0edbebf98228d1acca691b117099a914007e9f251d5899d967c2addf'
MID=.032032


def load():
    assert digest('s112-lock.json')==PIN
    lock=read('s112-lock.json')
    assert sources(False)==(lock['files'],lock['bulk'])
    assert digest('s112-blind.npz')==lock['projections']
    panels={}
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        for k in (99,102):
            ids=index(k)
            keep=p['keep'+str(k)]
            assert keep[ids[:,:4]].all() and not keep[ids[:,4]].any()
            assert (p['counts'+str(k)][ids[:,:4]]==30).all()
        order=index(99)[:,3].transpose(0,2,1).reshape(48,2)
        assert len(np.unique(order))==96
        for name in ARM:
            scores=p[name][order].transpose(0,2,1)
            assert np.max(abs(scores.mean(1)))<1.e-7 and np.max(abs((scores**2).mean(1)-1))<1.e-9
            panels[name]=scores
    return panels


def normalize(a):
    y=a-a.mean(1,keepdims=True)
    s=np.sqrt(np.mean(y*y,axis=1,keepdims=True))
    assert s.min()>0
    return y/s


def anchors(a):
    train=np.sort(a[:24].ravel())
    assert train.size==1440
    k=np.array([240,720,1200])
    c=(train[k-1]+train[k])/2
    assert (np.diff(c)>0).all()
    return c


def classify(values,c):
    return np.searchsorted((c[:-1]+c[1:])/2,values,side='right')


def detector(a):
    assert a.shape==(48,30,2) and np.isfinite(a).all()
    c=anchors(a)
    held=a[24:]
    labels=classify(held,c)
    agreement=(labels[:,:,0]==labels[:,:,1]).sum(1)
    mass=np.stack([(labels==k).sum(1) for k in range(3)],axis=-1)
    small=mass.min((1,2))
    passed=((agreement>=24)&(small>=3)).reshape(12,2).all(1)
    row=dict(a0=c[0],a1=c[1],a2=c[2],agreements=int(agreement.sum()),
             draws=int(passed.sum()),recurrence=int(passed.sum()>=9))
    valley=True
    for j in (0,1):
        for gap in (0,1):
            t=(held[:,:,j]-c[gap])/(c[gap+1]-c[gap])
            left=int(((t>=0)&(t<=.125)).sum())
            v=int(((t>=.375)&(t<=.625)).sum())
            right=int(((t>=.875)&(t<=1)).sum())
            for code,number in zip('LVR',(left,v,right)):
                row[f'{code}{j}{gap}']=number
            valley &= left>=10 and right>=10 and 2*v<=left+right
    row.update(valleys=int(valley),fire=int(valley and row['recurrence']))
    return row,labels,agreement,small,passed


def cdf(x):
    return (ndtr((x+1)/.144)+ndtr(x/.144)+ndtr((x-1)/.144))/3


def inverse(p):
    assert p.min()>0 and p.max()<1
    lo=np.full_like(p,-4.)
    hi=np.full_like(p,4.)
    for _ in range(58):
        mid=(lo+hi)/2
        mask=cdf(mid)<p
        lo=np.where(mask,mid,lo)
        hi=np.where(mask,hi,mid)
    x=(lo+hi)/2
    assert np.max(abs(cdf(x)-p))<=1.e-12
    return x


def control(i):
    def gen(stream):
        return np.random.default_rng([261231114,i,stream])
    u=gen(0).random((48,30))
    z,w,e0,e1,g,z2,w2,e2=[gen(k).normal(size=u.shape) for k in range(1,9)]
    e=np.stack((e0,e1),-1)
    k=np.floor(3*u)
    x=k-1+.144*z
    quant,recovered=inverse(np.stack([u,cdf(x)]))
    err=float(abs(x-recovered).max())
    assert err<=2.e-8
    signal=dict(P=k-1,Q=quant,J=.5*(np.tanh(36*(u-1/3))+np.tanh(36*(u-2/3))),
                L=math.sqrt(8)*(u-.5),G=math.sqrt(2/3)*g)
    twin=normalize((recovered+.108*w)[:,:,None]+.1*e)
    rows=[]
    def half(a,b):
        return float(np.mean((a[24:]-b[24:])**2)/2)
    for name in SIM:
        if name=='N':
            raw=e
        else:
            s=signal[name]
            base=s+.108*w
            if name!='Q':
                base=base+.144*z
            raw=base[:,:,None]+.1*e
        results,labels,*_=detector(normalize(raw))
        row=dict(panel=i,arm=name,**results,correct=None,shift=None,fresh=None,above=None)
        if name=='P':
            row['correct']=int((labels==k[24:,:,None]).sum())
            other,lab,*_=detector(twin)
            assert np.array_equal(lab,labels)
            assert all(other[n]==v for n,v in results.items() if n not in ('a0','a1','a2'))
        if name in 'PQJL':
            fresh=s+.108*w2+.1*e2
            if name!='Q':
                fresh=fresh+.144*z2
            row['shift']=half(raw[:,:,0],raw[:,:,1])
            row['fresh']=half(raw[:,:,0],fresh)
            row['above']=int(row['fresh']>MID)
        rows.append(row)
    return rows,err


def wilson(n,total):
    z=1.959963984540054
    p=n/total
    center=(p+z*z/(2*total))/(1+z*z/total)
    half=z*math.sqrt(p*(1-p)/total+z*z/(4*total**2))/(1+z*z/total)
    return max(0.,center-half),min(1.,center+half)


def summarize(rows):
    summary=[]
    for name in SIM:
        members=[a for a in rows if a['arm']==name]
        assert len(members)==PANELS
        row=dict(arm=name,panels=PANELS,agreement=sum(a['agreements'] for a in members)/(720*PANELS))
        for key in ['recurrence','valleys','fire']:
            n=sum(a[key] for a in members)
            row[key]=n
            row[key+'_rate']=n/PANELS
            row[key+'_lo'],row[key+'_hi']=wilson(n,PANELS)
        for key,norm in [('correct',1440),('shift',1),('fresh',1),('above',1)]:
            row[key]=None if members[0][key] is None else sum(a[key] for a in members)/(PANELS*norm)
        summary.append(row)
    by={r['arm']:r for r in summary}
    success=by['P']['fire_rate']>=.8 and all(by[a]['fire_rate']<=.05 for a in 'QJLGN')
    intervention=by['Q']['above']<=.05 and all(by[a]['above']>=.95 for a in 'PJL')
    return summary,dict(empirical_screen=success,fresh_check=intervention,
                        identical_score_laws=True,allow_unit_claim=False,previous_stops=True)


def main(check):
    start=time.process_time()
    data=load()
    observed,draws,controls=[],[],[]
    for name,a in data.items():
        row,_,count,small,flags=detector(a)
        observed.append(dict(arm=name,**row))
        for i in range(12):
            draws.append(dict(arm=name,draw=12+i,agree0=count[2*i],agree1=count[2*i+1],
                              min0=small[2*i],min1=small[2*i+1],passed=int(flags[i])))
    worst=0.
    for panel in range(PANELS):
        rows,err=control(panel)
        worst=max(worst,err)
        controls.extend(rows)
    summary,decision=summarize(controls)
    files={'s114-gates.json':encode(decision)}
    for n,table in [('observed',observed),('draws',draws),('panels',controls),('summary',summary)]:
        assert all(v is None or isinstance(v,str) or math.isfinite(v) for r in table for v in r.values())
        files['s114-'+n+'.csv']=tab(table)
    for n,b in files.items():
        output(n,b,check)
    ledger=dict(lock=PIN,code={n:digest(n) for n in CODE},outputs={n:digest(n) for n in files})
    output('s114-ledger.json',encode(ledger),check)
    elapsed=time.process_time()-start
    assert elapsed<800
    print('PASS S114 blind panels',digest('s114-ledger.json'),'coupling',worst,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
