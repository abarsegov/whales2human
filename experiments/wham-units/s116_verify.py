"""Independent S116 verification with Beta tails and explicit reassignment."""
from pathlib import Path
import sys,time,math,itertools
import numpy as np
from scipy.special import betainc
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
import s114_verify as anchor_audit
from s116_score import win


def rankcheck():
    rows=iter(old.get('s116-benchmark.csv'))
    for n in [6,12,30,60,120]:
        best=[]
        for i,j in itertools.combinations(range(1,n+1),2):
            # U_i / (U_i + 1 - U_j) is Beta(i,n+1-j).
            p=1-betainc(i,n+1-j,.5)
            assert abs(float(win(i,j,n))-p)<1.e-12
            best.append(max(p,1-p))
        acc=math.fsum(best)/len(best)
        old.verify(next(rows),n=n,pairs=len(best),agreement=2*acc-1,loss=2*(1-acc),accuracy=acc)
    assert next(rows,None) is None


def mid(a):
    # Twice the absolute centered rank, allowing ties.
    return abs((a[:,None]>a[None,:]).sum(1)-(a[:,None]<a[None,:]).sum(1))


def cell(x,proxy,y,mask):
    events=[(a,b) for a,b in itertools.combinations(range(30),2) if mask[a]==mask[b]]
    i,j=map(np.array,zip(*events))
    rank=dict(U=mid(proxy),R=mid(y),M=abs(y))
    votes={key:np.sign(a[j]-a[i]) for key,a in rank.items()}
    state=np.sign(x[j]-x[i])
    row={k:float(v@state/len(events)) for k,v in votes.items()}
    for a,b in ('UR','RM','UM'):
        v,w=votes[a],votes[b]
        agree=int((v==w).sum())
        opp=int((v*w<0).sum())
        tied=len(events)-agree-opp
        name=a+b+'_'
        row[name+'same']=agree
        row[name+'tie']=tied
        row[name+'opposite']=opp
        row[name+'change']=float((w-v)@state/len(events))
        row[name+'bound']=(2*opp+tied)/len(events)
    return dict(n=len(events),minimum=len(events),**row)


def combine(cells):
    out={}
    for k in cells[0]:
        v=[row[k] for row in cells]
        if k=='minimum':
            out[k]=min(v)
        elif k=='n' or k.endswith(('_same','_tie','_opposite')):
            out[k]=sum(v)
        else:
            out[k]=math.fsum(v)/len(v)
    return out


def substitutions(data,y):
    sums=iter(old.get('s116-summary.csv'))
    draws=iter(old.get('s116-draws.csv'))
    baseline=old.get('s115-observed.csv')
    for a in 'HBDT':
        _,labels=anchor_audit.audit(data[a])
        for task in 'AW':
            allcells=[]
            agree=0
            for d in range(12):
                bits=[]
                for r,j in itertools.product(range(2),range(2)):
                    p=d*2+r
                    mask=labels[p,:,1-j] if task=='W' else np.zeros(30)
                    bits.append(cell(data[a][p+24,:,j],data['U'][p+24,:,j],y[p],mask))
                line=combine(bits)
                old.verify(next(draws),arm=a,task=task,draw=d+12,**line)
                allcells.extend(bits)
                agree+=int(line['U']*line['M']>0)
            line=combine(allcells)
            value=float(next(r for r in baseline if r['arm']==a)[task])
            assert abs(value-line['U'])<=1.e-12
            cert=int(abs(line['U'])-line['UM_bound']>0)
            old.verify(next(sums),arm=a,task=task,certified=cert,same_sign_draws=agree,**line)
            if a=='H' and task=='W':
                decision=(bool(cert),agree==12)
    assert next(draws,None) is None and next(sums,None) is None
    return decision


def randomize(y,data):
    counters=np.zeros((24,3),int)
    states=np.zeros((24,3,8192,7))
    for p in range(24):
        u=np.random.default_rng([261231116,24+p]).uniform(size=(8191,30))
        assert np.min(np.diff(np.sort(u,axis=1),axis=1))>0
        m=abs(y[p])
        real=[data[a][p+24] for a in 'HBDT']
        k=(m>=1250).astype(int)+(m>=3750)
        v=sum((m>=5000*d/6).astype(int) for d in [1,3,5])
        scores=np.stack(real+[np.column_stack((q,q)) for q in [m,k,v]],axis=1)
        for b in range(3):
            for sign in (-1,1):
                ids=np.flatnonzero((np.sign(y[p])==sign)&(m*3>b*5000)&(m*3<(b+1)*5000))
                if len(ids)<2:
                    continue
                rng=np.argsort(np.argsort(u[:,ids],axis=1),axis=1)
                assigned=np.vstack([m[ids],np.sort(m[ids])[rng]])
                low,high=np.triu_indices(len(ids),1)
                cmp=np.sign(assigned[:,high]-assigned[:,low])
                dx=scores[ids[high]]-scores[ids[low]]
                sign_score=np.where(dx.min(2)>0,1.,np.where(dx.max(2)<0,-1.,0.))
                counters[p,b]+=len(low)
                states[p,b]+=np.einsum('ij,jk->ik',cmp,sign_score)
            if counters[p,b]:
                states[p,b]/=counters[p,b]
    return counters,states


def tests(num,states):
    bands=iter(old.get('s116-bands.csv'))
    paths=iter(old.get('s116-paths.csv'))
    decisions={}
    for j,a in enumerate('HBDTMKV'):
        vals=[]
        probabilities=[]
        for b in range(3):
            agg=states[:,b,:,j].mean(0)
            count=int(sum(abs(z)+1.e-12>=abs(agg[0]) for z in agg[1:]))
            prob=(1+count)/8192
            vals.append(float(agg[0]))
            probabilities.append(prob)
            old.verify(next(bands),arm=a,band=b+1,pairs=int(num[:,b].sum()),available=int((num[:,b]>0).sum()),
                       effect=agg[0],exceed=count,p=prob)
            for p in range(24):
                old.verify(next(paths),arm=a,band=b+1,draw=12+p//2,render=p%2,n=num[p,b],effect=states[p,b,0,j])
        same=min(vals)>0 or max(vals)<0
        covered=min(np.count_nonzero(num,axis=0))>=18
        high=max(probabilities)
        decisions[a]=dict(max_p=high,common=same,coverage=bool(covered),passes=bool(covered and same and high<=1/80))
        if a=='K':
            assert vals[1]==0 and probabilities[1]==1
    assert next(bands,None) is None and next(paths,None) is None
    return decisions


def main():
    tic=time.process_time()
    old.check_files()
    record=old.read('s116-ledger.json')
    assert old.sha('s115-ledger.json')==record['prior']
    assert len(record['code'])==3 and len(record['outputs'])==6
    for n,h in {**record['code'],**record['outputs']}.items():
        assert old.sha(n)==h
    rankcheck()
    with np.load(P/'s112-blind.npz',allow_pickle=False) as archive:
        gold,loc=old.verify_paths(archive)
        y=gold[24:,3]
        data={a:archive[a][loc[:,3]].swapaxes(1,2) for a in 'HBDTU'}
        certificate,draws=substitutions(data,y)
        gates=tests(*randomize(y,data))
    assert gates['M']['passes'] and gates['V']['passes'] and not gates['K']['passes'] and not gates['T']['passes']
    expected=dict(arms=gates,controls=True,all_covered=True,reject_two_cuts=gates['H']['passes'],
                  sign_certified=certificate,agree_all_draws=draws,unit_claim=False)
    assert all(g['coverage'] for g in gates.values()) and old.read('s116-gates.json')==expected
    elapsed=time.process_time()-tic
    assert old.MAXERR<=1.e-8 and elapsed<600
    print('PASS S116 Beta ranks, 96 substitutions, 504 path bands, 21 reassignment counts and gates.',
          'Worst',old.MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
