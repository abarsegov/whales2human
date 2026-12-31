"""FL104. Rematching after shifting each pressure clock, with a relaxed tag."""
from dataclasses import dataclass
from itertools import combinations
from math import ceil,floor,fsum,inf,isfinite
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offsets import TAGS,boundaries,direct,grid,sources,weight
from qualify import levels,verify_one

BIG = 'sw085a'


@dataclass(frozen=True)
class Mark:
    line: int
    time: float
    role: int


def feasible_core(tr,t):
    # The width is 30 s and the clock moves by at most 1 s. Every integer
    # from ceil(t-29) to floor(t-1) is included for every displacement.
    a,b = ceil((t+1.)-30),floor(t-1.)
    assert a<=b
    if not tr.covered(a,b):
        return False
    values = [tr.at(x) for x in range(a,b+1)]
    return min(values)>=10 and max(values)<=400 and max(values)-min(values)<=2


def marks_and_offsets(tag,tr,raw):
    assert tr.tag not in ('sw15_091a','sw15_078c')
    candidates = []
    for i,r in raw.items():
        if r['Tag']!=tag or not r['Focal'] or float(r['nClicks'])<3:
            continue
        t = float(r['TsTo'])+float(r['Duration'])
        v = float(r['Focal'])
        assert v in (0,1)
        candidates.append(Mark(i,t,int(v)))
    candidates.sort(key=lambda a:(a.time,a.line))
    pool = [r for r in candidates if feasible_core(tr,r.time)]
    times = [r.time for r in pool]
    xs = grid(tr,times)
    for t in times:
        for index in (lambda x:ceil((t+x)-30),lambda x:floor(t+x),
                      lambda x:int((t+x)-30>=tr.on),lambda x:int((t+x)+30>=tr.off)):
            xs.update(boundaries(index))
    xs = sorted(xs)
    nominal = [r for r in candidates if eligible(tr,r.time)]
    assert all(r in pool for r in nominal)
    return pool,xs,nominal


def eligible(tr,t):
    return tr.history(t)=='still' and tr.covered(t,t+30)


def matrix(tr,pool,xs):
    # Offset changes in either the integer history grid or the end indices
    # are included. Faults and missing values use pressure-index coverage.
    n,m = len(pool),len(xs)
    ok = np.zeros((n,m),dtype=bool)
    z,b,r = [np.zeros((n,m)) for j in range(3)]
    for i,row in enumerate(pool):
        ts = row.time+np.asarray(xs)
        ok[i] = np.fromiter((eligible(tr,u) for u in ts.tolist()),dtype=bool,count=m)
        live = ts[ok[i]]
        pre,now,after = [tr.z[np.floor((live+d)*tr.fs).astype(np.int64)] for d in (-30.,0.,30.)]
        z[i,ok[i]] = now
        b[i,ok[i]] = now-pre
        r[i,ok[i]] = after-2*now+pre
    return ok,z,b,r


def gap(a,b):
    return abs(a.time-b.time)>=60


def all_edges(pool,cap):
    return [(i,j) for i,a in enumerate(pool) if a.role==0
            for j,b in enumerate(pool) if b.role==1 and gap(a,b)
            and round(abs(a.time-b.time)*1000)<=cap[2]]


def enumerated(pool,xs,data,k,cap):
    ok,z,b,r = data
    assert k in (1,2)
    edges = []
    for i,j in all_edges(pool,cap):
        dz = np.abs(z[i]-z[j])
        va = np.rint(np.abs(b[i]-b[j])*1e6).astype(np.int64)
        vz = np.rint(dz*1e6).astype(np.int64)
        dt = round(abs(pool[i].time-pool[j].time)*1000)
        good = ok[i]&ok[j]&(dz<=20)&(va<=cap[0])&(vz<=cap[1])
        if good.any():
            edges.append(((i,j),dt,good,va,vz,r[i]-r[j]))
    best,nominal,witness = inf,inf,None
    zero = xs.index(0.)
    total = 0
    for chosen in combinations(edges,k):
        ids = tuple(n for edge in chosen for n in edge[0])
        if k==2 and (chosen[0][1]+chosen[1][1]>cap[2] or
                    not all(gap(pool[i],pool[j]) for i in ids[:2] for j in ids[2:])):
            continue
        mask = chosen[0][2]
        error = chosen[0][5]
        if k==2:
            mask = mask&chosen[1][2]
            if not mask.any():
                continue
            mask &= (chosen[0][3]+chosen[1][3]<=cap[0])&(chosen[0][4]+chosen[1][4]<=cap[1])
            error = (error+chosen[1][5])/2
        if not mask.any():
            continue
        total += 1
        if mask[zero]:
            nominal = min(nominal,float(error[zero]))
        j = int(np.argmin(np.where(mask,error,inf)))
        if error[j]<best:
            best,witness = float(error[j]),(ids,xs[j])
    assert isfinite(best) and isfinite(nominal)
    return best,nominal,witness,total


def relaxation(pool,data,k,reverse=False):
    # Reverse time and the orientation of the recurrence for the second check.
    ok,_,_,r = data
    indices = list(range(len(pool)))
    if reverse:
        indices.reverse()
    n,m = ok.shape
    ends = [next((h for h in range(j+1,n) if gap(pool[indices[h]],pool[i])),n)
            for j,i in enumerate(indices)]
    answer = np.empty(m)
    for start in range(0,m,192):
        stop = min(m,start+192)
        dp = np.full((n+1,k+1,k+1,stop-start),np.inf)
        dp[n,0,0] = 0.
        for j in range(n-1,-1,-1):
            i = indices[j]
            role = pool[i].role
            cost = np.where(ok[i,start:stop],(1-2*role)*r[i,start:stop],np.inf)
            dp[j] = dp[j+1]
            if role:
                keep,take = dp[j,:,1:],dp[ends[j],:,:-1]
            else:
                keep,take = dp[j,1:,:],dp[ends[j],:-1,:]
            np.minimum(keep,take+cost,out=keep)
        answer[start:stop] = dp[0,k,k]/k
    return answer


def check_small():
    pool = [Mark(i,t,i%2) for i,t in enumerate((0,14,60,90,120,139,166,211,240,285))]
    ok = np.ones((10,3),dtype=bool)
    ok[3:6,1] = False
    ok[::2,2] = False
    r = np.arange(30).reshape(10,3)%7
    data = ok,None,None,r
    choices = [ids for ids in combinations(range(10),4)
               if sum(pool[i].role for i in ids)==2 and
               all(gap(pool[i],pool[j]) for i,j in combinations(ids,2))]
    truth = [min((sum((1-2*pool[i].role)*r[i,j] for i in ids)/2
                  for ids in choices if all(ok[i,j] for i in ids)),default=inf)
             for j in range(3)]
    assert np.array_equal(truth,relaxation(pool,data,2))
    assert np.array_equal(truth,relaxation(pool,data,2,True))


def forward(pool,data,k):
    # Value of a prefix, adding the most recent event to a compatible prefix.
    ok,_,_,r = data
    n,m = ok.shape
    before = [sum(prev.time<=x.time and x.time-prev.time>=60 for prev in pool) for x in pool]
    # Only the previous count level is needed at each stage.
    prev = {0:np.zeros((n+1,m))}
    for level in range(1,2*k+1):
        stage = {}
        for a in range(max(0,level-k),min(k,level)+1):
            v = np.full((n+1,m),np.inf)
            for i,mark in enumerate(pool):
                base = prev.get(a-(1-mark.role))
                if base is not None:
                    v[i+1] = np.where(ok[i],base[before[i]]+(1-2*mark.role)*r[i],np.inf)
            np.minimum.accumulate(v,axis=0,out=v)
            stage[a] = v
        prev = stage
    return prev[k][-1]/k


def fixed_big(tr,pool,xs,selected,cap):
    bytime = {r.time:i for i,r in enumerate(pool)}
    assert len(bytime)==len(pool)
    ids = tuple(bytime[t] for t in selected)
    valid = []
    for s in xs:
        ok,cost,_ = levels(tr,selected,s)
        if ok and all(v<=u for v,u in zip(cost,cap)):
            valid.append((direct(tr,selected,s)[0],s))
    best,s = min(valid)
    return best,(ids,s)


def check_witness(tr,pool,witness,cap,expected):
    ids,s = witness
    assert all(pool[j].role==i%2 for i,j in enumerate(ids))
    times = [pool[i].time for i in ids]
    eligible_all,actual,_ = levels(tr,times,s)
    certified,other,metrics = verify_one(tr,times,s)
    assert eligible_all and certified and actual==tuple(other)
    assert all(a<=b for a,b in zip(actual,cap))
    assert abs(metrics[0]-expected)<1e-10
    print('witness',repr(s),'source lines',*(str(pool[i].line)+'/'+str(pool[j].line)
                                               for i,j in zip(ids[::2],ids[1::2])))
    return metrics[0]


def run(args):
    check_small()
    _,tracks,raw,schedules,_ = sources(*args)
    lines = Path(args[0]).read_text(encoding='utf-8').splitlines()
    lo,hi = {},{}
    for tag in TAGS:
        tr = tracks[tag]
        origins = schedules['parent'][tag]
        k = len(origins)//2
        cap = levels(tr,origins,0.)[1]
        pool,xs,nom = marks_and_offsets(tag,tr,raw)
        ref = next(l.split() for l in lines if l.startswith('20') and l.split()[1]==tag)
        size = [sum(a.role==j for a in nom) for j in range(2)]
        assert size==list(map(int,ref[3:5])),(tag,size)
        data = matrix(tr,pool,xs)
        assert [r for i,r in enumerate(pool) if data[0][i,xs.index(0.)]]==nom
        target = next(float(l.split()[3]) for l in lines if l.startswith('witness guard-Rmin '+tag+' '))
        print(tag,'core',len(pool),'probes',len(xs),'nominal',*size)
        if tag!=BIG:
            best,nominal,witness,count = enumerated(pool,xs,data,k,cap)
            assert abs(nominal-target)<.000002,(tag,nominal,target)
            print('feasible schedules',count,'nominal %+.8f best %+.8f'%(nominal,best))
            lo[tag] = best
        else:
            relaxed = relaxation(pool,data,k)
            assert np.allclose(relaxed,forward(pool,data,k),rtol=0,atol=1e-10)
            best,witness = fixed_big(tr,pool,xs,schedules['guard-Rmin'][tag],cap)
            lo[tag] = float(relaxed.min())
            assert lo[tag]<=best+1e-10
            print('relaxed lower %+.8f feasible upper %+.8f'%(lo[tag],best))
        hi[tag] = check_witness(tr,pool,witness,cap,best)
    for tags in (TAGS,[t for t in TAGS if t!='sw061b']):
        w = weight(tags)
        lower,upper = [fsum(q[t]*w[t] for t in tags) for q in (lo,hi)]
        print('tags',len(tags),'minimum bracket %+.8f to %+.8f'%(lower,upper),
              'reversal' if upper<=0 else 'positive' if lower>0 else 'unresolved')
    print('nominal pools, smaller nominal minima, forward recursion and feasible witnesses verified')


if __name__=='__main__':
    run(sys.argv[1:])
