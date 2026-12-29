"""S83 independent calculation from archived matrices, regenerated schedules and witnesses."""
from pathlib import Path
import csv,json,time,hashlib,sys,itertools,statistics,math
import numpy as np
from scipy.stats import binom
from scipy.special import betaincinv
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s80_source import parameters,delays,render,edges,place,SHIFTS,CASES,ARMS
from s83_lock import OLD,NEW,PRED,LOCK,sha,bound,read
TRIPLES=np.array(list(itertools.combinations(range(30),3)),np.int64)
M=('Rank','Reverse','RPhase','RBack')
B=('Match','Swap','Phase','Back')


def independent(g,coord):
    n=len(g)
    if not n:
        return np.empty((3,0),np.int8)
    values,vectors=np.linalg.eigh((g+g.T)/2)
    assert min(values)>-1e-9
    f=vectors*np.sqrt(np.maximum(values,0))
    distances=np.sum((f[:,None,:]-f[None,:,:])**2,axis=-1)
    tri=TRIPLES if n==30 else np.array(list(itertools.combinations(range(n),3)))
    x=np.full((3,len(tri)),-1,np.int8)
    if len(coord):
        assert len(coord)==n and abs(abs(vectors[:,-1]@coord)-1)<1e-8
    for i,j,k in ((0,1,2),(1,0,2),(2,1,0)):
        a,b,c=tri[:,i],tri[:,j],tri[:,k]
        opposite=distances[b,c]
        high=opposite-np.maximum(distances[a,b],distances[a,c])>1.e-10
        low=np.minimum(distances[a,b],distances[a,c])-opposite>1.e-10
        x[0,high]=a[high]
        x[2,low]=a[low]
        if len(coord):
            mid=(coord[a]-np.minimum(coord[b],coord[c])>1e-10)&(np.maximum(coord[b],coord[c])-coord[a]>1e-10)
            x[1,mid]=a[mid]
    return x


def inputs():
    with np.load(PRED,allow_pickle=False) as f:
        groups,p,g,cp,coord=[f[k] for k in ('groups','ptr','g','candidate_ptr','coord')]
    with np.load(NEW,allow_pickle=False) as f:
        assert np.array_equal(f['groups'],groups)
        slots=f['ptr']
        decisions=f['answers']
        sizes=f['n']
    truth=read('s80-truth.json')
    seal=read('s80-seal.json')
    assert sha(ROOT/'s80-truth.json')==seal['truth']
    assert sha(ROOT/'s80-records.csv')==read('s80-ledger.json')['files']['s80-records.csv']
    with (ROOT/'s80-records.csv').open(newline='') as f:
        old={(int(v['draw']),v['case'],int(v['receiver']),v['arm']):v for v in csv.DictReader(f) if v['mode']=='V4'}
    assert len(old)==4032
    matched={}
    available={}
    stationary=0
    # Verify every decision before relabeling events, including off-support slots.
    for j,group in enumerate(groups):
        v=truth[group[-1,-1]]
        d,c,r=v['draw'],v['case'],v['receiver']
        for ph,b in np.ndindex(3,4):
            loc=int(group[ph,b])
            assert truth[loc]==dict(v,row=loc,phase=ph,shift=SHIFTS[b])
        for ia,a in enumerate(ARMS):
            k=7*j+ia
            h=2*k+1
            n=int(sizes[k])
            z=g[p[h]:p[h+1]].reshape(n,n)
            u=coord[cp[h]:cp[h+1]]
            raw=independent(z,u)
            assert np.array_equal(raw,decisions[:,slots[k]:slots[k+1]]),(d,c,r,a,n)
            key=d,c,r,a
            available[key]=int(n>0)
            assert available[key]==int(old[key]['available'])
            if old[key]['complete']=='1':
                assert n==30 and len(u)==30
                # Index by the position in the recording of each canonical event.
                ids=np.array(v['identity'])
                seq=np.argsort(ids)
                z=z[np.ix_(seq,seq)]
                matched[key]=independent(z,u[seq])
    ranks={}
    for d in range(24):
        wave,info,_=render(d)
        for r in range(2):
            times,pars,norm,sigma,phase,ids=parameters(d,r)
            t=delays(d,pars)[:,:,1]
            base=t[5,np.argsort(ids)]
            reverse=t[6,np.argsort(ids)]
            assert np.allclose(base/80,pars[2,np.argsort(ids)],atol=1e-12,rtol=0)
            assert np.array_equal(t[5],t[7]) and np.array_equal(t[5],t[8])
            assert np.array_equal(t[1],t[3]) and np.array_equal(t[1],t[4])
            assert np.array_equal(np.sort(base),np.sort(reverse)) and (base!=reverse).sum()==28
            a=t[1,np.argsort(ids)]
            b=t[2,np.argsort(ids)]
            assert np.sum(a!=b)==14 and np.array_equal(np.sign(a),np.sign(base))
            assert np.array_equal(np.sign(base),np.sign(t[9,np.argsort(ids)]))
            params=(base,reverse,a,b)
            if r:
                assert all(np.array_equal(x,y) for x,y in zip(params,ranks[d]))
            ranks[d]=params
            packets=edges(d,r)
            for case,c in enumerate(CASES):
                group=next(v for v in groups if (truth[v[0,0]]['draw'],truth[v[0,0]]['receiver'],truth[v[0,0]]['case'])==(d,r,c))
                q=truth[group[0,0]]
                assert all(q[k]==v for k,v in info[r][case+1].items())
                for j,shift in enumerate(SHIFTS):
                    x=place(wave,case,r,packets,shift)
                    assert hashlib.sha256(x.tobytes()).hexdigest()==seal['inputs'][group[0,j]]['input']
                    stationary+=1
    assert stationary==2304 and len(available)==4032
    return matched,ranks,available


def shuffled(d,y):
    rng=np.random.default_rng([26122983,d,83])
    out=np.empty((4095,30),np.int16)
    ids=np.argsort(y>0,kind='stable')
    positions=np.arange(15)
    for v in out:
        v[ids]=np.r_[rng.permutation(positions),rng.permutation(positions)]
    return out


def middles(f):
    a,b,c=TRIPLES.T
    x=TRIPLES[:,0].copy()
    for j,k,l in ((a,b,c),(b,a,c),(c,a,b)):
        yes=((f[j]-f[k])*(f[j]-f[l]))<0
        x[yes]=j[yes]
    return x


def outsider(f):
    x=np.full(4060,-1)
    a,b,c=TRIPLES.T
    for j,k,l in ((a,b,c),(b,a,c),(c,a,b)):
        good=(f[j]!=f[k])&(f[k]==f[l])
        x[good]=j[good]
    return x


def change(q,y,w):
    # q is recording x condition x triple
    forward=(q==y)
    counter=(q==w)
    baseline=forward[:,0]&counter[:,1]
    each=baseline&forward[:,2]&forward[:,3]
    core=baseline[0]&baseline[1]
    out=dict(first=each[0].sum(),second=each[1].sum(),base=core.sum(),
             phase=(core&forward[0,2]&forward[1,2]).sum(),back=(core&forward[0,3]&forward[1,3]).sum())
    f,r=forward.all(axis=0),counter.all(axis=0)
    for i,name in zip(range(1,4),['actual','shamPhase','shamBack']):
        yes,no=r[i].copy(),f[i].copy()
        for j in range(4):
            if j!=i:
                yes&=f[j]
                no&=r[j]
        out[name+'F']=yes.sum()
        out[name+'O']=no.sum()
        out[name]=yes.sum()-no.sum()
    return out


def nulls(q,y,w,perm):
    # Count switches directly by the identity chosen first and then chosen second.
    x,z=q[0,:2]
    ok=((x==y)&(z==w))|((x==w)&(z==y))
    ok &= np.all(q[1]==q[0],axis=0)&(x==q[0,2])&(x==q[0,3])
    pairs=np.stack((x[ok],z[ok]),axis=1)
    null=np.zeros(4095,np.int32)
    flow=np.zeros((30,30),np.int64)
    # Keep reverse-direction witnesses separate, aggregate equal ordered pairs only.
    for (a,b),count in zip(*np.unique(pairs,axis=0,return_counts=True)):
        null+=np.where(perm[:,a]<perm[:,b],int(count),-int(count)).astype(np.int32)
        flow[a,b]+=count
    net=flow-flow.T
    # Sharing one endpoint yields covariance of +/- one third for each cross-product.
    diagonal=np.sum(net*net)//2
    cross=sum(sum(np.outer(row,row)[np.triu_indices(30,1)]) for row in net)
    return null,int(3*diagonal+2*cross)


def linear(q,u,reverse,perm):
    y,w=middles(u),middles(reverse)
    mask=y!=w
    assert mask.sum()==3150
    out=change(q[:,:,mask],y[mask],w[mask])
    null,var3=nulls(q[:,:,mask],y[mask],w[mask],perm)
    k=int(np.count_nonzero(null>=out['actual']))
    top=1. if k==4095 else float(betaincinv(k+1,4095-k,.95))
    out.update(variance3=var3,sd=math.sqrt(var3/3),k=k,tail=(1+k)/4096,upper=top,
               tailOK=int((k+1)/4096<=.01 and binom.cdf(k,4095,.01)<=.05))
    gap=out['actual']-max(out['shamPhase'],out['shamBack'],0)
    out.update(margin=gap,effectOK=int(out['actual']>=158),specific=int(gap>=158),
               passed=int(gap>=158 and out['tailOK']),unresolved=int(np.count_nonzero(q==-1)))
    p=q[:,:,~mask].reshape(8,910)
    out['commonCorrect']=int(np.sum((p==y[~mask]).all(axis=0)))
    out['commonStable']=int(np.sum((np.ptp(p,axis=0)==0)&(p.min(axis=0)>=0)))
    for k,c in enumerate(M[1:],1):
        for m,label in ((mask,'Mixed'),(~mask,'Pure')):
            out['keep'+c+label]=np.count_nonzero(((q[:,0]==q[:,k])&(q[:,0]!=-1))[:,m])/2
    return out,null


def binary(q,a,b):
    y,w=outsider(a),outsider(b)
    same=(y!=-1)&(w==y)
    different=(y!=-1)&(w!=-1)&(w!=y)
    assert (same.sum(),different.sum())==(742,1680)
    out=change(q[:,:,different],y[different],w[different])
    out.update(binaryStable=int((q[:,:,same]==y[same]).all(axis=(0,1)).sum()),
               binaryTies=int((q[:,:,different]<0).sum()))
    return out


def prox(q,a):
    y=outsider(a)
    keep=y!=-1
    assert keep.sum()==3150
    expected={}
    groups=[]
    for k,c in enumerate(('Match','Rank','Sharp')):
        good=np.flatnonzero((q[0,k]==y)&(q[1,k]==y)&keep)
        groups.append(set(good))
        expected[c]=len(good)
        expected[c+'Ties']=int((q[:,k][:,keep]<0).sum())
        if k:
            expected['overlap'+c]=len(groups[0]&groups[k])
            expected['minus'+c]=len(groups[0])-len(groups[k])
    expected['overlapAll']=len(set.intersection(*groups))
    return expected


def exact(row,expected):
    assert set(k for k,v in row.items() if v!='')==set(expected)
    for k,v in expected.items():
        if isinstance(v,str):
            assert row[k]==v
        else:
            assert abs(float(row[k])-float(v))<=1e-11,(k,row[k],v)


def summaries(line,close):
    def med(rows):
        keys={k for v in rows for k in v}-{'arm','draw','method'}
        return {k:statistics.median([float(v[k]) for v in rows if k in v]) for k in keys}
    result=dict(linear={},binary={},decision={})
    for h in ('full','axis'):
        outcome={}
        passed={}
        for a in ARMS:
            q=[v for v in line if v['method']==h and v['arm']==a]
            passed[a]={v['draw'] for v in q if v.get('passed')}
            good=[v for v in q if v['complete']]
            outcome[a]=dict(n=len(good),noise=sum(v['noise'] for v in q),median=med(good))
            for k in ('effectOK','specific','tailOK','passed'):
                outcome[a][k]=sum(1 for v in good if v[k])
        result['linear'][h]=outcome
        ok=outcome['U']['noise']==0 and len(passed['U'])>=20
        ok=ok and all(len(passed[a])<2 and outcome[a]['n']>=20 for a in ['B','T'])
        n=len(passed['H'].intersection(passed['D']))
        result['decision'][h]=dict(control=ok,H=ok and outcome['H']['passed']>19,D=ok and outcome['D']['passed']>19,overlap=n,shared=ok and n>19)
    for a in ARMS:
        q=[v for v in close if v['arm']==a]
        result['binary'][a]=dict(nSwap=sum(v['swapReady'] for v in q),nCompare=sum(v['compareReady'] for v in q),median=med(q))
    return result


def compare(actual,expected):
    if isinstance(actual,dict):
        assert actual.keys()==expected.keys()
        for k,v in actual.items():
            compare(v,expected[k])
    else:
        assert abs(actual-expected)<1e-11


def main():
    start=time.process_time()
    bound()
    b=read('s83-ledger.json')
    assert b['lock']==sha(LOCK) and all(sha(ROOT/k)==v for k,v in b['results'].items())
    data,ranks,available=inputs()
    print('Verified 4032 slots, 2304 unrotated inputs and 48 schedules',flush=True)
    with (ROOT/'s83-rows.csv').open(newline='') as f:
        records={(int(v['draw']),v['arm'],v['method']):v for v in csv.DictReader(f)}
    with (ROOT/'s83-close.csv').open(newline='') as f:
        proximity={(int(v['draw']),v['arm']):v for v in csv.DictReader(f)}
    assert len(records)==336 and len(proximity)==168
    with np.load(ROOT/'s83-shuffles.npz',allow_pickle=False) as f:
        simulated=f['null']
    assert simulated.shape==(24,7,2,4095)
    rows=[]
    close=[]
    draws=0
    for d in range(24):
        u,rev,s,swap=ranks[d]
        perm=shuffled(d,u)
        for j,a in enumerate(ARMS):
            def valid(cs):
                return all((d,c,r,a) in data for c in cs for r in range(2))
            def samples(cs,h):
                return np.asarray([[data[d,c,r,a][h] for c in cs] for r in range(2)])
            noise=sum(available[d,'Noise',r,a] for r in range(2))
            for h,method in enumerate(('full','axis')):
                v=dict(arm=a,method=method,draw=d,complete=int(valid(M)),noise=noise)
                if valid(M):
                    out,test=linear(samples(M,h),u,rev,perm)
                    v.update(out)
                    assert np.array_equal(simulated[d,j,h],test)
                    draws+=len(test)
                else:
                    assert np.all(simulated[d,j,h]==-32000)
                exact(records[d,a,method],v)
                rows.append(v)
            cs=('Match','Rank','Sharp')
            v=dict(arm=a,draw=d,noise=noise,swapReady=int(valid(B)),compareReady=int(valid(cs)))
            if valid(B):
                v.update(binary(samples(B,2),s,swap))
            if valid(cs):
                v.update(prox(samples(cs,2),s))
            exact(proximity[d,a],v)
            close.append(v)
    compare(read('s83-summary.json'),summaries(rows,close))
    print('PASS 504 rows, all decisions and',draws,'shuffled scores. CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
