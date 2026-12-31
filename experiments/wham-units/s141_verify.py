"""Independent fit, decomposition, event flags and decision audit of sealed S141 cells."""
from pathlib import Path
import math,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s139_verify import sha,read,rows,check
from s140_verify import training,refit
from s141_common import P,locked

KEYS=['values','weights','interaction','placement','r0','r1','t0','t1','residual0','residual1','shift1','shift0']
COUNTS=['placement','r0','r1','t0','t1','both_r','both_t','persist_r','persist_t','residual0','residual1']


def effects(x):
    a,b,c,d,e,f=x.reshape(-1,6,x.shape[-1]).transpose(1,0,2)
    p=d-a
    q=c-b
    r=(p+q)*.5
    t=(p-q)*.5
    u=[r,t,(a+d)-(b+c),p,c-a,d-b,b-a,d-c,a-e,d-f,e-d,a-f]
    means=[np.einsum('ij,ij->',v,v)/len(v) for v in u]
    dot=np.einsum('ij,ij->',r,t)/len(p)
    assert abs(means[3]-means[0]-means[1]-2*dot)<=1.e-7
    k=0. if max(means[:2])<=1.e-14 else -2*dot/(means[0]+means[1])
    return dict(zip(KEYS,map(math.sqrt,means)),K=float(k))


def signs(v):
    r,t,k=v['values'],v['weights'],v['K']
    code='zero' if max(r,t)<=1.e-7 else 'values' if r/2>=t else 'weights' if t/2>=r else 'mixed'
    sense='neutral' if abs(k)<.5 else 'cancel' if k>0 else 'reinforce'
    return code,sense


def verify_stats(z,t,summary,draws):
    groups=[]
    for d,x in enumerate(z):
        e=effects(x)
        a,b=signs(e)
        groups.append((a,b))
        row=draws[d]
        check(row,**t,draw=d+12,**e,effect=a,direction=b)
    v=effects(z)
    a,b=signs(v)
    cols=list(zip(*groups))
    ac,bc=cols[0].count(a),cols[1].count(b)
    label=a if a in ('values','weights') and ac>=10 else 'unresolved'
    pattern=b if b in ('cancel','reinforce') and bc>=10 else 'unresolved'
    check(summary,**t,**v,values_votes=cols[0].count('values'),weights_votes=cols[0].count('weights'),
          cancel_votes=cols[1].count('cancel'),reinforce_votes=cols[1].count('reinforce'),
          dominant=label,pattern=pattern)
    return dict(dominant=label,pattern=pattern)


def flags(x):
    a,b,c,d,e,f=map(float,x)
    gaps=[d-a,c-a,d-b,b-a,d-c]
    bits=[abs(v)>=.5 for v in gaps]
    r=bits[1] and bits[2]
    t=bits[3] and bits[4]
    def agree(start):
        y=[gaps[0],*gaps[start:start+2]]
        return min(y)>=.5 or max(y)<=-.5
    return bits+[r,t,agree(1),agree(3),abs(e-a)>=.5,abs(d-f)>=.5]


def audit(pred,prior,cross,scales):
    ledger=read('s141-ledger.json')
    assert ledger['lock']==sha('s141-lock.json') and len(ledger['outputs'])==4
    assert all(sha(n)==h for n,h in ledger['outputs'].items())
    summary,draws,gaps=[rows('s141-'+n+'.csv') for n in ('summary','draws','gaps')]
    assert [len(x) for x in [summary,draws,gaps]]==[48,576,24]
    old=[r for r in rows('s140-summary.csv') if r['method'] in 'HD']
    og=[r for r in rows('s140-gaps.csv') if r['method'] in 'HD']
    decisions={}
    error=0.
    total=0
    for ai,m in enumerate('HD'):
        info=training(m,scales)
        off,unit=info[:2]
        prev,cell=prior[m],cross[m]
        for c,panel in enumerate('BI'):
            for s,render in enumerate('AF'):
                h=ai*4+c*2+s
                for j,anchor in enumerate('01A'):
                    row=3*h+j
                    tag=dict(method=m,panel=panel,source=render,anchor=anchor)
                    col=('fixed0','fixed30','midpoint')[j]
                    x=prev[s,:,c,...,j,:]
                    y=cell[s,:,c,...,j,:,:]
                    merged=np.concatenate([x,y],axis=-2)[...,[0,2,3,1,4,5],:]
                    z=(merged-off)/unit
                    del merged
                    p=refit(z,info)
                    actual=pred[ai,s,:,c,...,j,:]
                    err=float(np.max(abs(p-actual)))
                    assert np.isfinite(p).all() and err<=1.e-7
                    error=max(error,err)
                    total+=p.size
                    seen=[]
                    for v,w in zip(p.reshape(720,6),actual.reshape(720,6),strict=True):
                        assert flags(v)==flags(w)
                        seen.append(flags(v))
                    counts=np.sum(seen,axis=0)
                    check(gaps[row],**tag,n=720,**dict(zip(COUNTS,counts)))
                    assert int(og[h][col])==counts[0]
                    for k,(domain,value) in enumerate([('vector',z),('ms',p[...,None])]):
                        t=dict(**tag,domain=domain)
                        ix=row*2+k
                        line=summary[ix]
                        data=draws[12*ix:12*(ix+1)]
                        result=verify_stats(value,t,line,data)
                        if k==1:
                            assert verify_stats(actual[...,None],t,line,data)==result
                        assert abs(float(line['placement'])-float(old[2*h+k][col]))<=1.e-7
                        name=m+'_'+domain+('_ac' if j==2 else '_wh')
                        decisions.setdefault(name,[]).append(result)
                    del value,z
        del prev,cell
    gate={}
    for name,group in decisions.items():
        assert len(group)==(4 if name.endswith('ac') else 8)
        gate[name]={}
        for key in ['dominant','pattern']:
            unique={v[key] for v in group}
            gate[name][key]=unique.pop() if len(unique)==1 else 'unresolved'
    assert gate==read('s141-gates.json') and total==103680
    return error


def main():
    start=time.process_time()
    p=locked()
    with (np.load(P/'s140-cells.npz',allow_pickle=False) as a,
          np.load(P/'s141-cells.npz',allow_pickle=False) as b,
          np.load(P/'s140-scales.npz',allow_pickle=False) as c):
        err=audit(p,a,b,c)
    print('PASS S141 direct refit, 103680 predictions, every draw, gap, S140 contrast and decision, max difference',
          err,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
