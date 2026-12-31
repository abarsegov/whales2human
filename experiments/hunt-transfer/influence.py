"""FL133. Attribute the gain to shared or substituted minutes, without refitting."""
from math import fsum, isclose, nan
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import stream


def independent_gain(rows):
    return fsum(r.error**2-(r.error-2)**2 for r in rows)


def stress(rows):
    gains = sorted((r.gain for r in rows), reverse=True)
    n = len(rows)
    total = fsum(gains)
    assert isclose(total, independent_gain(rows), abs_tol=1e-7)
    delete = next((j for j in range(n) if fsum(gains[j:])<=0),None)
    lo = min((independent_gain(rows[:j]+rows[j+1:])/(n-1) for j in range(n))
             if n>1 else [nan])
    if n>1:
        assert abs(lo-(total-gains[0])/(n-1))<1e-7
        assert (delete in (0,1))==(lo<=0)
    return delete,lo


def absolute(r):
    by_distance = abs(r.error)-abs(r.error-2)
    assert abs(by_distance-max(-2,min(2,2*r.error-2)))<1e-9
    assert (by_distance>0)==(r.error>1)
    return by_distance


def details(who,kind,rows):
    n = len(rows)
    if not rows:
        print(who,kind,'empty')
        return
    drop,mincase = stress(rows)
    errors = [absolute(r) for r in rows]
    win,tie = sum(z>0 for z in errors),sum(z==0 for z in errors)
    mse = independent_gain(rows)/n
    mae = mean(errors)
    assert abs(mae-mean(abs(r.error) for r in rows)+mean(abs(r.error-2) for r in rows))<1e-8
    omissions = [[r for r in rows if r.h!=h] for h in sorted({r.h for r in rows})]
    def limits(f):
        reduced = [mean(f(r) for r in sample) for sample in omissions if sample]
        return (min(reduced),max(reduced)) if reduced else (nan,nan)
    low,high = limits(lambda r:r.gain)
    a,b = limits(absolute)
    c,d = limits(lambda r:absolute(r)>0)
    print(who,kind,n,win,tie,n-win-tie,drop,
          *('%.6f'%z for z in (mse,mincase,low,high,mae,a,b,c,d)),
          'majority+MAE',2*win>n and mae>0)


def main(path):
    panel = stream.reconstruct(path)
    stream.verify(panel)
    print('n win tie loss fewest deletions MSE minCase historyLo historyHi',
          'MAE historyLo historyHi winFracLo winFracHi')
    print('parts nShared nNew sumShared sumNew newFraction signed, zeroNewGain per certified case')
    for who,item in panel.items():
        original = item['source'][1]
        cert = item['cert'][2]
        same = [r for k,r in cert.items() if k in original]
        new = [r for k,r in cert.items() if k not in original]
        assert all(original[r.key]==r for r in same)
        details(who,'all',list(cert.values()))
        details(who,'same',same)
        a,b = independent_gain(same),independent_gain(new)
        assert abs((a+b)/len(cert)-stream.losses(cert)[2])<1e-7
        print('parts',who,len(same),len(new),
              *('%.6f'%z for z in (a,b,b/(a+b) if a+b else nan,a/len(cert))))


if __name__=='__main__':
    main(Path(sys.argv[1]))
