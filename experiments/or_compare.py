"""OR-02. Compare the independently selected windows with both author readers."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from or_extract import extract


def main(source, csv):
    sys.path.insert(0, str(source))
    from study import Cases
    from independent import reconstruct
    parent = Cases(csv)
    other = reconstruct(csv, history_from_end=True)
    mine = extract(csv)
    keys = lambda records: set(r['anchor'] for r in records)
    p, m = keys(parent.rows), keys(mine)
    assert p==m, (len(p), len(m), sorted(p-m), sorted(m-p))
    assert len(mine) == len(parent.rows) == len(other) == 45
    largest = 0.
    for row, ref, alt in zip(mine, parent.rows, other):
        for field in ('anchor','target','status','date','y'):
            assert row[field] == ref[field], (row['anchor'],field,row[field],ref[field])
        assert alt[0] == row['anchor']
        for field, truth in [('base',ref['base']),('extra',ref['extra']),('issue',alt[5])]:
            diff = np.abs(np.subtract(row[field], truth))
            assert diff.max()<1e-12, (row['anchor'], field, diff.argmax(), diff.max())
            largest = max(largest,float(diff.max()))
    print('anchors and labels exact', len(mine), dict(Counter(r['status'] for r in mine)))
    print('onset and issue history and cue fields',45*(93+93+32),'max absolute difference',largest)
    print('unknown IDs',*(r['anchor'] for r in mine if r['y'] is None))
    print('dates',len(set(r['date'] for r in mine)), 'recorded positives',sum(r['y'] or 0 for r in mine))


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
