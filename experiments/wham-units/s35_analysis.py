"""S35. Retrospective decomposition of the frozen S34 full-interval predictions."""
from pathlib import Path
from fractions import Fraction
from math import comb
import json,csv,sys,time,hashlib
from itertools import combinations
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s34_propose import choose,ARMS,VIEWS,sha,code,read,save
from s34_source import latent

PANELS={'Triple':('Binary','Exact'),'Random':('Coin','IID')}
ARMS=tuple(ARMS)
BANDS=('Low','Mid','High')
TESTS=('FF','VV','VF','FV','Low','Other','All')
STATES=('timing','orientation','evidence','competition','hit')
DEN=88200
STEP=1536*16000
INPUTS={
    "s34-tracks.npz": "3f0193c929662d75c6a58f3d7bca885fc19c795d11e51362084774d9072a2043",
    "s34-truth.csv": "64f31163c9f77223d04810697a85bd9fffb8a969b7fad996f9f5794b0dd3b3ed",
    "s34-results.csv": "c5f936329c2b324f0456d714c7064e33d7188445f5aa212ff9f6a809c24edb09",
    "s34-ledger.json": "1f85a7ef3ac91730866239d17cd9105375fec6ba0e55622de6985e485ac704c7"
}
SCRIPTS={'s34_source.py':'c2fba6a9cc4996610e14a3d76fb14dba9525274c12c12c7f456943ca71ffeee9',
         's34_propose.py':'d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624',
         's34_check.py':'1f8e1793f4b2b7f4e8554d97e1575b3e2a0750312a9fcebd537f021bf3b25c1b',
         's34_exact_check.py':'c8f18bae991944022b32b939ccc3f1b1fab7382aee9d321125b6ab660437689b'}


def file(n):
    return ROOT/('s35-'+n+'.csv')


def expect(m,k,r):
    """Probability of an odd residual error count. Treat r positions as draws."""
    return sum(Fraction(comb(k,j)*comb(m-k,r-j),comb(m,r))
               for j in range(r+1) if (r-j)%2 and j<=k and r-j<=m-k)


def toy():
    for n in range(3,10):
        for k in range(n+1):
            for r in range(4):
                v=sum(len(set(range(r))-set(s))%2 for s in combinations(range(n),k))
                assert expect(n,k,r)==Fraction(v,comb(n,k))
    assert expect(3,0,2)==0 and expect(3,1,2)==Fraction(2,3)
    print('Hypergeometric law agrees with exhaustive small correction sets',flush=True)


def match(ts,target):
    links=abs(ts[:,None]-target[None,:])<=STEP
    assert np.all(links.sum(0)<=1) and np.all(links.sum(1)<=1)
    ids=np.full(len(ts),-1,dtype=int)
    p,e=np.where(links)
    ids[p]=e
    return ids


def parity(meta,signs,ids,z,starts,q):
    lookup={int(j):i for i,j in enumerate(ids) if j>=0}
    m=len(lookup)
    k=sum(abs(z[j])<.30 for j in lookup)
    hist=[0]*4
    low_wrong=other_wrong=0
    for j in starts:
        if j not in lookup:
            continue
        p=lookup[j]
        if p+2>=len(ids) or not np.array_equal(ids[p:p+3],np.arange(j,j+3)):
            continue
        x=z[j:j+3]
        s=signs[p:p+3]
        errors=s!=np.sign(x)
        r=int(errors.sum())
        assert np.prod(np.sign(x))==q and (np.prod(s)!=q)==bool(r%2)
        hist[r]+=1
        low_wrong+=int(np.sum(errors & (abs(x)>=.30))%2)
        other_wrong+=int(np.sum(errors & (abs(x)<.30))%2)
    average=sum(c*expect(m,k,r) for r,c in enumerate(hist) if c)
    return dict(**meta,matched=m,low=k,groups=len(starts),complete=sum(hist),
                e0=hist[0],e1=hist[1],e2=hist[2],e3=hist[3],wrong=hist[1]+hist[3],
                low_wrong=low_wrong,other_wrong=other_wrong,expected=float(average))


def build():
    truth={(int(r['draw']),r['case']):r for r in read(ROOT/'s34-truth.csv') if r['window']=='Full'}
    with np.load(ROOT/'s34-tracks.npz',allow_pickle=False) as z:
        ticks=z['ticks']
        scores=z['pred'][:,:,:,1]
        masks=z['keep'].astype(bool)
        lookup={k:n for n,k in enumerate(zip(z['draw'],z['case'],z['view']))}
        assert tuple(z['arms'])==ARMS and len(lookup)==864
    events,errors,products,tasks=[],[],[],[]
    for i in range(24):
        positions,groups,_,q,levels=latent(i)
        active=np.flatnonzero((positions>=32000)&(positions<160000))
        target=positions[active]*DEN
        valid=groups[(groups>=active[0])&(groups+2<=active[-1])]-active[0]
        for panel,names in PANELS.items():
            f,z=[levels[c][active] for c in names]
            assert np.array_equal(np.sign(f),np.sign(z))
            starts=valid if panel=='Triple' else np.array([],dtype=int)
            orient=q if len(starts) else 0
            for name in names:
                t=truth[i,name]
                assert np.array_equal(np.fromstring(t['samples'],sep=' ',dtype=int)*DEN,target)
                assert np.array_equal(np.fromstring(t['signs'],sep=' ',dtype=int),np.sign(z))
                assert np.array_equal(np.fromstring(t['starts'],sep=' ',dtype=int),starts)
                assert int(t['q'])==orient
            bands=np.searchsorted([.30,.60],abs(z),side='right')
            for a,arm in enumerate(ARMS):
                for vi,v in enumerate(VIEWS):
                    meta=dict(draw=i,panel=panel,arm=arm,view=v)
                    for bi,base in enumerate(('F','V')):
                        row,opp=[lookup[i,names[j],v] for j in (bi,1-bi)]
                        frames=np.flatnonzero(masks[row,a])
                        ts=ticks[vi,frames]
                        assert (ts>=0).all()
                        ids=match(ts,target)
                        ok=ids>=0
                        real=np.where(ok,np.sign(z[ids]),0).astype(int)
                        mag=np.where(ok,abs(z[ids]),0.)
                        own=np.where(scores[row,a,frames]>=0,1,-1)
                        alt=np.where(scores[opp,a,frames]>=0,1,-1)
                        for ix,j in enumerate(frames):
                            events.append(dict(**meta,base=base,index=ix,frame=j,tick=ts[ix],event=ids[ix],
                                               truth=real[ix],magnitude=mag[ix],sign=own[ix],other=alt[ix]))
                        for b,label in enumerate(BANDS):
                            good=ok & (bands[ids]==b)
                            errors.append(dict(**meta,base=base,band=label,total=int(sum(bands==b)),
                                      matched=int(good.sum()),errors=int(np.sum(good & (own!=real)))))
                        variants={base+base:own,base+('V' if bi==0 else 'F'):alt}
                        if base=='V':
                            variants.update(Low=np.where(ok & (mag<.30),real,own),
                                            Other=np.where(ok & (mag>=.30),real,own),
                                            All=np.where(ok,real,own))
                            if panel=='Triple':
                                products.append(parity(dict(draw=i,arm=arm,view=v),own,ids,z,starts,q))
                        for test,x in variants.items():
                            tasks.append((dict(**meta,test=test),x,ids,starts,orient))
    assert len(errors)==4608 and len(products)==384 and len(tasks)==5376
    save(file('events'),events)
    save(file('bands'),errors)
    save(file('parity'),products)
    return tasks,events,errors,products


def decision(meta,x,ids,starts,orient):
    _,c=choose(x)
    assert c['rule']=='Conditional'
    matches=f1=best=0
    feasible=correct=passed=False
    if len(starts):
        for a in range(3):
            n=(len(x)-a)//3
            if n<6:
                continue
            g=ids[a:a+n*3].reshape(-1,3)
            m=int(np.sum(np.isin(g[:,0],starts)&(np.diff(g,axis=1)==1).all(1)))
            f=2*m/(n+len(starts))
            best=max(best,f)
            if (c['k'],c['a'])==(3,a):
                matches,f1=m,f
            if f>=.90:
                feasible=True
                q=1 if np.sum(x[a:a+n*3].reshape(n,3).prod(1))>=0 else -1
                if q==orient:
                    correct=True
                    passed|=180*int(c['counts'].split()[2+a])<=c['paths']
    located=int(f1>=.90 and c['q']==orient)
    detected=located*c['call']
    assert not detected or passed
    state=('control' if not len(starts) else 'timing' if not feasible else
           'orientation' if not correct else 'evidence' if not passed else 'competition' if not detected else 'hit')
    return dict(**meta,**c,matches=matches,f1=float(f1),best=float(best),timing=int(feasible),located=located,
                detected=detected,state=state)


def replay(tasks):
    old={(int(r['draw']),r['case'],r['arm'],r['view']):r for r in read(ROOT/'s34-results.csv')
         if r['window']=='Full' and r['rule']=='Conditional'}
    out=[]
    count=0
    for t in sorted(tasks,key=lambda x:len(x[1])):
        r=decision(*t)
        if r['test'] in ('FF','VV'):
            case=PANELS[r['panel']][int(r['test']=='VV')]
            ref=old[r['draw'],case,r['arm'],r['view']]
            for name in ref:
                if name in ('case','window'):
                    continue
                if name in ('b','f1','best'):
                    assert abs(float(ref[name])-r[name])<1e-14
                else:
                    assert ref[name]==str(r[name]),(name,ref[name],r[name])
            count+=1
        out.append(r)
    assert count==1536
    print('Reproduced both original rows including all integer counts:',count,flush=True)
    save(file('results'),out)
    return out


def summarize(results,events,errors,products):
    summary,byband,totals=[],[],[]
    for arm in ARMS:
        for panel in PANELS:
            def part(rows):
                return [r for r in rows if r['arm']==arm and r['panel']==panel]
            for test in TESTS:
                rows=[r for r in part(results) if r['test']==test]
                split=[[r for r in rows if r['draw']==i] for i in range(24)]
                assert all(len(d)==4 for d in split)
                joint={k:sum(all(r[k] for r in d) for d in split) for k in ('timing','located','detected')}
                views={'v_'+k:sum(r[k] for r in rows) for k in ('timing','located','detected','call')}
                states={'s_'+k:sum(r['state']==k for r in rows) for k in STATES}
                assert sum(states.values())==(96 if panel=='Triple' else 0)
                summary.append(dict(arm=arm,panel=panel,test=test,**joint,any_call=sum(any(r['call'] for r in d) for d in split),
                                    **views,**states))
            records=part(errors)
            peaks=part(events)
            for base in ('F','V'):
                entries=[r for r in records if r['base']==base]
                for band in (*BANDS,'Total'):
                    rows=[r for r in entries if r['band']==band or band=='Total']
                    sums={k:sum(r[k] for r in rows) for k in ('total','matched','errors')}
                    extra=more=''
                    if band=='Total':
                        extra=sum(r['base']==base and r['event']<0 for r in peaks)
                        assert sums['matched']+extra==sum(r['base']==base for r in peaks)
                    if band=='Low' and base=='V':
                        more=sum(sum((1 if r['base']=='V' else -1)*r['errors'] for r in records
                                     if r['draw']==i and r['band']=='Low')>0 for i in range(24))
                    byband.append(dict(arm=arm,panel=panel,base=base,band=band,**sums,
                                      missed=sums['total']-sums['matched'],extra=extra,more_draws=more))
        rows=[r for r in products if r['arm']==arm]
        cols={k:sum(r[k] for r in rows) for k in rows[0] if k not in ('draw','arm','view')}
        def beats(i):
            d=[r for r in rows if r['draw']==i]
            delta=sum(sum(r['e'+str(t)]*expect(r['matched'],r['low'],t) for t in range(4))
                      -r['low_wrong'] for r in d)
            return delta>0
        totals.append(dict(arm=arm,**cols,beats=sum(map(beats,range(24)))))
    for label,data in zip(('summary','errors','products'),(summary,byband,totals)):
        save(file(label),data)


def main():
    start=time.process_time()
    assert __debug__
    assert all(sha(ROOT/k)==v for k,v in INPUTS.items()) and all(code(k)==v for k,v in SCRIPTS.items())
    toy()
    tasks,events,errors,products=build()
    results=replay(tasks)
    summarize(results,events,errors,products)
    paths=[file(k) for k in ('events','bands','parity','results','summary','errors','products')]
    scripts=[*SCRIPTS,'s34_select.py','s28_select.py','s35_analysis.py','s35_check.py','s35_events_check.py','s35-plan.md']
    ledger=dict(inputs=INPUTS,code={k:code(k) for k in scripts},outputs={p.name:sha(p) for p in paths},
                bytes=sum(p.stat().st_size for p in paths),events=len(events),decisions=len(results),
                numpy=np.__version__,python=sys.version.split()[0],cpu=time.process_time()-start)
    assert ledger['cpu']<1800 and ledger['bytes']<192*1024**2
    with (ROOT/'s35-ledger.json').open('x',encoding='utf8') as f:
        json.dump(ledger,f,indent=2)
    print({k:v for k,v in ledger.items() if k not in ('inputs','code','outputs')})


if __name__=='__main__':
    main()
