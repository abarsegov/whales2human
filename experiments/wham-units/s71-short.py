"""S71 descriptive check after the primary decision. No alternate gate."""
import sys,io,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s71_predict import LOCK,PRED,SEAL,matrix
from s71_score import TRUTH,LEDGER,off,sha
from s71_source import ARMS


def main(check):
    ledger=json.loads(LEDGER.read_text())
    assert all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    assert ledger['lock']==sha(LOCK) and json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as file:
        save={k:file[k] for k in file.files}
    with (ROOT/'s71-records.csv').open(newline='') as f:
        results={(int(w['draw']),w['case'],w['arm'],int(w['receiver']),int(w['edge_layout'])):w
                 for w in csv.DictReader(f)}
    rows={}
    for i,b in enumerate(save['bundles']):
        q=truth[b[0,0]]
        if q['case']=='Noise':
            continue
        for arm in 'HDU':
            key=q['draw'],q['case'],arm
            record=results[key+(q['receiver'],q['edge'])]
            assert int(record['valid'])==1
            z=np.stack([off(matrix(save,i,ARMS.index(arm),j)).ravel() for j in range(4)])
            gram=z@z.T
            dist=1-0.5*((z[:,None]-z[None,:])**2).sum(axis=2)
            np.testing.assert_allclose(gram,dist,rtol=0,atol=1.e-10)
            near=gram[0,1]
            long=gram[0,2:].mean()
            short=gram[1,2:].mean()
            assert abs(near-float(record['near']))<1.e-9 and abs(long-float(record['flanks']))<1.e-9
            rows.setdefault(key,[]).append([near,long,short,short-long])
    assert len(rows)==216 and all(len(v)==4 for v in rows.values())
    buf=io.StringIO()
    writer=csv.writer(buf,lineterminator='\n')
    writer.writerow(['draw','case','arm','near','long','short','short_minus_long'])
    for key in sorted(rows):
        writer.writerow([*key,*np.mean(rows[key],axis=0)])
    path=ROOT/'s71-short.csv'
    data=buf.getvalue().encode('ascii')
    if check:
        assert path.read_bytes()==data
    else:
        with path.open('xb') as f:
            f.write(data)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    start=time.process_time()
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
    print('PASS S71 descriptive 20 ms comparisons, CPU',round(time.process_time()-start,3))
