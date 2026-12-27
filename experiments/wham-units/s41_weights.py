"""Display the one locked spectral regression. No study outcomes, refitting or band search."""
from pathlib import Path
import csv, io, sys
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s41_acoustic import frozen


def main():
    W,ref,bias=frozen()
    assert W.shape==(257,2) and np.isfinite(W).all()
    stream=io.StringIO(newline='')
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(('bin','hz','energy','contrast','energy_scaled','contrast_scaled'))
    scale=np.max(abs(W),axis=0)
    assert (scale>0).all()
    for i,row in enumerate(W):
        out.writerow((i,16000*i/512,*row,*(row/scale)))
    data=stream.getvalue().encode('utf8')
    path=ROOT/'s41-weights.csv'
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    assert path.read_bytes()==data
    print('257 frequency rows',sha256(data).hexdigest())
    for j in range(2):
        print(('energy','contrast')[j],'min and max coefficient frequencies (Hz)',
              int(np.argmin(W[:,j]))*31.25,int(np.argmax(W[:,j]))*31.25,'absolute scale',scale[j])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
