"""After scoring only. What would projection do to perfect binary features?"""
from pathlib import Path
import sys,json,csv
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s74_source import sha,DEN
from s74_predict import split,unit
from s74_projection_check import reference


def main(check):
    ledger=json.loads((ROOT/'s74-ledger.json').read_text())
    assert ledger['lock']==sha(ROOT/'s74-locked.json')
    assert all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    assert json.loads((ROOT/'s74-locked.json').read_text())['seal']==sha(ROOT/'s74-seal.json')
    source=ROOT/'s74-truth.json'
    assert json.loads((ROOT/'s74-seal.json').read_text())['truth']==sha(source)
    truth=json.loads(source.read_text())
    subset=[v for v in truth if v['case']=='X' and v['phase']==0 and v['shift']==0]
    idx={(v['draw'],v['receiver']):v for v in subset}
    assert len(idx)==len(subset)==48
    with (ROOT/'s74-records.csv').open(newline='') as f:
        acoustic={(int(v['draw']),int(v['receiver']),int(v['k'])):v
                  for v in csv.DictReader(f) if v['case']=='X' and v['arm']=='U'}
    assert len(acoustic)==96
    out={'scope':'Post-score ideal X signs at true event times. No blind evidence or new gate.',
         'expected_loss_under_random_balance':4/29}
    for m,mode in zip('RCV',('raw','clock','sham')):
        hits=[]
        agreement=[]
        err=[]
        loss=[]
        quality=[]
        for d,r in np.ndindex(24,2):
            v=idx[d,r]
            q=unit(np.asarray(v['labels'],dtype=float))
            times=np.asarray(v['samples'],dtype=np.int64)*DEN
            assert abs(sum(q))<1.e-12 and len(q)==30
            p=reference(times,mode)
            shifted=reference(times+441*64*32000,mode)
            assert np.max(abs(p-shifted))<1.e-12
            residual=p@q
            g=unit(np.outer(residual,residual))
            retained=float(q@g@q)
            removed=float(np.sum((q-residual)**2))
            assert abs(retained+removed-1)<1.e-12
            loss.append(removed)
            quality.append(retained)
            labels=split(g)
            hit=bool(len(labels) and abs(labels@v['labels'])>=22)
            hits.append(hit)
            for k in (0,64):
                w=acoustic[d,r,k]
                err.append(abs(float(w['q'+m])-retained))
                agreement.append(int(w['hit'+m])==int(hit))
        out[m]=dict(draws_both=int(np.all(np.array(hits).reshape(24,2),axis=1).sum()),
                    renderings=sum(hits),median_retained=float(np.median(quality)),
                    mean_loss=float(np.mean(loss)),max_loss=float(max(loss)),
                    median_absolute_error_U=float(np.median(err)),max_absolute_error_U=float(max(err)),
                    matches_U=sum(agreement))
    assert out['R']['renderings']==48
    dst=ROOT/'s74-ideal.json'
    if check:
        assert json.loads(dst.read_text())==out
    else:
        with dst.open('x') as f:
            json.dump(out,f,indent=2)
    print('PASS S74 post-score ideal signs',sha(dst))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
