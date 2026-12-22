"""RH-08. Average smooth timing evidence across every pulse and sensor."""
from itertools import permutations
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

sys.path.insert(0,str(Path(__file__).resolve().parent))
import canyon_injection as inj
import canyon_pair as p

NEW = [(-6.,16,-.031),(-2.75,-15,.065),(1.25,28,-.064),(4.25,-27,.032)]
SETS = [[p.offsets(order) for order in permutations(g)] for g in p.GAPS]


def smooth(power):
    return 10*np.log10(gaussian_filter1d(power,.00075*p.GRID,axis=0))


def ideal():
    scores = []
    for variants in SETS:
        series = np.ones(700)
        series[20+variants[0]] = 10**1.5
        level = smooth(series)
        scores.append(np.array([level[20+times].mean() for times in variants]))
    order = np.add.outer(*scores)/2
    ties = int((order>=order[0,0]).sum())
    print('ideal order rank including ties',ties,'/36')
    return ties==1


def imposed(x,bg,db,trial,reverse):
    lag,slope,change = trial
    starts = np.rint(p.GRID*np.array([p.T0+lag,p.T0+lag+p.SEP+change])).astype(int)
    y = x.copy()
    w = inj.pulse()
    times = [p.offsets(p.GAPS[0][::-1]) if reverse else SETS[0][0], SETS[1][0]]
    for start, offsets in zip(starts,times):
        for k in start+offsets:
            for c,m in enumerate(p.MULT):
                sample = p.STEP*(k+m*slope)
                second = sample//p.RATE
                left,right = [(j*p.RATE+p.STEP-1)//p.STEP for j in (second,second+1)]
                power = np.median(bg[left:right,c])*10**(db/10)
                index = sample-len(w)//2
                y[index:index+len(w),c] += np.sqrt(power)*w
    if not reverse:
        ref, _, _ = inj.inject(x,bg,db,trial)
        assert np.array_equal(y,ref)
    return y, np.r_[starts,slope]


def group(trace,start,n,offsets):
    return sum(trace[start+k:start+k+n] for k in offsets)/4


def score(x,band):
    w = smooth(10**(p.envelope(x,band)/10))
    rng = np.random.default_rng(706)
    sep = p.SEP+rng.choice([-1,1],199)*rng.uniform(1,40,199)
    delta = np.rint(np.r_[p.SEP,sep]*p.GRID).astype(int)
    lo = int(np.ceil((p.T0-10)*p.GRID))
    n = int(np.floor((p.T0+10)*p.GRID))-lo+1
    h, shift = p.HALF, delta[0]
    begin, end = lo+min(delta)-h, lo+n+max(delta)+h
    assert begin > 140 and end+max(SETS[1][0])+140 < len(w)
    orders = np.full((6,6),-np.inf)
    displaced = np.full(len(delta),-np.inf)
    profile = np.full(n,-np.inf)
    best = -np.inf
    for slope in p.SLOPES:
        trace = sum(np.roll(w[:,c],-int(m*slope)) for c,m in enumerate(p.MULT))/4
        first = [group(trace,lo,n,off) for off in SETS[0]]
        wide = group(trace,begin,end-begin,SETS[1][0])
        maxima = maximum_filter1d(wide,2*h+1)
        j = lo+shift-begin
        second = [maxima[j:j+n]]
        for off in SETS[1][1:]:
            v = group(trace,lo+shift-h,n+2*h,off)
            second.append(maximum_filter1d(v,2*h+1)[h:h+n])
        for a,u in enumerate(first):
            for b,v in enumerate(second):
                orders[a,b] = max(orders[a,b],(u+v).max()/2)
        for k,j in enumerate(lo+delta-begin):
            displaced[k] = max(displaced[k],(first[0]+maxima[j:j+n]).max()/2)
        values = (first[0]+second[0])/2
        np.maximum(profile,values,out=profile)
        k = int(values.argmax())
        if values[k]>best:
            best = values[k]
            start = lo+k
            lower = start+shift-h
            win = wide[lower-begin:lower-begin+2*h+1]
            position = np.array([start,lower+int(win.argmax()),slope])
    assert best==profile.max()==orders[0,0]==displaced[0]
    a,b,s = position
    levels = np.array([np.mean([w[i+m*s,c] for i in t+off[0]
                                for c,m in enumerate(p.MULT)])
                       for t,off in zip([a,b],SETS)])
    assert abs(levels.mean()-best)<1e-8
    lead = best-profile[abs(np.arange(lo,lo+n)-a)>p.GRID].max()
    tied = int((orders>=best).sum())
    rivals = int((displaced[1:]>=best).sum())
    passed = min(levels)>0 and tied==1 and rivals<=9 and lead>=1
    print(band[0], '%.4f %.4f %.4f' % (best,*levels),
          '%+.5f %+.5f' % (a/p.GRID-p.T0,b/p.GRID-p.T0-p.SEP),
          s, tied, rivals,'%.4f' % lead,bool(passed))
    return position, bool(passed)


def close(a,b):
    return np.all(abs(a-b) <= [.005*p.GRID,.005*p.GRID,3])


def screen(x,truth=None):
    results = [score(x,band) for band in inj.BANDS]
    agree = close(results[0][0],results[1][0])
    accepted = agree and all(ok for _,ok in results)
    hit = truth is not None and all(close(pos,truth) for pos,_ in results)
    print('both bands agree / accepted / planted location',bool(agree),bool(accepted),
          bool(hit) if truth is not None else '-')
    return bool(accepted),bool(hit)


def main(path):
    if not __debug__:
        raise ValueError('assertions required')
    x = p.load(path)
    bg = inj.smoothed(x)[::p.STEP]
    calibrated = ideal()
    print('Hz, mean dB, group 1 and 2 dB, lags s, slope steps, order rank, displaced >=, lead dB, pass')
    for db in (15,8):
        checks = []
        for trial in NEW:
            print('control',db,trial)
            y, at = imposed(x,bg,db,trial,False)
            checks.append(screen(y,at))
        good = sum(ok and hit for ok,hit in checks)
        print(db,'dB accepted and located',good,'/ 4')
        if db==15:
            calibrated &= good>=3
    for trial in NEW[::3]:
        print('reversed 15',trial)
        y, at = imposed(x,bg,15,trial,True)
        passed,_ = screen(y,at)
        calibrated &= not passed
    print('calibration',calibrated)
    print('natural')
    detected,_ = screen(x)
    print('natural timing lead after calibration',calibrated and detected)


if __name__=='__main__':
    main(Path(sys.argv[1]))
