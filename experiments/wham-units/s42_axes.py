"""Fixed-axis scatter data for the calibration plot, without event annotations."""
import sys,io,csv
import numpy as np
from pathlib import Path
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s42_acoustic import PIN,MODEL,CAL,sha,frozen


def main():
    assert sha(PIN)=='b128e6c5ee1df3c372ed436bd6e6b553088582e180d8ccdaf4c1598f358083d5'
    wa,ra,_=frozen()
    with np.load(MODEL,allow_pickle=False) as f:
        wh,rh=f['H'],f['ref'][0]
    with np.load(CAL,allow_pickle=False) as f:
        a=f['X']@wa-ra
        h=f['H'].astype(float)@wh-rh
    z=np.stack((a[:,:,0],h[:,:,0],a[:,:,1],h[:,:,1]),axis=-1).reshape(-1,4)
    assert z.shape==(5520,4)
    assert np.max(abs(z.mean(0)))<1e-8 and np.max(abs(z.std(0)-1))<1e-8
    with (ROOT/'s42-orientation.csv').open(encoding='ascii',newline='') as f:
        rows=list(csv.DictReader(f))
    for k,key in ((0,'H1_A1'),(2,'H2_A2')):
        y=np.corrcoef(z[:,k],z[:,k+1])[0,1]
        assert all(abs(y-float(row['full']))<1e-10 for row in rows if row['pair']==key)
    data=io.StringIO(newline='')
    np.savetxt(data,z,fmt='%.10g',delimiter=',',header='A1,H1,A2,H2',comments='')
    path=ROOT/'s42-axes.csv'
    if not path.exists():
        with path.open('xb') as out:
            out.write(data.getvalue().encode('ascii'))
    assert path.read_bytes()==data.getvalue().encode('ascii')
    print('PASS 5520 paired projections',z.min(0).round(3),z.max(0).round(3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
