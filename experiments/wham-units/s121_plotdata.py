"""Plot every eligible H response in both placements, without filtering."""
from pathlib import Path
import sys,io,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,output,index


def main(check):
    assert read('s121-lock.json')['ranks']==digest('s121-ranks.npy')
    assert read('s121-ledger.json')['outputs']['s121-skills.csv']==digest('s121-skills.csv')
    h=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)[0,0]
    order=index(99)[:,:4].transpose(0,3,1,2)
    z=h[order].swapaxes(-1,-2).reshape(-1,2)/23041.
    y=np.array([r['delays'] for d in read('s99-truth.json')['settings'] for r in d]).ravel()
    assert len(y)==5760 and z.shape==(len(y),2)
    rows=list(csv.DictReader((ROOT/'s121-skills.csv').read_text().splitlines()))
    r=next(r for r in rows if (r['arm'],r['mode'],r['target'])==('H','G','folded'))
    est=2.5*(1+int(r['polarity'])*z)
    assert (est>0).all() and (est<5).all()
    errors=abs(est-abs(y[:,None])).mean(0)
    assert np.allclose(errors,2.5*np.array([float(r['mae0']),float(r['mae30'])]),atol=1e-12,rtol=0)
    output('s121-points.bin',np.column_stack([y,est]).astype('<f4').tobytes(),check)
    print('PASS S121 figure',len(y),'paired observations, errors in ms',errors)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
