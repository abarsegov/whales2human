"""Recompute scores from raw ranks via column-sum identities and independent pairings."""
from pathlib import Path
import csv,time,sys
from fractions import Fraction as Q
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s143_source import P,read,sha,sealed

UNIT=409248000
TAGS='HDUTCQ'
NAMES=['BB','BI','IB','II','Y']


def stats(name,count):
    with (P/f's143-{name}.csv').open(encoding='ascii',newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==count
    return rows


def check(row,**fields):
    assert set(row)==set(fields)
    for k,v in fields.items():
        if isinstance(v,(float,Q)):
            assert abs(float(row[k])-float(v))<=1.e-8,(k,row[k],v)
        else:
            assert str(v)==row[k],k


def independently(x,t):
    ints=np.zeros((6,5,6,2,12,12),np.int64)
    time_scores=np.zeros((6,5,6,12,12))
    for m,slot in np.ndindex(6,2):
        for c,(s,j,f,k) in enumerate([(0,0,1,0),(0,0,1,1),(0,1,1,0),(0,1,1,1),(0,0,0,1),(1,0,1,1)]):
            for g,pair in enumerate(NAMES[:4]):
                i,h=['BI'.index(v) for v in pair]
                a,b=x[m,s,i,:,slot,j],x[m,f,h,:,slot,k]
                v,w=t[m,s,i,:,slot,j],t[m,f,h,:,slot,k]
                raw=840*np.einsum('ijk,ljk->il',a,b)
                ints[m,g,c,0]+=raw
                ints[m,g,c,1]+=raw-29*(a.sum(1)@b.sum(1).T)
                time_scores[m,g,c]+=np.einsum('ijk,ljk->il',v,w)/487200
    for data,scale in [(ints,1),(time_scores,.5)]:
        data[:,4]=(data[:,0]+data[:,3]-data[:,1]-data[:,2])*scale
    return ints,time_scores


def line(x,den):
    mask=np.eye(12,dtype=bool)
    n=len(x)
    if den==1:
        a=float(x[:,mask].mean())
        b=float(x[:,~mask].mean())
    else:
        a=Q(int(x[:,mask].sum()),12*n*den)
        b=Q(int(x[:,~mask].sum()),132*n*den)
    return a,b,a-b


def counts(m,perms):
    v=np.zeros(65536,dtype=np.int64)
    for i in range(12):
        v+=m[:,i].sum(axis=0)[perms[:,i]]
    return int(np.count_nonzero(v>=v[-1]))


def energy(x,a,t,r):
    saved=stats('energy',48)
    mask=~np.eye(30,dtype=bool)
    for m,s,p,j in np.ndindex(6,2,2,2):
        i=m,s,p,slice(None),slice(None),j
        rank=x[i][...,mask].reshape(720,29)
        power=lambda v:float(np.linalg.norm(v.ravel())**2/5846400)
        q=r[s,p,:,:,j]
        check(saved[m*8+s*4+p*2+j],method=TAGS[m],source='AF'[s],panel='BI'[p],ms=j*30,rows=720,
              ties=sum(len(set(k))!=29 for k in rank),raw=power(rank),
              adjusted=power(a[i]/840),time=power(t[i]),min_dim=int(q.min()),max_dim=int(q.max()))


def gates(data):
    h,u=data[0,4],data[2,4]
    primary=h['adjusted']
    tests=dict(acoustic=u['adjusted']>=Q(1,20) and u['p']<=Q(1,40),
               adjusted=primary>=Q(1,50),reference=h['p']<=Q(1,40),raw=h['raw']>0,
               clocks=all(v>0 for v in h['clocks'][:4]),
               same=data[0,0]['adjusted']>0 and data[0,3]['adjusted']>0,
               margin=all(primary>=v+Q(1,100) for v in [Q(0),data[3,4]['adjusted'],data[4,4]['adjusted']]),
               time=h['time']>=.01)
    label='pass' if all(tests.values()) else 'fail' if tests['acoustic'] else 'inconclusive'
    return dict(criteria=tests,result=label)


def validate(v,z):
    summary,view,draw=stats('summary',30),stats('clocks',180),stats('draws',72)
    rand=np.random.Generator(np.random.PCG64([261231143,1]))
    perms=np.empty((65536,12),int)
    for i in range(65535):
        perms[i]=rand.permutation(np.arange(12))
    perms[-1]=np.arange(12)
    data={}
    for m,p in np.ndindex(6,5):
        tag=dict(method=TAGS[m],pair=NAMES[p])
        k=5*m+p
        entry={'clocks':[]}
        div=UNIT if p!=4 else 2*UNIT
        measures=[('raw',v[m,p,:,0],div),('adjusted',v[m,p,:,1],div),('time',z[m,p],1)]
        for c,clock in enumerate(['A0F0','A0F30','A30F0','A30F30','A0A30','F0F30','all']):
            vals={}
            for key,src,den in measures:
                block=src[c:c+1] if c!=6 else src[:4]
                a,b,q=line(block,den)
                vals.update({key:a,key+'_null':b,key+'_delta':q})
                if c==6:
                    entry[key]=q
                    if key!='time':
                        tail=counts(block,perms)
                        vals[key+'_count']=tail
                        vals[key+'_p']=Q(tail,65536)
                        if key=='adjusted':
                            entry['p']=Q(tail,65536)
                elif key=='adjusted':
                    entry['clocks'].append(q)
            if c==6:
                check(summary[k],**tag,**vals)
            else:
                check(view[6*k+c],**tag,view=clock,**vals)
        if p==4:
            for i in range(12):
                detail={}
                for key,src,den in measures:
                    d=src[:4,i]
                    detail[key]=float((d[:,i].mean()-np.delete(d,i,axis=1).mean())/den)
                check(draw[m*12+i],method=TAGS[m],draw=i+12,**detail)
        if m==5:
            assert entry['raw']==entry['adjusted']==0 and abs(entry['time'])<=1.e-8
        data[m,p]=entry
    assert gates(data)==read('s143-gates.json')


def main():
    start=time.process_time()
    led=read('s143-ledger.json')
    assert led['lock']==sha('s143-lock.json') and len(led['outputs'])==6
    assert all(sha(n)==v for n,v in led['outputs'].items())
    _,x,a,t,r=sealed()
    energy(x,a,t,r)
    v,z=independently(x,t)
    with np.load(P/'s143-matrices.npz',allow_pickle=False) as f:
        assert np.array_equal(v,f['integer'])
        error=float(np.max(abs(z-f['time'])))
        assert error<=1.e-8
    validate(v,z)
    print('PASS S143 all 77760 scores, 60 permutation counts, energies and decisions, max difference',error,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
