"""Independent primal ridge refit, direct candidate comparisons and null sums."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import numpy as np
from threadpoolctl import threadpool_limits
import csv,json,sys,time,hashlib,math

ROOT=Path(__file__).resolve().parent
ORDER='HCDURT'
A=range(12)
B=range(30)
C=range(2)
K=math.lcm(*range(1,31))


def read(n):
    return json.loads((ROOT/n).read_bytes())


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def records(n):
    with (ROOT/n).open(newline='',encoding='ascii') as f:
        return list(csv.DictReader(f))


def expect(row,**data):
    assert row=={k:str(v) for k,v in data.items()},(row,data)


def rng(*ix):
    return np.random.Generator(np.random.PCG64([261231136,*ix]))


def check_signals(side):
    stem=('s131-','s135-')[side]
    rows=records(stem+'detectors.csv')
    bank=np.zeros((24,2,2,2),dtype=int)
    assert len(rows)==576 and len({(v['slot'],v['detector']) for v in rows})==576
    with np.load(ROOT/(stem+'events.npz'),allow_pickle=False) as z:
        for row in rows:
            key=int(row['slot'])
            t=z[str(key)+'_'+row['detector']]
            assert len(t)==int(row['count'])
            if row['panel']=='N':
                assert row['eligible']=='0'
                continue
            assert len(t)==30 and row['eligible']=='1'
            bank[int(row['draw']),'BI'.index(row['panel']),int(row['record']),int(row['ms'])//30]=key
    ids=np.random.default_rng([[261231131,261231135][side],24,91]).permutation(288)
    assert np.array_equal(bank,ids.reshape(24,3,2,2)[:,:2].transpose(0,1,3,2))
    return bank


def normalized(x):
    s=np.sqrt(np.einsum('ij,ij->i',x,x))
    return np.divide(x,s[:,None],out=np.zeros_like(x),where=(s!=0)[:,None])


def features(side,family,ids):
    blocks={'H':['H','HS'],'D':['D','DS'],'U':['U'],'T':['wh']}[family]
    vals=[]
    with np.load(ROOT/('s131-events.npz' if side==0 else 's135-events.npz'),allow_pickle=False) as z:
        for key in blocks:
            x=np.stack([z[str(i)+'_'+key] for i in ids.flat]).astype(float).reshape(192,30,-1)
            if family=='T':
                x/=1411200*1000
            else:
                x=x-x.sum(1,keepdims=True)/30
                power=np.dot(x[:96].ravel(),x[:96].ravel())/(96*30)
                x=x/np.sqrt(power*len(blocks))
            vals.append(x)
    arr=np.concatenate(vals,axis=2)
    full=arr.reshape(24,2,2,2,30,-1)
    if family=='T':
        return {'T':full[12:]}
    tr=np.add(full[:12,:,:,0],full[:12,:,:,1]).reshape(1440,-1)*.5
    held=full[12:].reshape(2880,-1)
    coefficients=np.linalg.solve(np.eye(tr.shape[1])+tr.T@tr,tr.T)
    projected=normalized(held@coefficients)
    pack=lambda u:u.reshape(12,2,2,2,30,-1)
    output={family:pack(projected)}
    if family=='H':
        output['C']=pack(normalized(held))
        which=np.arange(1440).reshape(48,30)
        if side:
            gen=rng(1)
            for perm in which:
                gen.shuffle(perm)
        output['R']=pack(projected[:,which.ravel()])
    return output


def refit(data):
    ids=list(map(check_signals,C))
    largest=0.
    for kind in 'HDUT':
        old,new=[features(k,kind,ids[k]) for k in C]
        for method in old:
            for c,r,j in product(C,repeat=3):
                left=old[method][:,c,r,j].reshape(360,-1)
                right=new[method][:,c,r,1-j].reshape(360,-1)
                m=-np.abs(left-right.T) if method=='T' else left@right.T
                a=rng(2,0,c,r,j).permutation(360)
                b=rng(2,1,c,r,1-j).permutation(360)
                saved=data[ORDER.index(method),c,r,j]
                err=np.max(abs(m[a][:,b]-saved/100000))
                assert err<=.0000051,(method,c,r,j,err)
                largest=max(largest,float(err))
        del old,new
    return largest


def evaluate(m,reverse):
    if reverse:
        m=m.transpose(0,1,3,2)
    # Twice the candidate rank by direct competition with every alternative.
    y=m[...,None]
    scores=2*(y>m[...,None,:]).sum(-1)+(y==m[...,None,:]).sum(-1)-1
    ids=np.arange(30)
    diag=m[:,:,ids,ids]
    rank=scores[:,:,ids,ids].sum(-1)
    win=m==m.max(-1,keepdims=True)
    hit=(win[:,:,ids,ids]*(K//win.sum(-1))).sum(-1)
    selected=scores[np.arange(12),np.arange(12)]
    angles=np.array([selected[:,ids,(ids+i)%30].sum() for i in B])
    if reverse:
        diag=diag.swapaxes(0,1)
    target=diag[A,A,:][:,None,:]
    same=(2*(target>diag).sum()+(target==diag).sum()-360)
    top=int(np.sum((target==diag.max(1,keepdims=True))*(K//(target==diag).sum(1,keepdims=True))))
    return rank,hit,angles,int(same),top


def particulars(block,c,tag,reader):
    w=np.zeros((12,12),dtype=np.int64)
    t=w.copy()
    profile=np.zeros(30,dtype=np.int64)
    cross=hits=0
    margins=[]
    for rev,j in product(C,repeat=2):
        rank=w*0
        top=t*0
        m=best=0
        for slot in C:
            lhs=rng(2,0,c,slot,j).permutation(360)
            rhs=rng(2,1,c,slot,1-j).permutation(360)
            ordered=np.empty((360,360),dtype=np.int32)
            ordered[np.ix_(lhs,rhs)]=block[slot,j]
            part=ordered.reshape(12,30,12,30).swapaxes(1,2)
            x,y,z,a,b=evaluate(part,rev)
            rank+=x
            top+=y
            profile+=z
            m+=a
            best+=b
        w+=rank
        t+=top
        cross+=m
        hits+=best
        own=Q(int(rank.trace()),12*60*58)
        miss=Q(int(rank.sum()-rank.trace()),132*60*58)
        margins.append(own-miss)
        expect(next(reader),**tag,query=['A_to_F','F_to_A'][rev],A_ms=j*30,F_ms=30-30*j,
               paired=own,other=miss,delta=own-miss,top=Q(int(top.trace()),720*K),
               other_top=Q(int(top.sum()-top.trace()),7920*K),draw_rank=Q(m,720*22),
               draw_top=Q(best,720*K))
    return w,t,profile,Q(cross,2880*22),Q(hits,2880*K),min(margins)


def verify():
    ledger=read('s136-ledger.json')
    assert sha('s136-lock.json')==ledger['lock']
    seal=read('s136-lock.json')
    for section in (seal['code'],seal['inputs'],ledger['outputs']):
        for path,known in section.items():
            assert sha(path)==known
    assert sha('s136-matrices.npy')==seal['matrices'] and sha('s136-support.csv')==seal['support']
    data=np.load(ROOT/'s136-matrices.npy',allow_pickle=False)
    totals=np.load(ROOT/'s136-totals.npy',allow_pickle=False)
    assert data.shape==(6,2,2,2,360,360) and totals.shape==(65536,12)
    largest=refit(data)
    results,views,draws,offsets=[iter(records('s136-'+n+'.csv')) for n in ['results','views','draws','offsets']]
    gen=rng(3)
    perms=np.tile(np.arange(12),(65536,1))
    for p in perms[1:]:
        gen.shuffle(p)
    assert np.all(np.sort(perms)==np.arange(12))
    tests={}
    for idx,(method,panel) in enumerate(product(ORDER,'BI')):
        key=dict(method=method,panel=panel)
        c='BI'.index(panel)
        w,t,curve,cr,ct,small=particulars(data[idx//2,c],c,key,views)
        scale=240*58
        for i in A:
            a=Q(int(w[i,i]),scale)
            b=Q(sum(int(w[i,j]) for j in A if j!=i),11*scale)
            expect(next(draws),**key,draw=i+12,paired=a,other=b,delta=a-b,top=Q(int(t[i,i]),240*K))
        for i in B:
            expect(next(offsets),**key,offset=i,rank=Q(int(curve[i]),12*scale))
        other=~np.eye(12,dtype=bool)
        m=Q(int(w.trace()),12*scale)
        n=Q(int(w[other].sum()),132*scale)
        sums=sum(w[i,perms[:,i]] for i in A)
        assert np.array_equal(sums,totals[:,idx])
        tail=int(np.count_nonzero(sums>=w.trace()))
        p=Q(tail,len(sums))
        tests[method,panel]=m,m-n,small,p
        expect(next(results),**key,paired=m,other=n,delta=m-n,top=Q(int(t.trace()),2880*K),
               other_top=Q(int(t[other].sum()),31680*K),draw_rank=cr,draw_top=ct,
               lowest=small,tail=tail,p=p)
    assert all(next(r,None) is None for r in [results,views,draws,offsets])
    decisions={}
    for label in 'BI':
        m,d,s,p=tests['H',label]
        a,b,_,_=tests['U',label]
        checks=dict(acoustic=a*5>=3 and b*100>=3,tail=p*40<=1,rank=m*20>=11,
          contrast=d*100>=3,directions=s>0,timing=50*(d-tests['T',label][1])>=1,
          shuffle=50*(d-tests['R',label][1])>=1)
        state='pass' if all(checks.values()) else 'stop'
        decisions[label]=dict(checks=checks,result=state if checks['acoustic'] else 'inconclusive')
    assert read('s136-gates.json')==dict(panels=decisions,discrete=False,field=False)
    return largest


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    start=time.process_time()
    with threadpool_limits(1):
        error=verify()
    print('PASS S136 primal refit, all ranks, 786432 totals and decisions, max distance',error,
          'CPU',round(time.process_time()-start,3))
