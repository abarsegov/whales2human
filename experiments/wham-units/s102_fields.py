"""Separate reporter for future synthetic studies. No positional detector lookup."""
import csv,itertools,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
KEYS=tuple(itertools.product(('wh','ac'),(0,64,128,192)))


def peak_counts(times):
    """Require an explicit mapping keyed by detector name and placement."""
    if set(times)!=set(KEYS):
        raise ValueError('Missing or unknown detector and placement combination')
    return {f'{channel}{k}':len(times[channel,k]) for channel,k in KEYS}


def main():
    # Distinct counts also find swaps that sparse noise would hide.
    dummy={key:range(j) for j,key in enumerate(KEYS)}
    expect={'wh0':0,'wh64':1,'wh128':2,'wh192':3,'ac0':4,'ac64':5,'ac128':6,'ac192':7}
    assert all(peak_counts(dict(seq))==expect for seq in itertools.permutations(dummy.items()))
    try:
        peak_counts({k:v for k,v in dummy.items() if k!=('wh',64)})
    except ValueError:
        pass
    else:
        raise AssertionError('Missing combination went undetected')
    index=json.loads((ROOT/'s102-truth.json').read_bytes())['index']
    with (ROOT/'s102-noise-erratum.csv').open() as f:
        correction=list(csv.DictReader(f))
    with (ROOT/'s102-noise.csv').open() as f:
        old=list(csv.DictReader(f))
    totals=[]
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as bank:
        for d,r in itertools.product(range(24),range(2)):
            by_key={}
            for j,k in enumerate((0,64,128,192)):
                for detector in ('wh','ac'):
                    by_key[detector,k]=bank[str(index[d][4][j][r])+'_'+detector]
            fields=peak_counts(by_key)
            assert all(int(correction[2*d+r][k])==n for k,n in fields.items())
            totals.append(sum(int(old[2*d+r][k])!=n for k,n in fields.items()))
    assert sum(totals)==52 and sum(v>0 for v in totals)==23
    print('PASS S102 future reporter, 40320 insertion orders and 384 archived counts')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise RuntimeError('Use assertions')
    main()
