"""S83. Matched responses on archived event identities, with signed assignment controls."""
from pathlib import Path
import csv,hashlib,itertools,json,sys,time
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s83_lock import ROOT,NEW,LOCK,sha,read,bound,tri
from s80_source import parameters,polarity,CASES,ARMS,SHIFTS,render,place,edges
T=tri(30)
LINE=('Rank','Reverse','RPhase','RBack')
BINARY=('Match','Swap','Phase','Back')
COMPARE=('Match','Rank','Sharp')
METHOD=('full','axis')
ROWS=ROOT/'s83-rows.csv'
CLOSE=ROOT/'s83-close.csv'
SUMMARY=ROOT/'s83-summary.json'
SCORES=ROOT/'s83-shuffles.npz'
BOOK=ROOT/'s83-ledger.json'
N=4095
INDEX=np.full((30,30,30),-1,np.int32)
INDEX[tuple(T.T)]=np.arange(len(T))


def table(name,individual):
    with (ROOT/name).open(newline='') as f:
        rows=[q for q in csv.DictReader(f) if q['mode']=='V4']
    fields=['draw','arm','case']+(['receiver'] if individual else [])
    out={tuple(int(v[k]) if k in ('draw','receiver') else v[k] for k in fields):v for v in rows}
    assert len(out)==len(rows)==(4032 if individual else 2016)
    return out


def archive():
    bound()
    assert sha(ROOT/'s59_source.py')=='dccb3bfafc10e0ba274e14d71f7258a2d82c3e1fe33ca09815dc4112d90d0c95'
    s=read('s80-seal.json')
    assert sha(ROOT/'s80-truth.json')==s['truth']
    for book,names in [('s80-ledger.json',['s80-records.csv','s80-scenes.csv']),
                       ('s82-geometry-ledger.json',['s82-individual.csv','s82-comparison.csv'])]:
        files=read(book)['files']
        assert all(sha(ROOT/n)==files[n] for n in names)
    old=table('s80-records.csv',True),table('s82-individual.csv',True)
    pairs=table('s80-scenes.csv',False),table('s82-comparison.csv',False)
    with np.load(NEW,allow_pickle=False) as f:
        groups,sizes,ptr,ans=[f[k] for k in ('groups','n','ptr','answers')]
    meta=read('s80-truth.json')
    assert len(meta)==len(s['inputs'])==6912 and len(ptr)==4033
    slots={}
    for j,group in enumerate(groups):
        v=meta[group[0,0]]
        for ph,k in np.ndindex(3,4):
            row=int(group[ph,k])
            assert meta[row]==dict(v,row=row,shift=SHIFTS[k],phase=ph)
        slots[v['draw'],v['case'],v['receiver']]=j,v
    assert len(slots)==576
    return slots,old,pairs,sizes,ptr,ans


def middle(y):
    return T[np.arange(len(T)),np.argsort(y[T],axis=1)[:,1]]


def singleton(s):
    v=s[T]
    sums=v.sum(axis=1)
    mask=abs(sums)==1
    who=(v!=sums[:,None]).argmax(axis=1)
    return np.where(mask,T[np.arange(len(T)),who],-1)


def canonical(records,ids):
    mapping=INDEX[tuple(np.sort(ids[T],axis=1).T)]
    assert np.array_equal(np.sort(mapping),np.arange(4060))
    out=np.empty_like(records)
    out[:,mapping]=np.where(records<0,-1,ids[records])
    return out


def observed(d,a,data,u):
    slots,old,pairs,sizes,ptr,ans=data
    bycase={}
    rev=np.sign(u)-u
    standard,alternate=middle(u),middle(rev)
    mix=standard!=alternate
    assert mix.sum()==3150 and np.array_equal(mix,singleton(np.sign(u))>=0)
    noise=0
    for c in CASES:
        rows=[]
        for r in range(2):
            i,v=slots[d,c,r]
            k=i*7+ARMS.index(a)
            rec,q=[x[d,a,c,r] for x in old]
            assert rec['complete']==q['complete']
            assert int(sizes[k]>0)==int(rec['available'])
            if c=='Noise':
                noise+=int(sizes[k]>0)
            if not int(rec['complete']):
                continue
            assert sizes[k]==30
            ids=np.array(v['identity'])
            z=canonical(ans[:,ptr[k]:ptr[k+1]],ids)
            rows.append(z)
            for item,x in ((rec,z[1]),(q,z[0])):
                if c=='Swap':
                    continue
                y,w=(alternate,standard) if c=='Reverse' else (standard,alternate)
                hits=x==y
                assert int(item['total'])==int(hits.sum())
                assert int(item['mixed'])==int(hits[mix].sum())
                assert int(item['pure'])==int(hits[~mix].sum())
                assert int(item['opposite'])==int((x[mix]==w[mix]).sum())
                assert int(item['unresolved'])==int((x<0).sum())
                assert int(item['ordered'])==int(hits[mix].sum()>=1969 and hits[~mix].sum()>=455)
        for idx,file in ((1,pairs[0]),(0,pairs[1])):
            row=file[d,a,c]
            assert int(row['complete'])==int(len(rows)==2)
            same=-1 if len(rows)<2 else int(np.sum((rows[0][idx]==rows[1][idx])&(rows[0][idx]>=0)))
            assert int(row['agree'])==same
        if len(rows)==2:
            bycase[c]=np.stack(rows)  # recording, readout, triple in canonical order
    return bycase,noise


def shuffle_design(d,u):
    gen=np.random.Generator(np.random.PCG64([26122983,d,83]))
    groups=[np.flatnonzero(u*s>0) for s in (-1,1)]
    assert all(len(g)==15 for g in groups)
    rank=np.empty((N,30),np.int8)
    for h in range(N):
        for g in groups:
            rank[h,g]=gen.permutation(15)
    i,j=np.triu_indices(30,1)
    mask=np.sign(u[i])==np.sign(u[j])
    i,j=i[mask],j[mask]
    assert len(i)==210
    return i,j,np.sign(rank[:,j]-rank[:,i]).astype(np.int32)


def switch(q,first,last,k=1):
    # pattern by receiver, requiring that both responses are resolved
    hit=q==first
    hit[k]=q[k]==last
    return hit.all(axis=0)


def weights(q,y,w):
    low,high=np.minimum(y,w),np.maximum(y,w)
    a=switch(q,low,high).all(axis=0)
    b=switch(q,high,low).all(axis=0)
    z=np.zeros((30,30),np.int32)
    np.add.at(z,(low,high),a.astype(np.int32)-b.astype(np.int32))
    return z


def reference(mat,design,u):
    i,j,signs=design
    edges=mat[i,j]
    balance=mat.sum(axis=1)-mat.sum(axis=0)
    var3=int(edges@edges+balance@balance)
    j0=int(edges@np.sign(abs(u[j])-abs(u[i])))
    samples=signs@edges
    k=int(np.sum(samples>=j0))
    upper=1. if k==N else float(beta.ppf(.95,k+1,N-k))
    return j0,samples,dict(variance3=var3,sd=float(np.sqrt(var3/3)),k=k,tail=(k+1)/(N+1),upper=upper,
                           tailOK=int(k+1<=40 and upper<=.01))


def pattern(q,y,w):
    assert q.shape==(4,2,len(y)) and np.all(y!=w)
    hit=q==y
    hit[1]=q[1]==w
    both=hit.all(axis=1)
    base=both[0]&both[1]
    r=dict(first=int(hit[:,0].all(axis=0).sum()),second=int(hit[:,1].all(axis=0).sum()),
           base=int(base.sum()),phase=int((base&both[2]).sum()),back=int((base&both[3]).sum()))
    for k,n in [(1,'actual'),(2,'shamPhase'),(3,'shamBack')]:
        f=int(switch(q,y,w,k).all(axis=0).sum())
        o=int(switch(q,w,y,k).all(axis=0).sum())
        r[n+'F'],r[n+'O'],r[n]=f,o,f-o
    assert r['actualF']==int(both.all(axis=0).sum())
    return r


def linear(q,u,design):
    orig=middle(u)
    alt=middle(np.sign(u)-u)
    mix=orig!=alt
    pos=q[:,:,mix]
    y,w=orig[mix],alt[mix]
    r=pattern(pos,y,w)
    observed,shuffled,n=reference(weights(pos,y,w),design,u)
    assert observed==r['actual']
    r.update(n)
    r['margin']=min(observed,observed-r['shamPhase'],observed-r['shamBack'])
    r['effectOK']=int(observed>=158)
    r['specific']=int(r['margin']>=158)
    r['passed']=r['tailOK']*r['specific']
    common=q[:,:,~mix]
    stable=(common==common[0,0]).all(axis=(0,1))&(common[0,0]>=0)
    r['commonStable']=int(stable.sum())
    r['commonCorrect']=int(np.sum(stable&(common[0,0]==orig[~mix])))
    for k,c in enumerate(LINE[1:],1):
        same=(q[0]==q[k])&(q[0]>=0)
        for m,label in [(mix,'Mixed'),(~mix,'Pure')]:
            r['keep'+c+label]=float(same[:,m].sum()/2)
    r['unresolved']=int((q<0).sum())
    return r,shuffled


def binary(q,s,z):
    y,w=singleton(s),singleton(z)
    change=(y>=0)&(w>=0)&(y!=w)
    stable=(y>=0)&(y==w)
    assert change.sum()==1680 and stable.sum()==742 and ((y>=0)&(w<0)).sum()==728
    r=pattern(q[:,:,change],y[change],w[change])
    r['binaryStable']=int((q[:,:,stable]==y[stable]).all(axis=(0,1)).sum())
    r['binaryTies']=int((q[:,:,change]<0).sum())
    return r


def proximity(q,s):
    y=singleton(s)
    x=q[:,:,y>=0]
    ok=(x==y[y>=0]).all(axis=1)
    r={}
    for k,c in enumerate(COMPARE):
        r[c]=int(ok[k].sum())
        r[c+'Ties']=int((x[k]<0).sum())
    for k,c in enumerate(COMPARE[1:],1):
        r['overlap'+c]=int((ok[0]&ok[k]).sum())
        r['minus'+c]=r['Match']-r[c]
    r['overlapAll']=int(ok.all(axis=0).sum())
    return r


def describe(rows):
    def median(seq):
        return float(np.median(seq)) if seq else None
    keys=set().union(*(v.keys() for v in rows))-{'draw','arm','method'}
    return {k:median([v[k] for v in rows if v.get(k) is not None]) for k in sorted(keys)}


def summary(rows,close):
    out=dict(linear={},binary={},decision={})
    for m in METHOD:
        group={}
        ids={}
        for a in ARMS:
            sub=[v for v in rows if v['method']==m and v['arm']==a]
            assert len(sub)==24
            ids[a]={v['draw'] for v in sub if v.get('passed')}
            group[a]=dict(n=sum(v['complete'] for v in sub),noise=sum(v['noise'] for v in sub),
                          median=describe([v for v in sub if v['complete']]))
            for k in ('effectOK','specific','tailOK','passed'):
                group[a][k]=sum(v.get(k,0) for v in sub)
        out['linear'][m]=group
        ctrl=len(ids['U'])>=20 and group['U']['noise']==0 and all(group[a]['n']>=20 and len(ids[a])<=1 for a in ('B','T'))
        out['decision'][m]=dict(control=ctrl,H=ctrl and len(ids['H'])>=20,D=ctrl and len(ids['D'])>=20,
                                shared=ctrl and len(ids['H']&ids['D'])>=20,overlap=len(ids['H']&ids['D']))
    for a in ARMS:
        q=[v for v in close if v['arm']==a]
        out['binary'][a]=dict(nSwap=sum(v['swapReady'] for v in q),nCompare=sum(v['compareReady'] for v in q),
                              median=describe(q))
    return out


def evaluate():
    data=archive()
    rows=[]
    close=[]
    null=np.full((24,7,2,N),-32000,np.int16)
    for d in range(24):
        u=parameters(d,0)[1][2]
        s=np.sign(u).astype(int)
        z=s*polarity(d,u)
        design=shuffle_design(d,u)
        for j,a in enumerate(ARMS):
            part,noise=observed(d,a,data,u)
            ready=all(c in part for c in LINE)
            for h,m in enumerate(METHOD):
                v=dict(draw=d,arm=a,method=m,complete=int(ready),noise=noise)
                if ready:
                    q=np.stack([part[c][:,h] for c in LINE])
                    obs,samples=linear(q,u,design)
                    v.update(obs)
                    null[d,j,h]=samples
                rows.append(v)
            v=dict(draw=d,arm=a,noise=noise,swapReady=int(all(c in part for c in BINARY)),
                   compareReady=int(all(c in part for c in COMPARE)))
            if v['swapReady']:
                v.update(binary(np.stack([part[c][:,2] for c in BINARY]),s,z))
            if v['compareReady']:
                v.update(proximity(np.stack([part[c][:,2] for c in COMPARE]),s))
            close.append(v)
    assert len(rows)==336 and len(close)==168
    return rows,close,summary(rows,close),null


def csv_file(p,rows,check):
    names=list(dict.fromkeys(k for r in rows for k in r))
    if check:
        with p.open(newline='') as f:
            assert list(csv.DictReader(f))==[{k:str(v.get(k,'')) for k in names} for v in rows]
    else:
        with p.open('x',newline='') as f:
            w=csv.DictWriter(f,names,lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


def dataset():
    return dict(lock=sha(LOCK),results={p.name:sha(p) for p in (ROWS,CLOSE,SUMMARY,SCORES)})


def main(check):
    start=time.process_time()
    if not check:
        assert not any(p.exists() for p in (ROWS,CLOSE,SUMMARY,SCORES,BOOK))
    r,b,v,ref=evaluate()
    csv_file(ROWS,r,check)
    csv_file(CLOSE,b,check)
    if check:
        with np.load(SCORES,allow_pickle=False) as f:
            assert np.array_equal(f['null'],ref)
        assert read(SUMMARY.name)==v and read(BOOK.name)==dataset()
    else:
        with SCORES.open('xb') as f:
            np.savez_compressed(f,null=ref)
        for p in (SUMMARY,BOOK):
            with p.open('x',encoding='utf8',newline='') as f:
                json.dump(v if p==SUMMARY else dataset(),f,allow_nan=False,indent=2)
    print('PASS 336 order rows, 168 closest-pair rows',sha(BOOK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
