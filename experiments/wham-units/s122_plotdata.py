"""Every paired S99 event for plotting. No selection of events."""
from pathlib import Path
import sys,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,index,digest,output


def main(check):
    assert digest('s122-ranks.npy')==read('s122-lock.json')['files']['s122-ranks.npy']
    assert digest('s122-skills.csv')==read('s122-ledger.json')['outputs']['s122-skills.csv']
    h=np.load(ROOT/'s122-ranks.npy',allow_pickle=False)
    loc=index(99)[:,:4].transpose(0,3,1,2)
    y=np.array([r['delays'] for d in read('s99-truth.json')['settings'] for r in d]).ravel()
    rows=list(csv.DictReader((ROOT/'s122-skills.csv').read_text().splitlines()))
    columns=[y]
    for j,(a,target) in enumerate([('H1','folded'),('H2','signed')]):
        rec=next(r for r in rows if r['arm']==a and r['target']==target)
        z=h[j][loc].swapaxes(-1,-2).reshape(-1,2)/23041.
        assert len(y)==5760 and z.shape==(len(y),2)
        est=z*int(rec['polarity'])
        t=y/5 if j else 2*abs(y)/5-1
        expected=np.array([float(rec['mae0']),float(rec['mae30'])])
        assert abs(abs(est-t[:,None]).mean(0)-expected).max()<1.e-12
        columns.append(5*est if j else 2.5*(est+1))
    output('s122-points.bin',np.column_stack(columns).astype('<f4').tobytes(),check)
    print('PASS S122 figure 5760 pairs, two projections at both placements')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
