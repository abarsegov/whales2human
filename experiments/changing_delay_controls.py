"""MS-01. Diagnose the moving-copy plant using first-half ties."""
from collections import Counter,defaultdict
from hashlib import sha1
from pathlib import Path
from statistics import mean
import sys

import numpy as np

PIN = 'd0595f7108a5bdd3f5140f19cb389cc060d1c555'
S = 100_000
UNIT = S*1000
TOL = UNIT//100
STEP = UNIT//200
LO,HI = 2*UNIT,28*UNIT
PLANTED = (6,35000)


def source(root):
    path = root/'moving-search-copy'/'score.py'
    data = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==PIN
    sys.path.insert(0,str(path.resolve().parent))
    import score
    assert Path(score.__file__).resolve()==path.resolve()
    return score


def ordered(x,y):
    i = j = hits = error = 0
    while i<len(x) and j<len(y):
        d = int(x[i])-int(y[j])
        if d < -TOL:
            i += 1
        elif d > TOL:
            j += 1
        else:
            hits += 1
            error += abs(d)
            i += 1
            j += 1
    return hits,error


def rank(p):
    slope,offset = p
    return abs(slope),abs(offset),slope,offset


def assess(x,y,p):
    slope,offset = p
    z = (1000+slope)*x-15*S*slope+1000*offset
    return ordered(z[(z>=LO)&(z<HI)],y)


def bound(x,y):
    # Ignoring conflicts upper-bounds an ordered one-to-one matching.
    v = np.arange(-10,11,dtype=np.int64)[:,None,None]
    unshifted = x*1000+v*(x-15*S)
    low = np.maximum(LO,y[:,None]-TOL)-unshifted
    high = np.minimum(HI-1,y[:,None]+TOL)-unshifted
    lo = np.maximum(0,200+(low+STEP-1)//STEP)
    hi = np.minimum(400,200+high//STEP)
    ok = lo<=hi
    offset = np.broadcast_to(np.arange(21)[:,None,None]*402,lo.shape)
    inc = np.bincount((lo+offset)[ok],minlength=21*402)
    dec = np.bincount((hi+1+offset)[ok],minlength=21*402)
    return np.cumsum((inc-dec).reshape(21,402),axis=1)[:,:401]


def select(x,y,scores):
    peak = int(scores.max())
    if peak==0:
        return (0,0),(0,0),0
    winners = []
    best = -1
    while peak>=best and peak>=0:
        for row,col in zip(*np.nonzero(scores==peak)):
            p = (int(row)-10,(int(col)-200)*500)
            hits,error = assess(x,y,p)
            assert hits<=peak
            if hits>best:
                best,winners = hits,[]
            if hits==best:
                winners.append((error,p))
        peak -= 1
    return (min((p for _,p in winners),key=rank),
            min(winners,key=lambda w:(w[0],rank(w[1])))[1],best)


def refit(a,b):
    x,y = a[a<30*S],b[(b>=LO)&(b<HI)]
    scores = bound(x,y)
    early,alternative,maximum = select(x,y,scores)
    fixed = np.zeros_like(scores)
    fixed[10] = scores[10]
    zero,_,count = select(x,y,fixed)
    assert zero[0]==0
    return early,alternative,zero,maximum,count


def synthetic(m):
    assert ordered([0],[TOL])==(1,TOL)
    assert ordered([0,TOL],[TOL-1])==(1,TOL-1)
    assert ordered([0,2*TOL],[TOL,TOL+1])==(2,2*TOL-1)
    assert ordered([0],[TOL+1])==(0,0)
    x = np.arange(3,28,dtype=np.int64)*S
    y = x*1000+STEP
    r = refit(x,y)
    assert r[:2]==((0,0),(0,500)) and r[3]==len(x)
    assert m.fit(x,y)==[r[0],r[2]]
    ax,by = np.r_[x,41*S],np.r_[y,39*UNIT]
    assert refit(ax,by)==r
    # Brute-force search with a second pairing implementation.
    trials = []
    for v in range(-10,11):
        for u in range(-S,S+1,500):
            mapped = m.interval(m.affine(x,v,u),LO,HI)
            remain = list(map(int,y))
            dev = []
            for time in mapped:
                while remain and remain[0]<time-TOL:
                    remain.pop(0)
                if remain and remain[0]<=time+TOL:
                    dev.append(abs(int(time)-remain.pop(0)))
            trials.append((-len(dev),sum(dev),rank((v,u))))
    assert min(trials)[2][-2:]==r[1]
    assert min((t[0],t[2]) for t in trials)[1][-2:]==r[0]


def status(m,a,b,p):
    parts = [m.pair_counts(a,b,*p,*z) for z in ((0,30,2,28),(30,60,32,58))]
    cover = all(min(x,y)>=12 for x,y,h in parts)
    ok = cover and all(5*h>=4*max(x,y) for x,y,h in parts)
    return cover,ok,parts[0][2]


def arm(m,a,b,plant=False):
    old,new,fixed,peak,zero = refit(a,b)
    M,F = m.fit(a,b)
    assert (old,fixed)==(M,F)
    first = status(m,a,b,old)
    alt = status(m,a,b,new)
    static = status(m,a,b,fixed)
    assert first[2]==alt[2]==peak and static[2]==zero
    category = None
    if plant:
        known = status(m,a,b,PLANTED)
        assert known[2]<=peak
        if not first[1]:
            if not known[1]:
                category = 'generating_map_fails'
            elif known[2]<peak:
                category = 'outscored'
            else:
                category = 'tie'
    return dict(old=first,alt=alt,fixed=static,maps=(old,new,fixed),category=category)


def possible(a,targets):
    if np.count_nonzero(a>=30*S)<12:
        return False
    return all(np.count_nonzero((b>=lo*UNIT)&(b<hi*UNIT))>=12
               for b in targets for lo,hi in ((2,28),(32,58)))


def panel(rows,method):
    return [r for r in rows if all(r[k][key][0] for k in ('real','plant','rotation')
                                   for key in ('fixed',method))]


def unique(rows):
    seen = {}
    for r in rows:
        key = r['date'],r['minute'],r['a']
        assert seen.setdefault(key,r)['plant']==r['plant']
    return list(seen.values())


def hits(rows,arm,method):
    return sum(r[arm][method][1] for r in rows)


def report(rows,method,label):
    U = unique(rows)
    rates = defaultdict(list)
    for r in U:
        rates[r['minute']].append(r['plant'][method][1])
    rate = mean(mean(x) for x in rates.values()) if rates else float('nan')
    print(label,'real/plant/rotated passes',*(hits(rows,k,method) for k in ('real','plant','rotation')),
          'of',len(rows),'plant by source',hits(U,'plant',method),'of',len(U),
          'minute mean %.6f' % rate,'minutes',len(rates))
    return (len(rows)>=20 and 5*hits(rows,'plant',method)>=4*len(rows)
            and 5*hits(U,'plant',method)>=4*len(U)
            and 20*hits(rows,'rotation',method)<=len(rows))


def main(root):
    if not __debug__:
        raise ValueError('assertions required')
    m = source(root)
    synthetic(m)
    print('synthetic matching, full grid and later-mark checks passed')
    windows,tracks = m.ranges_and_tracks(m.records())
    counts,veto,mins = Counter(),Counter(),Counter()
    table = defaultdict(list)
    for (date,aid,bid),minute,old,a,b in m.cases(windows,tracks):
        counts[date] += 1
        if old:
            veto[date] += 1
            continue
        mins[date,minute] += 1
        targets = (b*1000,m.plant(a),m.rotate(b))
        if not possible(a,targets):
            continue
        arms = {k:arm(m,a,y,k=='plant') for k,y in zip(m.ARMS,targets)}
        table[date].append(dict(date=date,minute=minute,a=aid,b=bid,**arms))
    dates = m.DATES
    prolific = min(mins,key=lambda k:(-mins[k],k))
    print('most prolific',*prolific,mins[prolific])
    for i,date in enumerate(dates):
        orig = panel(table[date],'old')
        summary = (counts[date],veto[date],len(orig),hits(orig,'plant','old'))
        print('replay',date,*summary)
        assert summary==[(1139,0,227,183),(1313,1,220,178),(4375,0,602,481)][i]
        assert all(not hits(orig,k,'fixed') for k in m.ARMS)
        assert hits(orig,'real','old')==hits(orig,'rotation','old')==0
    for omit in (False,True):
        rescue = True
        for date in dates:
            rows = [r for r in table[date] if not omit or (date,r['minute'])!=prolific]
            orig,rev = panel(rows,'old'),panel(rows,'alt')
            print('date',date,'omit',omit)
            report(orig,'old','original')
            for name,rr in [('pair',orig),('source',unique(orig))]:
                c = Counter(r['plant']['category'] for r in rr)
                fail = len(rr)-c[None]
                print(name,'failed',fail,'generating-map fail',c['generating_map_fails'],
                      'outscored',c['outscored'],'tie',c['tie'],
                      'majority',2*c['tie']>fail if fail else 'none')
            for name in m.ARMS:
                ct = Counter((bool(r[name]['old'][1]),bool(r[name]['alt'][1])) for r in orig)
                print(name,'old panel alternative uncovered',sum(not r[name]['alt'][0] for r in orig),
                      'gained/lost/retained',ct[False,True],ct[True,False],ct[True,True])
            oldkeys = {(r['minute'],r['a'],r['b']) for r in orig}
            newkeys = {(r['minute'],r['a'],r['b']) for r in rev}
            print('revised panel entries',len(newkeys-oldkeys),'exits',len(oldkeys-newkeys))
            rescue &= report(orig,'alt','alternative on original')
            rescue &= report(rev,'alt','alternative on revised')
            if date==dates[-1]:
                u = unique(orig)
                rescue &= hits(u,'plant','alt')>hits(u,'plant','old')
        print('rescue',rescue,'omit',omit)


if __name__=='__main__':
    main(Path(sys.argv[1]))
