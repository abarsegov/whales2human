"""SP-04. Check whether the original coda clock crosses two known jumps."""
import sys
from pathlib import Path
from statistics import median
import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired_peak as sp
vm = sp.vm


def anchors(ca, cb):
    links = sorted((b.start-a.start, a.row, b.row) for a in ca if a.n>=3
                   for b in cb if vm.same(a,b))
    # For each leftmost offset take all ties through left + 3 s, earliest wins.
    windows = [[r for r in links[i:] if r[0]-first[0]<=3.] for i, first in enumerate(links)]
    chosen = max(windows, key=len)
    off = median(v[0] for v in chosen)
    target, count = vm.clock(ca, cb)
    assert count==len(chosen) and abs(target-off)<1e-8
    return off, chosen


def classify(label, windows, t):
    assert windows and all(a<=b for a,b in windows)
    lo = min(a for a,b in windows)
    hi = max(b for a,b in windows)
    left = sum(b<t-30 for a,b in windows)
    right = sum(a>t+30 for a,b in windows)
    nearest = min(max(0.,a-t,t-b) for a,b in windows)
    print(' ',label,len(windows),'extent %.6f %.6f' % (lo,hi),
          'before / near / after',left,len(windows)-left-right,right,'closest %.3f' % nearest)
    return -1 if left==len(windows) else 1 if right==len(windows) else 0


def main(root):
    peak = sp.get_cases(root)
    assert len(peak)==109 and [sum(c['date']==d for c in peak) for d in sp.DAYS]==[10,18,48,33]
    full = vm.build(root, verbose=False)
    calls, dates = vm.load(root)
    by_id = {a.row:a for group in calls.values() for a in group}
    for x,y,tag,t,expected in [('078a','078c','078c',16345.6,9),('091a','091b','091a',6431.8,60)]:
        d = dates[tag]
        assert dates[x]==dates[y]
        p, _, fs = vm.sensors(root,tag,d)
        k0, k1 = vm.index(fs,t-2), vm.index(fs,t+2)
        k = k0+int(np.nanargmax(abs(np.diff(p[k0:k1+1]))))
        raw = loadmat(root/'S06'/('sw15_'+tag+'prh10.mat'), variable_names=['p'])['p'].ravel()
        step = abs(p[k+1]-p[k])
        assert step>2 and abs(step-abs(float(raw[k+1])-float(raw[k])))<1e-7
        off, chosen = anchors(calls[x],calls[y])
        assert len(chosen)==expected
        print(d,tag,'listed',t,'sample / s / abs step m',k,'%.2f %.5f' % (k/fs,step))
        print(' ',y,'minus',x,'seconds %.6f' % off)
        codas = [by_id[i if tag==x else j] for _,i,j in chosen]
        assert all(a.tag==tag for a in codas)
        side = classify('offset links',[(a.start,a.end) for a in codas],t)
        for name, rows in [('manual',full),('peak',peak)]:
            windows = []
            for c in rows:
                if c['date']!=d:
                    continue
                a,b = c['pair']
                assert {a,b}=={x,y}
                end = c['t0'] if a==tag else c['t0']+(off if a==x else -off)
                windows.append((end-30,end+10))
            other = classify(name, windows, t)
            print(' ',name,'same side as links',bool(side and side==other))


if __name__=='__main__':
    main(Path(sys.argv[1]))
