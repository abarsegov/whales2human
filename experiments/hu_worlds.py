"""World builder for the transparent HU repeat. No detector imports."""
import numpy as np

EVENTS = [3986,387,479,7094,2510,234,973,659,231,269]
RECS = [49,5,8,20,34,3,7,14,2,5]
FRAC = [.55,.54,.38,.64,.60,.66,.67,.60,.91,.64]
S = [.0,.30,.60,.90]
L = [.0,.05,.15,.30]


def norm(z):
    return (z-z.mean()) / max(z.std(), .0001)


def world(seed, family, arm, level, *, erase_offset=False):
    if erase_offset:
        assert family == "B" and arm == "D" and level == 0
    rng = np.random.default_rng(seed)
    b = int(family == "B")
    out, truth, surrogate = [], [], []
    allocated = denom = retained = 0
    sizes = ((3, 5, 7, 10), (4, 6, 9, 11, 13))[b]
    # Dictionaries are unrelated across worlds. B has a second, local time warp.
    code = [norm(rng.normal(size=n)) for n in sizes]
    mix = S[level]
    for total, nrec, bias in zip(EVENTS, RECS, FRAC):
        recs, labels, shams = [], [], []
        draws = rng.lognormal(0,1.22,nrec)
        counts = 4 + rng.multinomial(total-4*nrec,draws/draws.sum())
        base = np.clip(rng.lognormal(np.log(.168),.33),.085,.30)
        for length in counts:
            na = int(rng.binomial(length, bias))
            nb = length-na
            # The warp is a random function of physical time common to both sources.
            phase = rng.uniform(0,2*np.pi)
            period = rng.uniform(1.1,4.5)
            if b:
                grid = np.arange(0, max(80, 17*length), 3.)
                speed = rng.uniform(.45,1.55,len(grid)-1)
                mapped = np.r_[0., np.cumsum(3*speed)]
            def warp(t):
                if b:
                    assert t[-1] < grid[-1]
                    return np.interp(t,grid,mapped)
                return t+.46*period*(np.sin(t/period+phase)-np.sin(phase))

            def source(n):
                if n==0:
                    return np.empty(0),np.empty(0,dtype=bool)
                starts = np.zeros(n,dtype=bool)
                w = rng.standard_normal(n)
                if arm=="D":
                    i = 0
                    while i < n:
                        u = code[rng.integers(len(code))]
                        end = min(i+len(u),n)
                        if i and i+len(u) <= n:
                            starts[i]=True
                        w[i:end] = (mix*u[:end-i] + np.sqrt(1-mix**2)*w[i:end]
                                    + ((rng.normal(0,.15) * (0 if erase_offset else 1)) if b else 0))
                        i = end
                if arm=="C" and n > 1:
                    if not b:
                        x = np.arange(n)
                        z = sum(np.sin(x*rng.uniform(.11,.62)+rng.uniform(0,6.28)) for _ in range(3))
                    else:
                        noise = rng.normal(size=n+18)
                        z = np.convolve(noise, np.hanning(19), 'valid')
                    w = mix*norm(z) + np.sqrt(1-mix**2)*w
                # Gap at i leads from i to i+1. A pause is equally likely at any index.
                small = np.clip(base*rng.lognormal(0,.18)*np.exp(.73*w),.025,.79)
                pause = rng.random(n)<.153
                wait = np.where(pause, np.clip(rng.lognormal(1.22,.59,n),.85,16), small)
                t = np.r_[0.,np.cumsum(wait[:-1])] + rng.uniform(0,.8)
                return warp(t), starts

            a, ya = source(na)
            x, yx = source(nb)
            sham = x.copy()
            if arm=="L" and len(x)>1:
                # Independent C gets its own pace and gaps through the identical common clock.
                other,_ = source(na)
                delay = (.26,.47)[b]
                spread = (.014,.088)[b]
                eligible = [t[(t>=x[0]) & (t<=x[-1]-delay-3*spread)] for t in (a,other)]
                k = min(int(rng.binomial(nb,L[level])),*(len(t) for t in eligible))
                if k:
                    slots = rng.choice(nb,size=k,replace=False)
                    offset = delay + np.clip(rng.normal(0,spread,k),-3*spread,3*spread)
                    x[slots] = rng.choice(eligible[0],k,replace=False) + offset
                    sham[slots] = rng.choice(eligible[1],k,replace=False) + offset
                    allocated += k
            denom += nb
            ok = rng.random(length) >= (.055,.145)[b]
            flip = rng.random(length) < (.025,.09)[b]
            role = np.arange(length)>=na
            stamp = rng.normal(0,(.0015,.005)[b],length)
            z = np.r_[ya,yx] & ~flip

            def observe(second):
                t = np.round(np.r_[a, second] + stamp,3)
                times, marks = [],[]
                for bit in (0,1):
                    take = np.flatnonzero(ok & ((role ^ flip) == bit))
                    order = take[np.argsort(t[take],kind="stable")]
                    times.append(t[order])
                    marks.append(z[order])
                return tuple(times),tuple(marks)

            stream, mark = observe(x)
            retained += sum(map(len,stream))
            recs.append(stream)
            labels.append(mark)
            if arm=="L":
                shams.append(observe(sham)[0])
        out.append(tuple(recs))
        truth.append(tuple(labels))
        surrogate.append(tuple(shams))
    return tuple(out),tuple(truth),tuple(surrogate), allocated/denom, retained
