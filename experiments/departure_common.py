"""DW-04. Same DW-02 alerts under both history controls."""
from collections import Counter,defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import departure_controls as dc


def reference(P,p,i,C):
    # One closest history per (other date, recent/older) stratum.
    refs = defaultdict(dict)
    for h in P:
        d = h.tag[:-1]
        if d==p.tag[:-1]:
            continue
        t = h.start+(i-p.start)
        if t>=h.end or not h.z[t]<10 or not h.usable(t):
            continue
        onsets = C[h.tag]
        prior = onsets[(onsets>=h.start)&(onsets<=t)]
        if not len(prior):
            continue
        kind = int(t-prior[-1]<300)
        cand = (dc.distances((p,i),(h,t)),h.tag,h.start,int(h.result(t) is not None))
        if d not in refs[kind] or refs[kind][d]>cand:
            refs[kind][d] = cand
    return refs[0],refs[1]


def main(table,folders):
    if not __debug__:
        raise RuntimeError('requires assertions')
    P,(A,_),(C,_) = dc.timers(table,folders)
    older,recent = [dc.match(P,A,C,k,True) for k in ('old','recent')]
    assert len(A)==len(older)==len(recent)==31
    x = dc.show('original older',older)
    y = dc.show('original recent',recent)
    assert (x[2],y[2])==(16,21) and abs(dc.avg(x[0].values())+.07639)<1e-5
    assert abs(dc.avg(y[0].values())-.22569)<1e-5
    cells = Counter()
    same = Counter()
    both = [[],[]]
    joint = {k:[[],[]] for k in [1,2]}
    for (p,i),a,b in zip(A,older,recent):
        refs = reference(P,p,i,C)
        for item,group in zip((a,b),refs):
            assert (item is not None)==(len(group)>=2)
            if item:
                assert np.isclose(item[3],np.mean([v[-1] for v in group.values()]))
        cells[int(a is not None),int(b is not None)] += 1
        if a is None or b is None:
            continue
        assert a[:3]==b[:3]
        both[0].append(a)
        both[1].append(b)
        common = set(refs[0]) & set(refs[1])
        same[len(common)] += 1
        if set(refs[0])==set(refs[1]):
            same['identical'] += 1
        for k in (1,2):
            for side in (0,1):
                group = refs[side]
                if len(common)<k:
                    joint[k][side].append(None)
                    continue
                rate = np.mean([group[d][-1] for d in sorted(common)])
                joint[k][side].append((*a[:3],rate,[]))
    for o,r in [(1,1),(1,0),(0,1),(0,0)]:
        print('older',o,'recent',r,'n',cells[o,r])
    print('common control date counts',sorted((k,v) for k,v in same.items() if k!='identical'),
          'same control sets',same['identical'])
    for scope,sets in [('shared warnings',both),('one common date',joint[1]),('two common dates',joint[2])]:
        stats = [dc.show(scope+' '+s,rows) for s,rows in zip(('old','new'),sets)]
        assert stats[0][0].keys()==stats[1][0].keys()
        print('enough support',stats[0][2]>=10 and len(stats[0][0])>=5)


if __name__=='__main__':
    main(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
