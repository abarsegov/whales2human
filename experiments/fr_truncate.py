"""Verify all pre-issue inputs from physically truncated, independently parsed marks."""
from pathlib import Path
import runpy
import sys

import numpy as np


def main(root):
    other = runpy.run_path(str(Path(__file__).with_name('fr_check.py')))
    primary = runpy.run_path(str(Path(__file__).with_name('fourth_rank.py')))
    a = primary['build'](root)
    limits, rows = other['load'](root)
    issues = other['construct'](limits, rows)
    assert len(a) == len(issues)
    for r, issue in zip(a, issues):
        assert tuple(r[:5]) == tuple(issue[k] for k in ('line','t','k','numerator','y'))
        tag, t, line = issue['tag'], issue['t'], issue['line']
        # Only retain one current prefix. Remove every other row starting
        # after T and every gap not yet complete, whatever its role.
        earlier = []
        for source in rows[tag]:
            now = source['start']
            if now > t:
                continue
            seen = []
            for delta in source['gaps']:
                now += delta
                if now > t:
                    break
                seen.append(delta)
            earlier.append(dict(source, gaps=seen))
        get = other['construct'](limits, {tag: earlier}, index_line=line)
        ref, = get
        assert ref['y'] == 0
        assert ref['x'] == issue['x'] and ref['rank'] == issue['rank'] and ref['d'] == issue['d']
        x = np.array(ref['x'])[[4,5,6,7,0,1,2,3,*range(8,15)]]
        np.testing.assert_allclose(r[12:], x, atol=1e-12, rtol=0)
        assert tuple(r[9:11]) == (ref['rank'], ref['d'])
    print('all baseline, rank and raw timing inputs recovered after truncation', len(issues))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
