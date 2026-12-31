"""Signed agreement and draw-level randomization. No model or fitting."""
import io,sys,time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s112_common import digest,read,encode,output,tab
import s131_verify
import s133_verify
from s134_proxy import calculations

PINS={'s125-lock.json':'f98e71069b5b22893f81eaf93fea5f050040afc39d8c16df52deb1f1245d83e8',
      's131-ledger.json':'5fbd56fc30decd9528f92a6227bf1b70505c84e160993766e736de91b36cbddb',
      's133-ledger.json':'1c1545479c5bae8369b9ee1fa7ab59233e7bcef292ca5b0efa8cefdbadc085c7'}
CODE=['s134-plan.md','s134_proxy.py','s134_score.py','s134_verify.py','s134_examples.py']
R=32768


def archive():
    assert all(digest(n)==v for n,v in PINS.items())
    s131_verify.main(True)
    assert read('s131-gates.json')['eligible']
    s133_verify.run()
    pol=read('s125-lock.json')['splits']
    assert [(q['h'],q['u']) for q in pol]==[(1,-1),(1,-1)]
    archive=read('s131-truth.json')
    ranks=np.load(ROOT/'s131-ranks.npy',allow_pickle=False)
    for k,label in [(1,'I'),(0,'B')]:
        x=np.array([[r['delays'][k] for r in group] for group in archive['settings']])
        assert x.shape==(24,2,30) and np.all((abs(x)>0)&(abs(x)<=5))
        ids=np.array(archive['index'])[:,k]
        # Readout, draw, placement, recording, position.
        view=np.sign(ranks[[1,2]][:,ids,:30]).astype(np.int64)
        assert view.shape==(2,24,2,2,30)
        correct=view*np.sign(x).astype(np.int64)[None,:,None,:,:]
        correct[1]*=-1
        yield label,correct.reshape(2,24,2,60)
        if k==0:
            cls=5*(x>0)+np.searchsorted([.125,.25,1.,3.,5.],abs(x))
            assert np.all(np.sort(cls)==np.repeat(np.arange(10),3))
            idx=np.argsort(cls,axis=-1,kind='stable')
            matched=np.take_along_axis(correct,idx[None,:,None,:,:],axis=-1)
            yield 'M',matched.reshape(2,24,2,60)


def ratio(n,d):
    return F(int(n),int(d)) if d else ''


def stats(a,b):
    cell=np.bincount(((a+1)*3+b+1).ravel(),minlength=9).reshape(3,3)
    total=a.size
    both=int(cell[0,0])
    agreed=both+int(cell[2,2])
    clash=int(cell[0,2]+cell[2,0])
    ea,eb=ratio(a.sum(),total),ratio(b.sum(),total)
    joint=ratio((a*b).sum(),total)
    assert cell.sum()==total and joint==F(agreed-clash,total)
    labels={i:s for i,s in enumerate('WNC')}
    return {**{labels[i]+labels[j]:int(cell[i,j]) for i,j in np.ndindex(3,3)},
         'n':total,'agreement':agreed,'wrong':both,'wrong_given_agreement':ratio(both,agreed),
         'conflicts':clash,'unavailable':total-agreed-clash,
         'mean0':ea,'mean30':eb,'product':ea*eb,'joint':joint,'gap':joint-ea*eb,
         'factor':ea*eb/joint if joint else ''}


def contrast(w,m=60):
    n=len(w)
    return F(int(n*w.trace()-w.sum()),n*n*m)


def test(w,perms,width=60):
    n=len(w)
    assert perms.shape[1]==n and np.array_equal(perms[0],np.arange(n))
    counts=w[np.arange(n),perms].sum(axis=1)
    assert counts[0]==w.trace()
    distances=abs(n*counts-w.sum())
    hits=int(np.sum(distances>=distances[0]))
    left=contrast(w[:n//2,:n//2],width)
    right=contrast(w[n//2:,n//2:],width)
    p=F(hits,len(perms))
    decision=p<=F(1,120)
    rec=dict(paired=F(int(w.trace()),n*width),center=F(int(w.sum()),n*n*width),
             excess=contrast(w,width),first=left,second=right,tail=hits,p=p,
             flagged=int(decision),shared=int(decision and left>0 and right>0))
    return rec,counts


def main(check):
    started=time.process_time()
    rng=np.random.Generator(np.random.PCG64(261231134))
    idx=np.arange(24)
    permutations=np.array([idx]+[rng.permutation(idx) for _ in range(R-1)])
    assert np.all(np.sort(permutations,axis=1)==idx)
    rows,tests,draws,columns=[],[],[],[]
    joint={}
    for design,panel in archive():
        for tag,arr in zip(['H2','U'],panel):
            a,b=arr[:,0],arr[:,1]
            base=dict(design=design,method=tag)
            entry=stats(a,b)
            if design!='M':
                rows.append({**base,**entry})
                joint[design,tag]=entry
            else:
                assert entry==joint['B',tag]
            w=a@b.T
            val,scores=test(w,permutations)
            assert entry['joint']==val['paired']
            tests.append({**base,**val})
            columns.append(scores)
            for d in range(24):
                draws.append(dict(**base,draw=d,self_dot=int(w[d,d]),row_sum=int(w[d].sum()),
                                  column_sum=int(w[:,d].sum()),**stats(a[d],b[d])))
    results={f's134-{name}.csv':tab(items) for name,items in
             [('events',rows),('tests',tests),('draws',draws),('bounds',calculations())]}
    buff=io.BytesIO()
    np.save(buff,np.array(columns,dtype='<i2').T.copy(),allow_pickle=False)
    results['s134-scores.npy']=buff.getvalue()
    flags=dict(rejected={r['design']:bool(r['flagged']) for r in tests
                if r['method']=='H2' and r['design']!='M'},
                calibration_applied=False,units=False,field=False)
    results['s134-gates.json']=encode(flags)
    for n,b in results.items():
        output(n,b,check)
    output('s134-ledger.json',encode(dict(inputs=PINS,code={k:digest(k) for k in CODE},
                  outputs={n:digest(n) for n in results})),check)
    print('PASS S134 result',digest('s134-ledger.json'),'CPU',round(time.process_time()-started,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
