"""DE-02. Python 3.11+ and NumPy. Reuse DE-01. All optima use outcomes."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
import io
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import depth_envelope as de


def subset(rows, keep):
    return [t for t in rows if keep(t)]


def estimate(rows, cap=None, tie=False):
    counts = Counter(t[0] for t in rows)
    days = [t[0] for t in rows]
    residual = [t[7] for t in rows]
    w = [F(1, len(counts)*counts[d]) for d in days]
    cue = [t[8] for t in rows]
    if tie:
        for side in (-1, 1):
            maxima = [max([F()] + [side*z for z,d in zip(cue,days) if d == day]) for day in counts]
            cutoff = sorted(maxima)[-2]
            cue = [side*min(side*z,cutoff) if z*side>0 else z for z in cue]
    u = de.project(cue,residual,w,False,cap)
    lo,hi = de.certify(cue,residual,w,u,cap=cap)
    if tie:
        for side in (-1,1):
            peak = max(side*x for x in u)
            assert peak <= 0 or len({d for v,d in zip(u,days) if side*v==peak}) >= 2
    gains = [a*(2*r*x-x*x) for a,r,x in zip(w,residual,u)]
    base = sum(a*r*r for a,r in zip(w,residual))
    assert F(lo) <= sum(gains) <= F(hi)
    pct = 100 * sum(gains)/base
    assert (pct < 1 and 100*F(hi)<base) or (pct >= 1 and 100*F(lo)>=base)
    return pct,u,gains


def compare(label, rows):
    full,u,gains = estimate(rows)
    capped = estimate(rows, cap=.5)[0]
    tied = estimate(rows, tie=True)[0]
    assert 0 <= capped <= full and 0 <= tied <= full
    print('%-20s %3d   %9.6f   %9.6f   %9.6f' %
          (label,len(rows),float(full),float(capped),float(tied)))
    return u,gains


def challenge(label,rows,u,gains):
    peak = max(map(abs,u))
    ids = [i for i,x in enumerate(u) if abs(x)==peak]
    blocks = {(rows[i][0],rows[i][2]) for i in ids}
    for i in ids:
        print(label,'peak', *rows[i][:7], 'signed correction %.7f' % float(u[i]))
    print(label,'share of full gain %.5f%%'%float(100*sum(gains[i] for i in ids)/sum(gains)))
    compare(label+' no peak block',subset(rows,lambda t:(t[0],t[2]) not in blocks))


def load_panel(ref, data, shift=0, strict=False):
    with redirect_stdout(io.StringIO()):
        days,r,q,cue = de.rebuild(ref,data,None,shift,strict)
    rows = list(ref.cases(data,shift=shift,strict=strict))
    assert len(rows)==len(r) and all(t[0]==d and t[7]==v for t,d,v in zip(rows,days,q))
    assert len({t[:3] for t in rows})==len(rows)
    return [tuple(t[:7])+(F(float(y)),z) for t,y,z in zip(rows,r,cue)]


def main(table,program):
    if not __debug__:
        raise RuntimeError('requires assertions')
    ref = de.reference(program)
    with redirect_stdout(io.StringIO()):
        data = ref.load(table)
    main = load_panel(ref,data)
    minus = load_panel(ref,data,-2)
    assert len(main)==716 and len(minus)==731
    print('Best % reduction over history. Same date weights within each panel.')
    print('panel                  n        full      cap .5   two dates')
    a = compare('main',main)
    b = compare('minus2',minus)
    compare('plus2',load_panel(ref,data,2))
    compare('strict',load_panel(ref,data,strict=True))
    for day in de.DATES:
        compare('omit '+day,subset(main,lambda t:t[0]!=day))
    challenge('main',main,*a)
    challenge('minus2',minus,*b)
    left,right = [{t[:3]:t for t in rows} for rows in (main,minus)]
    overlap = sorted(left.keys() & right.keys())
    print('common blocks directed',len(overlap),'main only',len(main)-len(overlap),
          'minus2 only',len(minus)-len(overlap))
    assert len(overlap)==654
    print('different order',sum((left[k][8]>0)!=(right[k][8]>0) for k in overlap),
          'different ratio or order',sum(left[k][8]!=right[k][8] for k in overlap),
          'changed historical endpoints',sum(left[k][3:5]!=right[k][3:5] for k in overlap),
          'changed target endpoints',sum(left[k][5:7]!=right[k][5:7] for k in overlap))
    for key,label in [(left,'main'),(right,'minus2')]:
        compare(label+' shared',[key[k] for k in overlap])
    print('all checks passed')


if __name__ == '__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
