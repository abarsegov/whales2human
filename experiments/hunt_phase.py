"""OS-01. Decompose joint-gap overlap into local margins and remaining timing."""
from collections import defaultdict
from hashlib import sha1
from pathlib import Path
import math
import sys

import numpy as np

PINS = {
    "one-sonar/score.py": "ac55d5989f0fa9272210cdf4ce5ac85322dc913f",
    "companion-stop/companion_stop.py": "481807e1bfea3e655ab7f81faf58f4df73fbb7ff",
    "hunt-together/hunt_together.py": "ed4142f9e6777fb1cbee377d98793c04e2d3ec51"
}


def source(root):
    for name,pin in PINS.items():
        data = (root/name).read_bytes().replace(b'\r\n',b'\n')
        assert sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==pin,name
    sys.path.insert(0,str((root/'one-sonar').resolve()))
    import score as m
    for (name,_),mod in zip(PINS.items(),[m,m.cs,m.ht]):
        assert Path(mod.__file__).resolve()==(root/name).resolve()
    return m


def bins(gaps,clear,width=60,back=True,verify=False):
    x,y = gaps
    n = len(clear)
    phase = (n-1-np.arange(n)) if back else np.arange(n)
    index = (phase//width)[clear]
    def totals(v):
        return np.bincount(index,weights=v[clear].astype(float))
    N = np.bincount(index)
    A,B = totals(x),totals(y)
    E = A*B/np.maximum(N,1)
    O = totals(x & y)
    assert O.sum()==np.count_nonzero(x[clear]&y[clear])
    if verify:
        assert back and width==60
        direct = 0
        for end in range(n,0,-width):
            zone = slice(max(end-width,0),end)
            a,b = [u[zone][clear[zone]] for u in gaps]
            if len(a):
                all_rotations = [np.count_nonzero(a & np.roll(b,j)) for j in range(len(a))]
                assert sum(all_rotations)==int(a.sum()*b.sum())
                direct += sum(all_rotations)/len(a)
        assert abs(direct-E.sum())<1e-8
    return float(E.sum()),float((O[:5]-E[:5]).sum())


def build(m,wins):
    # Rows: observed, shifted expectation, local expectation, alternatives,
    # excess in the final five minutes, total clear seconds, stretch count.
    groups = defaultdict(lambda:np.zeros(9))
    original = m.Test(wins)
    for j,w in enumerate(wins):
        date,pair,gaps,valid = w
        x,y = gaps
        seen = int((x & y & valid).sum())
        assert abs(seen-original.seen[j])<1e-6
        for k in [-300,-60,60,300]:
            clear = valid & np.roll(valid,k)
            overlap = (clear & x & np.roll(y,k)).sum()
            value = overlap*valid.sum()/max(1,clear.sum())
            assert abs(value-original.slides[j][k])<1e-5
        expected,tail = bins(gaps,valid,verify=True)
        front = bins(gaps,valid,back=False)[0]
        longer = bins(gaps,valid,120)[0]
        whole = bins(gaps,valid,len(valid))[0]
        groups[date] += np.array([seen,original.mean[j],expected,front,longer,
                                  whole,tail,valid.sum(),1])
    return groups


def scores(by,dates):
    data = np.stack([by[d] for d in dates])
    logs = np.log((data[:,0,None]+60)/(data[:,1:6]+60)).mean(axis=0)
    return logs,data.sum(axis=0)


def show(name,by,dates):
    logs,totals = scores(by,dates)
    seen,old,local,front,longer,whole,tail,seconds,n = totals
    print(name,'dates',len(dates),'stretches',int(n),'seconds',int(seconds),
          'overlap %d roll %.3f local %.3f' % (seen,old,local))
    print('ratios roll end60 start60 end120 whole',' '.join('%.6f' % x for x in np.exp(logs)))
    print('seconds roll excess %.3f = changed expectation %.3f + residual %.3f' %
          (seen-old,local-old,seen-local),'earlier %.3f final300 %.3f' % (seen-local-tail,tail))
    if logs[0]>0:
        print('residual log fractions',' '.join('%.6f' % x for x in logs[1:]/logs[0]))
    return logs


def main(root,file):
    if not __debug__:
        raise ValueError('assertions required')
    m = source(root)
    clicks = m.cs.read(str(file))
    near,far = m.windows(clicks,m.ht.NEAR),m.windows(clicks,m.ht.FAR)
    by = build(m,near)
    dates = sorted(by)
    assert (len(near),len({w[1] for w in near}),len(by))==(86,14,9)
    L,D = scores(by,dates)
    assert D[0]==3711 and round(D[1])==3258 and round(math.exp(L[0]),2)==1.09 and L[0]>0
    print('original checks and exhaustive within-bin rotations passed')
    mainlogs = show('near',by,dates)
    print('attenuation by at least half',bool(mainlogs[1]<=.5*mainlogs[0]))
    show('buzz lists',by,sorted(m.BUZZES))
    show('other six',by,sorted(set(dates)-set(m.BUZZES)))
    for date in dates:
        show(date,by,[date])
    for date in dates:
        log,_ = scores(by,[d for d in dates if d!=date])
        print('omit',date,'roll %.6f local %.6f' % tuple(np.exp(log[:2])),
              'log fraction',('%.6f' % (log[1]/log[0]) if log[0]>0 else 'n/a'))
    control = build(m,far)
    show('far',control,sorted(control))
    for date in sorted(control):
        show(date,control,[date])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
