"""Restore correspondence only after the full matrix lock."""
from fractions import Fraction as F
import sys,time,math
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s136_fit import P,read,sha,save,table,dump,array,scramble,SEED,METHODS

N=12
L=30
LIMIT=math.lcm(*range(1,L+1))
TOP=8*L*LIMIT
RANK=8*L*2*(L-1)


def archive():
    doc=read('s136-lock.json')
    assert doc['methods']==METHODS and doc['scale']==100000
    assert all(sha(n)==v for n,v in {**doc['inputs'],**doc['code']}.items())
    assert sha('s136-support.csv')==doc['support'] and sha('s136-matrices.npy')==doc['matrices']
    rows=np.load(P/'s136-matrices.npy',allow_pickle=False)
    assert rows.shape==(6,2,2,2,360,360) and rows.dtype==np.dtype('<i4')
    return rows


def restore(row,c):
    parts=np.empty((2,2,12,12,30,30),dtype=np.int32)
    for r,j in np.ndindex(2,2):
        a=np.argsort(scramble(0,c,r,j))
        b=np.argsort(scramble(1,c,r,1-j))
        x=row[r,j][np.ix_(a,b)]
        parts[r,j]=x.reshape(12,30,12,30).transpose(0,2,1,3)
    return parts


def ranks(s,axis):
    # Twice the number beaten with half credit for tied alternatives.
    value=(2*rankdata(s,axis=axis,method='average')-2).astype(np.int64)
    win=s==s.max(axis,keepdims=True)
    acc=win*(LIMIT//win.sum(axis,keepdims=True))
    assert np.all(acc.sum(axis)==LIMIT)
    return value,acc


def rates(matrix,den):
    assert matrix.shape==(12,12)
    good=F(int(matrix.trace()),12*den)
    other=F(int(matrix.sum()-matrix.trace()),132*den)
    return good,other,good-other


def statistics(s):
    # axes are record, A clock, A draw, F draw, A event, F event.
    w=np.zeros((12,12),dtype=np.int64)
    top=w.copy()
    views=[]
    profiles=np.zeros(30,dtype=np.int64)
    exact=np.diagonal(s,axis1=4,axis2=5)
    for rev in [False,True]:
        direction='F_to_A' if rev else 'A_to_F'
        timing=s.swapaxes(4,5) if rev else s
        order,hits=ranks(timing,-1)
        diag=np.diagonal(order,axis1=4,axis2=5).sum(axis=(0,4))
        match=np.diagonal(hits,axis1=4,axis2=5).sum(axis=(0,4))
        w+=diag.sum(0)
        top+=match.sum(0)
        block=np.diagonal(order,axis1=2,axis2=3)
        for k in range(30):
            profiles[k]+=block[:,:,np.arange(30),(np.arange(30)+k)%30,:].sum()
        u,v=ranks(exact,2 if rev else 3)
        correct=np.diagonal(u,axis1=2,axis2=3).sum(axis=(0,2,3))
        found=np.diagonal(v,axis1=2,axis2=3).sum(axis=(0,2,3))
        for j in range(2):
            yes,no,delta=rates(diag[j],RANK//4)
            one,wrong,_=rates(match[j],TOP//4)
            views.append(dict(query=direction,A_ms=30*j,F_ms=30*(1-j),paired=yes,other=no,
                         delta=delta,top=one,other_top=wrong,draw_rank=F(int(correct[j]),2*12*30*22),
                         draw_top=F(int(found[j]),2*12*30*LIMIT)))
    assert int(profiles[0])==int(w.trace()) and int(profiles.sum())==30*12*RANK//2
    return w,top,views,profiles


def trials():
    g=np.random.default_rng([SEED,3])
    ix=np.arange(12)
    return np.array([ix]+[g.permutation(ix) for _ in range(65535)])


def summarize(data):
    perm=trials()
    rows,details,contrib,offsets=[],[],[],[]
    counts=[]
    for index,method in enumerate(METHODS):
        for c,panel in enumerate('BI'):
            s=restore(data[index,c],c)
            w,top,views,profile=statistics(s)
            tag=dict(method=method,panel=panel)
            details.extend(dict(**tag,**x) for x in views)
            for i in range(12):
                paired=F(int(w[i,i]),RANK)
                other=F(int(w[i].sum()-w[i,i]),11*RANK)
                contrib.append(dict(**tag,draw=i+12,paired=paired,other=other,delta=paired-other,
                                     top=F(int(top[i,i]),TOP)))
            for k,x in enumerate(profile):
                offsets.append(dict(**tag,offset=k,rank=F(int(x),12*RANK)))
            draws=w[np.arange(12),perm].sum(axis=1)
            hits=int((draws>=draws[0]).sum())
            assert int(draws[0])==int(w.trace())
            counts.append(draws)
            m,b,d=rates(w,RANK)
            best,wrong,_=rates(top,TOP)
            rows.append(dict(**tag,paired=m,other=b,delta=d,top=best,other_top=wrong,
                        draw_rank=sum(v['draw_rank'] for v in views)/4,
                        draw_top=sum(v['draw_top'] for v in views)/4,
                        lowest=min(v['delta'] for v in views),tail=hits,p=F(hits,len(draws))))
    return rows,details,contrib,offsets,np.asarray(counts,dtype='<i4').T.copy()


def gates(rows):
    decisions={}
    for panel in 'BI':
        row={z['method']:z for z in rows if z['panel']==panel}
        h,u=row['H'],row['U']
        acoustic=u['paired']>=F(3,5) and u['delta']>=F(3,100)
        requirements=dict(acoustic=acoustic,tail=h['p']<=F(1,40),rank=h['paired']>=F(11,20),
           contrast=h['delta']>=F(3,100),directions=h['lowest']>0,
           timing=h['delta']>=row['T']['delta']+F(1,50),
           shuffle=h['delta']>=row['R']['delta']+F(1,50))
        result='inconclusive' if not acoustic else ('pass' if all(requirements.values()) else 'stop')
        decisions[panel]=dict(checks=requirements,result=result)
    return dict(panels=decisions,discrete=False,field=False)


def main(check):
    start=time.process_time()
    out=summarize(archive())
    blobs={'s136-'+n+'.csv':table(v) for n,v in zip(['results','views','draws','offsets'],out[:4])}
    blobs['s136-totals.npy']=array(out[4])
    blobs['s136-gates.json']=dump(gates(out[0]))
    for n,value in blobs.items():
        save(n,value,check)
    ledger=dict(lock=sha('s136-lock.json'),outputs={n:sha(n) for n in blobs})
    save('s136-ledger.json',dump(ledger),check)
    print('PASS S136 comparison',sha('s136-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
