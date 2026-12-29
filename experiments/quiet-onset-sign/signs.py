"""Count both signs of T-2038 on paired M- draws. T-5027 tables and state."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha1
from itertools import accumulate
from multiprocessing import Pool
from pathlib import Path
import random
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT/"tools"
SHARED = ROOT/"experiments"/"onset-shared-state"
for p,b in [(TOOLS/"onset_bench.py","5759d006f7ec1ef0ff08746e9f6aaf3d4781cc04"),
            (SHARED/"state.py","d707a5a9cebac692a129a275e162b5f2c66e9dba")]:
    raw = p.read_bytes().replace(b"\r\n",b"\n")
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==b
sys.path[:0] = [str(TOOLS),str(SHARED)]
import onset_bench as ob
import state

assert (ob.SPAN,ob.SETS,ob.REPS,ob.BIN,ob.EDGE,ob.MINUTE)==(13,200,1000,5,60,12)
PAIRED = (0.,.05,.10)


def strength():
    study = state.own("test")
    m,low,high,n = state.ranged(state.excess_rows(study,ob.MINUTE))
    beta = state.fitted(study,"minute",low)
    print("observed, lower and upper pp %.6f %.6f %.6f weeks %d M- strength %.10f"%(100*m,100*low,100*high,n,beta))
    assert (round(100*low,2),round(beta,3),n)==(-.94,-.596,54)
    return beta


@lru_cache(None)
def draws(n):
    return np.asarray(ob.draws(n),dtype=np.int64)


def changed(u,rng):
    # Independently mark the bins suppressed in each arm. A bin silenced
    # by overlapping beginnings is counted only once per listener.
    initial = u.table.change
    n = len(u.steps[0])
    removed = [set(),set()]
    for f in u.marks.floor:
        for k,seq in enumerate(u.steps):
            x = rng.random()
            if x<.10:
                active = [(k,j) for j in range(f,min(f+13,n)) if seq[j]>=2]
                removed[1].update(active)
                if x<.05:
                    removed[0].update(active)
    assert removed[0] <= removed[1]
    vals = [initial]
    for gone in removed:
        if not gone:
            vals.append(initial)
            continue
        delta = [0]*(n+2)
        for _,j in gone:
            # At boundary i, j belongs to the following 12 or preceding 12.
            delta[max(0,j-11)] -= 1
            delta[j+1] += 2
            delta[min(n+1,j+13)] -= 1
        vals.append([a+b if 12<=i<=n-12 else a
                     for i,(a,b) in enumerate(zip(initial,accumulate(delta)))])
    return vals


def quick(seed,beta):
    rng = random.Random(seed)
    paired = seed>=10000
    study = ob.make_study(ob.records_of("test"),rng,"redrawn",state=("minute",beta))
    size = 3 if paired else 1
    weekly = defaultdict(lambda:[0]*size)
    widths, tables = [],[]
    for u in study.units:
        if not u.marks.at:
            continue
        vals = changed(u,rng) if paired else [u.table.change]
        added = weekly[u.week]
        for i in u.marks.at:
            for h,v in enumerate(vals):
                added[h] += v[i]
            widths.append(u.seconds-120)
            tables.append(vals)
    num = np.array([weekly[w] for w in sorted(weekly)],dtype=np.int64)
    signs = np.sign(num.sum(axis=0)).astype(int)
    scores = draws(len(num)) @ num
    take = np.minimum((scores<=0).sum(axis=0),(scores>=0).sum(axis=0))<=25
    result = ["-"]*size
    if take.any():
        n = len(widths)
        # Same order as Random.uniform(60,seconds-60), shared by all arms.
        uniform = np.fromiter((rng.random() for _ in range(n*200)),dtype=float,count=200*n)
        times = np.rint((60+uniform.reshape(200,n)*np.array(widths))/5).astype(int)
        for h in np.flatnonzero(take):
            lens = [len(t[h]) for t in tables]
            offset = np.cumsum([0]+lens[:-1])
            flat = np.concatenate([t[h] for t in tables])
            assert (times>=12).all() and (times<=np.array(lens)-13).all()
            ref = flat[times+offset].sum(axis=1)
            obs = num[:,h].sum()
            if min(sum(ref<=obs),sum(ref>=obs))<=5:
                result[h] = {-1:"D",1:"R",0:"Z"}[signs[h]]
    return tuple(result),tuple(num.sum(axis=0))


def check(seed,beta):
    flags,nums = quick(seed,beta)
    for h,share in enumerate(PAIRED if seed>=10000 else (0.,)):
        rng = random.Random(seed)
        st = ob.make_study(ob.records_of("test"),rng,"redrawn",state=("minute",beta))
        if seed>=10000:
            ob.plant(st,"silence",rng,share)
        res = ob.compare(st,rng)
        observed = res["score A"]
        assert round(observed*res["cases A"]*12)==nums[h]
        flag = ("D" if observed<0 else "R" if observed>0 else "Z") if res["rule B"] else "-"
        assert flags[h]==flag


def part(job):
    beta,start = job
    return Counter(quick(i,beta)[0] for i in range(start,start+50))


def main(workers):
    beta = strength()
    for seed in (0,1,10000,10001):
        check(seed,beta)
    print("Original scorer matched on eight fixed arm checks")
    if not workers:
        return
    with Pool(workers) as pool:
        batches = pool.map(part,[(beta,i) for i in [*range(0,2000,50),*range(10000,15000,50)]],chunksize=1)
    first,rest = sum(batches[:40],Counter()),sum(batches[40:],Counter())
    assert (first.total(),rest.total())==(2000,5000)
    def show(name,counts,k):
        c = Counter()
        for row,wt in counts.items():
            c[row[k]] += wt
        print(name,"n",c.total(),"drop",c["D"],"rise",c["R"],"zero",c["Z"],
              "no flag",c["-"],"any",c.total()-c["-"])
        return c
    null = show("original null",first,0)
    a,b,c = [show("paired "+str(s),rest,h) for h,s in enumerate(PAIRED)]
    assert (2000-null["-"],5000-b["-"],5000-c["-"])==(251,435,2691)
    for i in (1,2):
        print("paired null to",PAIRED[i],"columns drop / none / rise / flagged zero")
        for x in "D-RZ":
            print(x,*(sum(n for row,n in rest.items() if row[0]==x and row[i]==y)
                      for y in "D-RZ"))
    print("any flag falls, rises decline and drops do not decline at 5%",
          a["-"]<b["-"] and a["R"]>b["R"] and a["D"]<=b["D"])


if __name__=="__main__":
    main(int(sys.argv[1]) if len(sys.argv)>1 else 4)
