"""S135 conditional comparison of two acoustic renderings after the blind lock."""
from pathlib import Path
import sys,time,csv,io
from math import comb
from fractions import Fraction as F
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s135_common import ROOT,read,digest,pins,output,encode,tab,index,eligible,US,ARCHIVE
import s131_verify

def unpack():
    lock=read('s135-lock.json')
    assert lock['code']==pins() and lock['observations']==digest('s135-observations.npz')
    assert lock['ranks']==digest('s135-ranks.npy')
    assert lock['seal']==digest('s135-seal.json')
    assert read('s135-seal.json')['truth']==digest('s135-truth.json')
    truth=read('s135-truth.json')
    ids=index()
    assert np.array_equal(ids,truth['index'])
    with np.load(ROOT/'s135-observations.npz',allow_pickle=False) as z:
        ticks=z['times']
    rows=[]
    ok=True
    for d,c,r in np.ndindex(24,3,2):
        expected=np.array(truth['settings'][d][r]['samples'])*88200
        seq=[]
        details=[]
        for j in range(2):
            i=int(ids[d,c,j,r])
            for a,det in enumerate(['wh','ac']):
                v=ticks[i,a]
                t=v[v>=0]
                seq.append(t)
                slip=int(np.max(abs(t-expected))) if c<2 and len(t)==30 else None
                if c<2:
                    ok=ok and slip is not None and slip<=35*US
                details.append(dict(panel='BIN'[c],draw=d,record=r,slot=i,ms=30*j,detector=det,
                                    count=len(t),max_error_ticks=slip))
        use=eligible(seq)
        ok=ok and use==(c<2)
        rows.extend(dict(row,eligible=int(use)) for row in details)
    return ids,truth['settings'],rows,bool(ok)


def verify_pair(old,new):
    assert len(old)==len(new)==24
    prior=set()
    for a,b in zip(old,new):
        assert len(a)==len(b)==2
        for left,right in zip(a,b):
            x,y=(np.array(u['delays']) for u in (left,right))
            assert x.shape==y.shape==(2,30) and (abs(x)>0).all() and (abs(x)<=5).all()
            assert x.tobytes()==y.tobytes()
            for v in (left,right):
                t=tuple(v['samples'])
                assert len(t)==30 and t not in prior
                prior.add(t)
    assert len(prior)==96


def aggregate(c):
    # c has one row per placement, W=−1, abstention=0, C=+1
    n=c.shape[1]
    assert c.shape==(4,n)
    ans={}
    for key,indices in [('A',[(0,1)]),('F',[(2,3)]),('AF',[(0,3)]),
                        ('FA',[(1,2)]),('within',[(0,1),(2,3)]),('across',[(0,3),(1,2)])]:
        x,y=[np.concatenate([c[z[j]] for z in indices]) for j in range(2)]
        v=x*y
        agree=int(sum(v==1))
        conflict=int(sum(v==-1))
        missing=int(sum(v==0))
        errors=int(sum(x<0)+sum(y<0))
        both=int(np.sum((x<0)&(y<0)))
        # Conditioning uses every wrong first call, including a missing partner.
        ans[key]=dict(total=len(x),agreement=agree,conflict=conflict,missing=missing,
                 both=both,errors=errors,rate=F(both,len(x)),wrong_agree=F(both,agree) if agree else '',
                 repeat=F(2*both,errors) if errors else '')
    a,b,f,g=(c<0).astype(np.int64)
    num=int(np.sum((a-f)*(b-g)))
    assert num==ans['within']['both']-ans['across']['both']
    return ans,num


def primary(nums):
    assert len(nums)==24
    wins=sum(100*v>120 for v in nums)
    p=F(sum(comb(24,i) for i in range(wins,25)),2**24)
    return dict(delta=F(sum(nums),2880),first=F(sum(nums[:12]),1440),
                second=F(sum(nums[12:]),1440),wins=wins,p=p)


def reference(c,perms):
    a,b,f,g=(c.transpose(1,0,2)<0).astype(np.int64)
    w=a@g.T+b@f.T
    total=w[np.arange(len(w)),perms].sum(axis=1)
    assert total[0]==w.trace() and np.max(total)<=2880
    def delta(m):
        n=len(m)
        return F(int(n*m.trace()-m.sum()),n*n*120)
    tail=int((total>=total[0]).sum())
    return dict(paired=F(int(total[0]),2880),center=F(int(w.sum()),24*2880),
          delta=delta(w),first=delta(w[:12,:12]),second=delta(w[12:,12:]),
          tail=tail,p=F(tail,len(perms))),total


def grade(entry,absence,method,is_primary):
    if method=='U':
        return 'reference'
    if absence:
        return 'abstention'
    if entry['p']>F(1,100) or min(entry['first'],entry['second'])<=0:
        return 'no'
    if is_primary and entry['delta']<=F(1,100):
        return 'no'
    return 'yes'


def rows(ids,settings):
    old=read('s131-truth.json')
    verify_pair(old['settings'],settings)
    data=[np.load(ROOT/(n+'-ranks.npy'),allow_pickle=False) for n in ('s131','s135')]
    rng=np.random.Generator(np.random.PCG64(261231135))
    ident=np.arange(24)
    perm=np.array([ident]+[rng.permutation(ident) for _ in range(32767)])
    assert np.all(np.sort(perm,axis=1)==ident)
    source=list(csv.DictReader((ROOT/'s134-events.csv').read_text().splitlines()))
    details,by_draw,main,ref,columns=[],[],[],[],[]
    for k,panel in [(1,'I'),(0,'B')]:
        x=np.array([[r['delays'][k] for r in d] for d in settings])
        for name,j,pol in [('H2',1,1),('U',2,-1)]:
            correct=np.concatenate([pol*np.sign(a[j,ix[:,k],:30])*np.sign(x[:,None])
                   for a,ix in zip(data,[np.array(old['index']),ids])],axis=1).astype(int)
            assert correct.shape==(24,4,2,30)
            c=correct.reshape(24,4,60)
            allrows,net=aggregate(c.transpose(1,0,2).reshape(4,-1))
            known,=[r for r in source if r['design']==panel and r['method']==name]
            for f,g in [('agreement','agreement'),('both','wrong'),('conflict','conflicts'),
                          ('missing','unavailable')]:
                assert allrows['A'][f]==int(known[g])
            tag=dict(panel=panel,method=name)
            details.extend(dict(**tag,pair=h,**v) for h,v in allrows.items())
            nums=[]
            for d,u in enumerate(c):
                counts,diff=aggregate(u)
                nums.append(diff)
                by_draw.append(dict(**tag,draw=d,**{h:v['both'] for h,v in counts.items()},
                    abstain=int(np.sum(u==0)),net=diff))
            assert sum(nums)==net
            abstain=int(np.sum(c==0))
            m=primary(nums)
            main.append(dict(**tag,abstain=abstain,**m,pass_rule=grade(m,abstain,name,True)))
            designs=[(panel,c)]
            if k==0:
                key=5*(x>0)+np.searchsorted([.125,.25,1.,3.,5.],abs(x))
                assert np.all(np.sort(key)==np.repeat(np.arange(10),3))
                order=np.argsort(key,axis=-1,kind='stable')
                designs.append(('M',np.take_along_axis(correct,order[:,None],axis=3).reshape(24,4,60)))
            for label,arr in designs:
                q,t=reference(arr,perm)
                assert q['paired']==allrows['across']['rate']
                ref.append(dict(design=label,method=name,**q,pass_rule=grade(q,abstain,name,False)))
                columns.append(t)
    buf=io.BytesIO()
    np.save(buf,np.asarray(columns,dtype='<i2').T.copy(),allow_pickle=False)
    return dict(pairs=details,draws=by_draw,primary=main,reference=ref),buf.getvalue()


def main(check):
    start=time.process_time()
    s131_verify.main(True)
    assert read('s131-gates.json')['eligible']
    ids,settings,detect,ok=unpack()
    outputs={'s135-detectors.csv':tab(detect)}
    gates=dict(eligible=ok,primary={},secondary={},unit_claim=False,field_claim=False)
    if ok:
        tables,scores=rows(ids,settings)
        for key,table in tables.items():
            outputs['s135-'+key+'.csv']=tab(table)
        outputs['s135-scores.npy']=scores
        gates['primary']={r['panel']:r['pass_rule'] for r in tables['primary'] if r['method']=='H2'}
        gates['secondary']={r['design']:r['pass_rule'] for r in tables['reference'] if r['method']=='H2'}
    outputs['s135-gates.json']=encode(gates)
    for n,b in outputs.items():
        output(n,b,check)
    ledger=dict(inputs=ARCHIVE,lock=digest('s135-lock.json'),outputs={n:digest(n) for n in outputs})
    output('s135-ledger.json',encode(ledger),check)
    print('PASS S135 evaluation',digest('s135-ledger.json'),'eligible',ok,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
