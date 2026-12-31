"""S115 paired measurement probe. Only scores and the event proxy enter measure()."""
from pathlib import Path
import sys,time,math
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,encode,output,tab
import s114_score as prev

OLD='9c85414cba53613c75d45b3f639e226aa4c46d78472f7556a45a61a4beb1be44'
CODE=('s115-plan.md','s115_score.py','s115_calibrate.py','s115_examples.py')
ARMS=('P','Q','J','L','G','N','P20','Q20','C','O')
I,J=np.triu_indices(30,1)


def pins():
    assert digest('s114-ledger.json')==OLD
    log=read('s114-ledger.json')
    assert digest('s112-lock.json')==log['lock']==prev.PIN
    assert read('s112-lock.json')['projections']==digest('s112-blind.npz')
    for n,h in log['code'].items():
        assert digest(n)==h
    return dict(prior=OLD,code={n:digest(n) for n in CODE})


def measure(x,y,compare=None):
    assert x.shape==y.shape==(48,30,2) and np.isfinite(y).all()
    result,_,*_=prev.detector(x)
    labels=prev.classify(x,prev.anchors(x))
    f=abs(rankdata(y,axis=1,method='average')-15.5)
    votes=np.sign(x[:,I]-x[:,J])*np.sign(f[:,I]-f[:,J])
    if compare is not None:
        assert np.array_equal(compare[0],labels) and np.array_equal(compare[1],votes)
    same=labels[:,I,::-1]==labels[:,J,::-1]
    counts=same.sum(1)
    assert counts.min()>=135
    allpairs=votes.mean(1)
    within=(votes*same).sum(1)/counts
    rows=[]
    for path in range(24,48,2):
        sl=slice(path,path+2)
        rows.append(dict(draw=path//2,A=allpairs[sl].mean(),W=within[sl].mean(),
                         n=int(counts[sl].sum()),minimum=int(counts[sl].min())))
    test=counts[24:]
    row=dict(train=allpairs[:24].mean(),A=allpairs[24:].mean(),W=within[24:].mean(),
             n=int(test.sum()),minimum=int(test.min()),recurrence=result['recurrence'],
             valleys=result['valleys'])
    return row,rows,(labels,votes)


def generate(panel,calibration):
    def gen(k):
        return np.random.default_rng([261231115,panel,k])
    u=gen(0).random((48,30))
    z,w,e0,e1,g=[gen(k).normal(size=u.shape) for k in range(1,6)]
    e=np.stack([e0,e1],-1)
    s=np.where(gen(6).random(u.shape)<.5,-1.,1.)
    v=gen(7).normal(size=u.shape)
    shared=np.floor(3*u)-1+.144*z
    noise=.144*z+.108*w
    def norm(base):
        return prev.normalize(base[:,:,None]+.10*e)
    def proxy(h,sd=.05):
        return np.repeat((s*(h+sd*v))[:,:,None],2,axis=2)
    ordinary=proxy(u)
    scores={'P':norm(shared+.108*w),'Q':norm(prev.inverse(u)+.108*w)}
    for a,x in scores.items():
        yield a,x,ordinary,None
    if calibration:
        return
    for a,base in [('J',.5*(np.tanh(36*(u-1/3))+np.tanh(36*(u-2/3)))+noise),
                   ('L',math.sqrt(8)*(u-.5)+noise),('G',math.sqrt(2/3)*g+noise)]:
        yield a,norm(base),ordinary,None
    yield 'N',prev.normalize(e),ordinary,None
    for a,x in scores.items():
        yield a+'20',x,proxy(u,.20),None
    coord=prev.cdf(shared)
    inverse=prev.inverse(coord)
    assert abs(inverse-shared).max()<=2.e-8
    yield 'C',scores['P'],proxy(coord),norm(inverse+.108*w)
    yield 'O',scores['P'],np.roll(ordinary,1,axis=1),None


def rates(row,t):
    vote=int(abs(row['W'])<=t)
    good=int(min(abs(row['train']),abs(row['A']))>=.25 and row['train']*row['A']>0)
    return dict(voteP=vote,linked=good,screen=vote*good*row['recurrence']*row['valleys'])


def lock(check):
    start=time.process_time()
    meta=pins()
    rows=[]
    for i in range(128):
        for a,x,y,_ in generate(i,True):
            r=measure(x,y)[0]
            rows.append(dict(panel=i,arm=a,**r))
    p,q=[float(np.median([abs(r['W']) for r in rows if r['arm']==a])) for a in 'PQ']
    assert q>p>=0
    output('s115-calibration.csv',tab(rows),check)
    meta.update(mP=p,mQ=q,threshold=(p+q)/2,rows=digest('s115-calibration.csv'))
    output('s115-lock.json',encode(meta),check)
    elapsed=time.process_time()-start
    assert elapsed<600
    print('PASS S115 calibration',digest('s115-lock.json'),'CPU',round(elapsed,2))


def summarize(panels):
    summary=[]
    for a in ARMS:
        rows=[r for r in panels if r['arm']==a]
        assert len(rows)==256
        w=np.array([r['W'] for r in rows])
        q=np.quantile(abs(w),[.25,.5,.75])
        r=dict(arm=a,median_A=np.median([x['A'] for x in rows]),median_W=np.median(w),
               abs_lo=q[0],abs_mid=q[1],abs_hi=q[2],min_pairs=min(x['minimum'] for x in rows))
        for test in ('voteP','linked','screen'):
            n=sum(x[test] for x in rows)
            r[test]=n
            r[test+'_rate']=n/256
            r[test+'_lo'],r[test+'_hi']=prev.wilson(n,256)
        summary.append(r)
    by={r['arm']:r for r in summary}
    def pair(s):
        return by['P'+s]['voteP_rate']>=.90 and by['Q'+s]['voteP_rate']<=.10
    screen=by['P']['screen_rate']>=.80 and all(by[a]['screen_rate']<=.05 for a in 'QJLGNO')
    gates=dict(pair=pair(''),high_noise=pair('20'),screen=screen,shared_proxy_veto=True,
               unit_claim=False,earlier_stops=True)
    return summary,gates


def main(check):
    start=time.process_time()
    manifest=read('s115-lock.json')
    assert all(manifest[k]==v for k,v in pins().items())
    assert manifest['rows']==digest('s115-calibration.csv')
    t=manifest['threshold']
    assert 0<=manifest['mP']<t<manifest['mQ'] and 2*t==manifest['mP']+manifest['mQ']
    panels=[]
    for i in range(128,384):
        for a,x,y,twin in generate(i,False):
            row,_,data=measure(x,y)
            decision=rates(row,t)
            if twin is not None:
                r=measure(twin,y,data)[0]
                assert r==row and decision==rates(r,t)
            panels.append(dict(panel=i,arm=a,**row,**decision))
    summary,gates=summarize(panels)
    data=prev.load()
    obs=[]
    draws=[]
    for arm in ('H','B','D','T','Hshift'):
        y=data['U'] if arm!='Hshift' else np.roll(data['U'],1,axis=1)
        row,d,_=measure(data[arm[0]],y)
        obs.append(dict(arm=arm,**row,**rates(row,t)))
        draws.extend(dict(arm=arm,**b) for b in d)
    files={'s115-gates.json':encode(gates)}
    for n,table in [('summary',summary),('observed',obs),('draws',draws),('panels',panels)]:
        assert all(isinstance(v,str) or math.isfinite(v) for r in table for v in r.values())
        files['s115-'+n+'.csv']=tab(table)
    for n,b in files.items():
        output(n,b,check)
    ledger=dict(lock=digest('s115-lock.json'),outputs={n:digest(n) for n in files})
    output('s115-ledger.json',encode(ledger),check)
    elapsed=time.process_time()-start
    assert elapsed<900
    print('PASS S115 independent panels',digest('s115-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
