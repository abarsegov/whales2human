"""FL134. Compare forecasts on a common opportunity set, with no alert selection."""
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import stream


@dataclass(frozen=True)
class Decision:
    row: stream.Issue
    offset: int
    immediate: bool
    late: bool


def all_times(tag,who):
    b = tag[who]
    for name,a in tag.items():
        if name==who:
            continue
        pool = defaultdict(list)
        for i,g in enumerate(stream.grid(a,b)):
            info = stream.candidate(a,b,g)
            if info is None:
                continue
            group,x = info
            previous = pool[group]
            forecast = stream.comparison(previous,g,x)
            y = b.depth(g+60)-x[0]
            previous.append((g,x,y))
            if forecast is None:
                continue
            # The cue detector has no influence on eligibility or baseline.
            cut = g-5
            t = list(map(float,a.t[bisect_right(a.t,g-13):bisect_right(a.t,cut)]))
            ready = any(e>g-10 and e>=group[0] and stream.arrival.risk(t,e,cut)=='none'
                        for e in stream.arrival.ends(t))
            t = list(map(float,a.t[bisect_right(a.t,g-133):bisect_right(a.t,g-120)]))
            late = any(g-130<e<=g-125 and e>=group[0] for e in stream.arrival.ends(t))
            row = stream.Issue(g,name,group[1],group[2]*(y-forecast))
            yield Decision(row,i%12,ready,late)


def confirm(v,original):
    for policy,flag in [('cert','immediate'),('late','late')]:
        accept = {}
        for entry in sorted(v,key=lambda x:x.row.key):
            if not getattr(entry,flag):
                continue
            r = entry.row
            if not accept or r.g-next(reversed(accept))[0]>=60:
                accept[r.key] = r
        counts,issued,good = original[policy]
        assert len([x for x in v if getattr(x,flag)])==counts[4]
        assert list(accept)==list(issued)
        assert {k:r for k,r in accept.items() if isfinite(r.error)}==good
        assert all((r.h,r.sender)==(issued[k].h,issued[k].sender) for k,r in accept.items())


def gains(v):
    err = np.array([x.row.error for x in v])
    now = np.array([x.immediate for x in v],bool)
    late = np.array([x.late for x in v],bool)
    n = len(v)
    # Squared, then absolute, comparator loss minus immediate loss.
    factors = np.column_stack((np.zeros(n),np.ones(n),late,now))
    loss = abs(err[:,None]-2*factors)
    delta = factors[:,3:] - factors[:,:3]
    contrast = loss[:,:3]**2-loss[:,3:]**2
    np.testing.assert_allclose(contrast,delta*(4*err[:,None]-4),rtol=0,atol=1e-7)
    absdiff = loss[:,:3]-loss[:,3:]
    np.testing.assert_allclose(absdiff,delta*np.clip(2*err[:,None]-2,-2,2),rtol=0,atol=1e-7)
    assert not np.any(contrast[late==now,2])
    return now,late,loss,contrast,absdiff


def fmt(v):
    return ' '.join('%.7f'%x for x in v)


def report(label,issued,full=True):
    v = [x for x in issued if isfinite(x.row.error)]
    now,late,loss,d,l1 = gains(v)
    print('score',label,len(issued),len(v),int(sum(now)),int(sum(late)),int(sum(now&late)),
          fmt(d.mean(axis=0)),fmt(l1.mean(axis=0)))
    if not full:
        return
    uncued = loss[~now,:2]
    print('raw',label,fmt(np.mean(loss**2,axis=0)),
          'uncued',len(uncued),fmt(np.mean(uncued**2,axis=0)))
    for mode,values in [('history',[x.row.h for x in v]),('phase',[x.offset for x in v])]:
        values = np.array(values)
        subsets = [values!=j for j in np.unique(values)] if mode=='history' else [values==i for i in range(12)]
        assert all(x.any() for x in subsets)
        subset_gains = np.array([d[q].mean(axis=0) for q in subsets])
        print(mode,label,len(subsets),sum((subset_gains>0).all(axis=1)),
              fmt(subset_gains.min(axis=0)),fmt(subset_gains.max(axis=0)))


def reconstruct(path):
    tags = stream.read(path)
    original = {who:stream.build(tag,who) for tag in tags for who in tag}
    stream.verify(original)
    panels = {}
    for tag in tags:
        for who in tag:
            panels[who] = list(all_times(tag,who))
            confirm(panels[who],original[who])
    print('all certified and 120-second issues, missing outcomes and errors match')
    return panels


def main(path):
    panels = reconstruct(path)
    print('score recipient issued scored immediate late both, squared then absolute',
          'advantages over never, always, late')
    print('raw MSE never always late immediate, uncued n MSE never always')
    print('history/phase n, n winning all comparisons, lower then upper gains')
    for who in ('253a','140a','253b','253c','140b','215a','215b'):
        rows = panels[who]
        report(who,rows)
        for sender in sorted({x.row.sender for x in rows}):
            report(sender+'>'+who[-1],[x for x in rows if x.row.sender==sender],False)


if __name__=='__main__':
    main(Path(sys.argv[1]))
