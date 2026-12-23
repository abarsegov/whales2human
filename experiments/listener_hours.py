"""LP-02. python -IB listener_hours.py PATH_TO_AMENDED_LISTENER_PLAN_DIRECTORY"""
from datetime import date
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from listener_ranks import read

BUDGETS = {20:255,24:310,45:580}
N = 100000
MINUTES = 1200*60


def table(root):
    rows = []
    for line in read(root,'plan.md'):
        if not line.startswith('| 20'):
            continue
        parts = [v.strip() for v in line.strip('|').split('|')]
        if len(parts)!=7 or len(parts[0])!=10:
            continue
        d,tag,on,off,heard,own,moments = parts
        rows.append((date.fromisoformat(d),int(off)-int(on),int(moments)>=90,int(heard)>=90))
    assert len(rows)==13 and sum(r[2] for r in rows)==7 and rows==sorted(rows)
    print('check moments eligible yes/no by heard count >=90 yes/no',
          [[sum((m,h)==(a,b) for _,_,m,h in rows) for b in (True,False)]
           for a in (True,False)])
    blocks = []
    previous = None
    for d,sec,ok,_ in rows:
        if previous is None or (d-previous).days>3:
            blocks.append((sec,ok))
        else:
            duration,already = blocks.pop()
            blocks.append((duration+sec,already or ok))
        previous = d
    assert len(blocks)==10
    return [(s,m) for _,s,m,_ in rows],blocks


def renewal(units,up):
    mins = [(sec+59*up)//60 for sec,_ in units]
    failures = [x for x,(_,ok) in zip(mins,units) if not ok]
    assert min(mins)>0
    one = np.zeros(MINUTES+1)
    for x,(_,ok) in zip(mins,units):
        if ok:
            one[x] += 1/len(units)
    # A first success at t is immediate or follows a failed first draw.
    for t in range(1,len(one)):
        one[t] += sum(one[t-x] for x in failures if x<=t)/len(units)
    assert abs(one.sum()-1)<1e-10
    mu = sum(mins)/(len(mins)-len(failures))
    assert abs(np.dot(one,np.arange(len(one)))-mu)<1e-7
    # Each additional success restarts the process. Keep all minutes
    # through the requested horizon without wrapping mass from the tail.
    length = 1<<(2*len(one)-1).bit_length()
    factor = np.fft.rfft(one,n=length)
    dist = one.copy()
    result = {}
    for n in range(2,max(BUDGETS)+1):
        dist = np.fft.irfft(factor*np.fft.rfft(dist,n=length),n=length)[:len(one)]
        if n in BUDGETS:
            cdf = np.cumsum(dist)
            assert cdf[-1]>.80 and (np.diff(cdf)>=-1e-14).all()
            result[n] = float(cdf[BUDGETS[n]*60]),int(np.argmax(cdf>=.80))/60
    return result


def simulate(units,rng):
    duration,hits = np.asarray(units,dtype=int).T
    done = np.zeros(N,int)
    elapsed = np.zeros(N,int)
    waiting = np.arange(N)
    out = {}
    for n in range(1,max(BUDGETS)+1):
        while len(waiting):
            ids = rng.integers(0,len(units),len(waiting))
            elapsed[waiting] += duration[ids]
            done[waiting] += hits[ids]
            waiting = waiting[done[waiting]<n]
        assert (done==n).all()
        if n in BUDGETS:
            out[n] = (elapsed/3600).copy()
        waiting = np.arange(N)
    return out


def main(root):
    dates,groups = table(root)
    rng = np.random.default_rng(181602)
    for label,units in [('date',dates),('encounter',groups)]:
        hours = sum(s for s,_ in units)/3600
        qualified = sum(m for _,m in units)
        print('units',label,len(units),'qualified',qualified,'total hours',round(hours,5))
        lo,hi = renewal(units,False),renewal(units,True)
        sims = simulate(units,rng)
        for n,budget in BUDGETS.items():
            prob = np.mean(sims[n]<=budget)
            p_low,p_high = hi[n][0],lo[n][0]
            t0,t1 = lo[n][1],hi[n][1]
            assert p_low-.01<=prob<=p_high+.01 and p_low<=p_high+1e-12 and t0<=t1
            status = 'yes' if p_low>=.8 else 'no' if p_high<.8 else 'unresolved'
            print('quota',label,n,'budget',budget,'mean',round(hours*n/qualified,3),
                  'p bounds',round(p_low,6),round(p_high,6),'p80 hours',round(t0,3),round(t1,3),
                  'MC p, mean, p80',round(prob,6),round(np.mean(sims[n]),3),
                  round(np.quantile(sims[n],.8),3),'decision',status)
            if label=='date':
                means = [(hours-s/3600)*n/(qualified-m) for s,m in units]
                print('omit one',n,round(min(means),3),round(max(means),3))


if __name__=='__main__':
    main(Path(sys.argv[1]))
