"""AR-01. python -IB aeon_ranges.py. Uses no field data or output scores."""
from fractions import Fraction as F
import numpy as np

LAYOUTS = {
    'written':[(.3,3),(1,10),(5,20)],
    'far-only-change':[(.3,3),(1,10),(10,20)],
    'disjoint':[(.3,3),(3,10),(10,20)],
}
MIX = {'1.0':(10,57,33),'1.5':(3,43,54)}
FILES = 1000000


def probabilities(intervals,weights,r):
    near = both = one = F(0)
    for (left,right),weight in zip(intervals,weights,strict=True):
        lo,hi = F(str(left)),F(str(right))
        p = min(1,max(0,(r-lo)/(hi-lo)))
        mass = F(weight,100)
        near += mass*p
        both += mass*p*p
        one += mass*2*p*(1-p)
    assert both+one/2==near and one+both<=1
    assert max(0,2*near-1)<=both<=near
    return near,both,one


def sample(rng,intervals,weights):
    cumulative = np.cumsum(weights)
    assert cumulative[-1]==100
    row = np.searchsorted(cumulative,rng.integers(0,100,FILES),side='right')
    lower,upper = np.array(intervals)[row].T
    return rng.uniform(lower,upper,(2,FILES))


def detour_check(rng):
    # Worst path is diametrically opposite. Upper bound is 2 times
    # the radius of the receiver whale, irrespective of the caller.
    speed = 1494
    upper = 2*10000/speed
    assert upper<14
    ra = rng.uniform(.3,20,FILES)*1000
    rb = rng.uniform(.3,10,FILES)*1000
    cosine = np.cos(rng.uniform(-np.pi,np.pi,FILES))
    distance = np.sqrt(ra*ra+rb*rb-2*ra*rb*cosine)
    lag = (distance+rb-ra)/speed
    assert np.min(lag)>=-1.e-10 and np.max(lag-2*rb/speed)<=1.e-10
    # Farther B can still give zero detour on the same ray inside A.
    assert (abs(20000-15000)+15000-20000)/speed==0
    assert (20000+15000+15000-20000)/speed>14
    print('detour upper when B <= 10 km',round(upper,6),'s')


def main():
    rng = np.random.default_rng(186301)
    err = 0.
    large = True
    print('speed scenario km fitted one_whale both just_one difference_pp exact_marginal')
    for speed,weights in MIX.items():
        for scenario,ranges in LAYOUTS.items():
            draws = sample(rng,ranges,weights)
            for threshold,n in ((3,1),(10,2)):
                target = F(sum(weights[:n]),100)
                marginal,both,one = probabilities(ranges,weights,threshold)
                a,b = draws<=threshold
                simulated = np.array([a.mean(),(a&b).mean(),(a^b).mean()])
                exact = np.array([float(v) for v in (marginal,both,one)])
                err = max(err,float(np.max(abs(simulated-exact))))
                print(speed,scenario,threshold,*(f'{float(v):.6f}' for v in
                      (target,marginal,both,one,100*(marginal-target))),str(marginal))
                if scenario=='written':
                    print('bounds from stated single-track share',speed,threshold,
                          float(max(0,2*target-1)),float(target))
                    if threshold==10:
                        large &= marginal-target>=F(5,100)
                if scenario=='disjoint':
                    assert marginal==both==target and one==0
    print('check maximum simulation error',round(err,8))
    assert err<=.002
    detour_check(rng)
    print('decision at least five percentage points at both speeds',large)


if __name__=='__main__':
    main()
