"""Post-lock negative-control audit using only scheduled event times."""
from pathlib import Path
import sys,csv,json,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_source import sha,parameters
from s70_score import TRUTH,LEDGER,LOCK,PRED,SEAL,perms,test


def direct(times):
    dt=np.diff(times).astype(float)
    t=np.r_[dt[0],dt]
    y=t-t.mean()
    g=np.outer(y,y)
    return g/np.linalg.norm(g)


def main():
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    with (ROOT/'s70-records.csv').open(newline='') as f:
        existing={int(z['draw']):z for z in csv.DictReader(f) if z['case']=='X' and z['arm']=='T' and z['view']=='pool'}
    truth=json.loads(TRUTH.read_text())
    slots={(z['draw'],z['receiver']):z for z in truth if z['case']=='X' and z['shift']==0}
    rows=[]
    for d in range(24):
        a,b=slots[d,0],slots[d,1]
        assert a['samples']==parameters(d,0)[0].tolist() and b['samples']==parameters(d,1)[0].tolist()
        order=np.argsort(b['identity'])
        A=direct(a['samples'])
        B=direct(b['samples'])[np.ix_(order,order)]
        scores,panel=test(A,B,perms(d,np.asarray(a['labels'])))
        # Verify unrestricted timing scores separately by QR and upper triangles.
        i,j=np.triu_indices(30,1)
        q,_=np.linalg.qr(np.eye(30)[i]+np.eye(30)[j])
        def triangle(g):
            y=g[i,j]
            y=y-q@(q.T@y)
            return y/np.linalg.norm(y)
        source=triangle(A)
        target=np.zeros((30,30))
        target[i,j]=triangle(B)
        target=target+target.T
        g=np.random.default_rng([26122770,d,30])
        trial=np.stack([g.permutation(30) for _ in range(199)])
        assert abs(source@target[i,j]-scores['score'])<1.e-10
        np.testing.assert_allclose(target[trial[:,i],trial[:,j]]@source,panel[0],rtol=0,atol=1.e-10)
        h=existing[d]
        rows.append(dict(draw=d,raw_excess=scores['excess'],raw_reach=scores['reach'],raw_hit=scores['hit'],
                         detected_excess=float(h['excess']),detected_reach=int(h['reach']),detected_hit=int(h['hit'])))
    return dict(ledger=sha(LEDGER),scheduled_hits=[r['draw'] for r in rows if r['raw_hit']],
                detected_hits=[r['draw'] for r in rows if r['detected_hit']],draws=rows)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    start=time.process_time()
    with threadpool_limits(limits=1):
        obj=main()
    path=ROOT/'s70-timing.json'
    if sys.argv[1:]:
        assert json.loads(path.read_text())==obj
    else:
        with path.open('x') as f:
            json.dump(obj,f,indent=2,allow_nan=False)
    print('PASS S70 scheduled timing',obj['scheduled_hits'],obj['detected_hits'],'CPU',round(time.process_time()-start,3))
