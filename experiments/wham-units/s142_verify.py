"""Independent off-diagonal regression, draw pairing and decision verification."""
from pathlib import Path
import sys,time,csv
from fractions import Fraction
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s142_graph import read,sha,locked


def rows(name,count):
    with (P/('s142-'+name+'.csv')).open(encoding='ascii',newline='') as f:
        data=list(csv.DictReader(f))
    assert len(data)==count
    return data


def check(row,**values):
    assert set(row)==set(values)
    for key,value in values.items():
        if isinstance(value,(float,Fraction)):
            assert abs(float(row[key])-float(value))<=1.e-9,(key,value,row[key])
        else:
            assert str(value)==row[key],key


def projected(e):
    # One indicator per source and per destination except the final reference level.
    i,j=np.where(~np.eye(30,dtype=bool))
    design=np.hstack([np.eye(30)[i],np.eye(30)[j,:29]])
    assert np.linalg.matrix_rank(design)==59
    q=np.linalg.qr(design,mode='reduced')[0]
    a=e[...,i,j]
    z=a-(a@q)@q.T
    assert np.max(abs(z@design))<=1.e-9
    return a,z


def independent(e):
    out=np.empty((6,2,2,6,2,12,12),dtype=np.int64)
    for k,x in enumerate(projected(e)):
        for m,p,q in np.ndindex(6,2,2):
            for j,(s,t,u,v) in enumerate([(0,0,1,0),(0,0,1,1),(0,1,1,0),(0,1,1,1),(0,0,0,1),(1,0,1,1)]):
                pairs=[x[m,s,p,:,slot,t]@x[m,u,q,:,slot,v].T for slot in range(2)]
                out[m,p,q,j,k]=np.rint((pairs[0]+pairs[1])*(1.e8/180)).astype(np.int64)
    return out


def tally(a):
    mask=np.eye(12,dtype=bool)
    unit=a.shape[0]*100000000
    diag=Fraction(int(a[:,mask].sum()),12*unit)
    other=Fraction(int(a[:,~mask].sum()),132*unit)
    return diag,other,diag-other


def count(a,r):
    totals=np.zeros(65536,dtype=np.int64)
    for i in range(12):
        for k in range(4):
            totals+=a[k,i,r[:,i]]
    return int(np.count_nonzero(totals>=totals[-1]))


def decision(d,p,raw):
    gates={}
    for i,label in enumerate('BI'):
        v=d[0,i,i]
        delta=tally(v)[2]
        tests=[delta>=Fraction(1,50),raw[i]>=Fraction(1,50),p[0,i,i]<=Fraction(1,40)]
        tests.extend(tally(v[k:k+1])[2]>0 for k in range(4))
        for ref in [d[3,i,i],d[4,i,i],d[0,1,0],d[0,0,1]]:
            tests.append(delta-tally(ref)[2]>=Fraction(1,100))
        control=tally(d[2,i,i])[2]>=Fraction(1,20) and p[2,i,i]<=Fraction(1,40)
        gates[label]=('pass' if all(tests) else 'fail') if control else 'inconclusive'
    gates['joint']=gates['B']=='pass' and gates['I']=='pass'
    return gates


def verify(d,e):
    mark=read('s142-ledger.json')
    assert mark['lock']==sha('s142-lock.json') and len(mark['outputs'])==6
    assert all(sha(n)==v for n,v in mark['outputs'].items())
    x=independent(e)
    assert np.array_equal(x,np.load(P/'s142-matrices.npy',allow_pickle=False))
    ref=np.random.Generator(np.random.PCG64([261231142,1]))
    maps=np.empty((65536,12),np.int64)
    for i in range(65535):
        maps[i]=ref.permutation(np.arange(12))
    maps[-1]=np.arange(12)
    summary,clocks,draws,bounds=rows('summary',24),rows('clocks',144),rows('draws',144),rows('ties',48)
    prob={}
    margins={}
    for m,p,q in np.ndindex(6,2,2):
        tag=dict(method='HDUTCQ'[m],left='BI'[p],right='BI'[q])
        index=4*m+2*p+q
        v=x[m,p,q]
        items=['A0F0','A0F30','A30F0','A30F30','A0A30','F0F30','all']
        for k,label in enumerate(items):
            block=v[k:k+1] if k<6 else v[:4]
            a,b,c=tally(block[:,0])
            h,i,j=tally(block[:,1])
            data=dict(**tag,raw=a,raw_null=b,raw_delta=c,adjusted=h,adjusted_null=i,delta=j)
            if k<6:
                check(clocks[6*index+k],**data,view=label)
            else:
                n=count(block[:,1],maps)
                prob[m,p,q]=Fraction(n,65536)
                check(summary[index],**data,exceed=n,p=prob[m,p,q])
                if m==0 and p==q:
                    margins[p]=c
                if m==5:
                    assert c==j==0 and n==65536
        if p==q:
            for i in range(12):
                def diff(t):
                    u=v[:4,t,i]
                    return Fraction(int(u[:,i].sum()),400000000)-Fraction(int(np.delete(u,i,axis=1).sum()),4400000000)
                check(draws[24*m+12*p+i],method=tag['method'],panel='BI'[p],draw=i+12,
                      raw_delta=diff(0),delta=diff(1))
    for m,s,p,c in np.ndindex(6,2,2,2):
        sep=[]
        for arr in d[m,s,p,:,:,c].reshape(24,30,30):
            for i,v in enumerate(arr):
                a=sorted(int(y) for j,y in enumerate(v) if i!=j)
                sep.append(a[3]-a[2])
        check(bounds[8*m+4*s+2*p+c],method='HDUTCQ'[m],source='AF'[s],panel='BI'[p],ms=30*c,
              rows=720,tied=sep.count(0),within_one=sep.count(0)+sep.count(1))
    assert decision(x[:,:,:,:4,1],prob,margins)==read('s142-gates.json')


def main():
    start=time.process_time()
    verify(*locked())
    print('PASS S142 alternate projection, 41472 scores, 24 permutation counts, every row and decision',
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
