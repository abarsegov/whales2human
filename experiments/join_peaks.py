"""Do #579 timing peaks and lag estimates support #1068's 18 J1 overlap candidates?"""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from hashlib import sha256
from math import exp
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import join_recovery as check


def searches(source):
    for name,d in [("quiet_detect.py","f675a629371460c5c3332338f6873d68ad90b9e5607abcf399f084436b77d3aa"),
                   ("quiet_spectral.py","2d3e1bde7d91044675cea07ecfff54ebdb458f44ebd345080b5379ff8ca1b056")]:
        assert sha256((source/name).read_bytes()).hexdigest()==d
    sys.path.insert(0,str(source.resolve()))
    import quiet_detect as a,quiet_spectral as b
    assert a.FS==b.FS==96000
    return a,b


def peaks(a,b,path):
    y = a.audio(path)
    A = [(p.t/a.FS,p.lag) for p in a.pulses(y)]
    B = [(t/b.FS,lag) for t,_,lag,*_ in b.events(y)]
    assert all(v==sorted(v) for v in (A,B))
    return [tuple(zip(*v)) if v else ((),()) for v in (A,B)]


def assign(x,events,centre,ann):
    times,lags = events
    used = set()
    hits,good,close = set(),set(),set()
    for i,t in enumerate(x):
        a,b = bisect_left(times,t-.005),bisect_right(times,t+.005)
        candidates = [(abs(times[j]-t),times[j],j) for j in range(a,b) if j not in used]
        if candidates:
            distance,p,k = min(candidates)
            used.add(k)
            hits.add(i)
            if abs(lags[k]-centre)<=.05:
                good.add(i)
            if all(abs(p-z)>distance for z in ann):
                close.add(i)
    j = 0
    count = 0
    for t in x:
        while j<len(times) and times[j]<t-.005:
            j += 1
        if j<len(times) and times[j]<=t+.005:
            count += 1
            j += 1
    assert len(hits)==count
    return hits,good,close


def classify(x,detectors,centre,ann):
    (a,u,p),(b,v,q) = [assign(x,s,centre,ann) for s in detectors]
    n = len(x)
    joint = a&b
    both = p&q
    def passed(ids):
        return int(0 in ids and len(ids)>=4 and 5*len(ids)>=4*n)
    return Counter(N=1,clicks=n,common=len(joint),uncontested=len(both),onset=int(0 in a&b),
                   A=passed(a),B=passed(b),joint=passed(joint),near=passed(both),
                   lag=passed(joint)*int(len(u&v)*5>=3*n),
                   strict=passed(both)*int(len(u&v&both)*5>=3*n))


def scan(j,rs,ab,recs,labels,data):
    total = Counter()
    stats = defaultdict(Counter)
    line = 1+sum(map(len,recs.values()))
    cases = []
    for name,rows in sorted(recs.items()):
        centres = [m for m,w in rs.listeners(rows)]
        if not centres:
            continue
        path = data/"Remote"/(name+".WAV")
        y,hz = rs.prep(path)
        picks = j.picks_of(y,hz,check.times(rows))
        groups = j.overlap_groups(picks,rows)
        total.update(peaks=len(picks),groups=len(groups))
        todo = []
        for g in groups:
            c = j.as_coda(rs,y,hz,g,name,line)
            line += 1
            m = j.centre_of(rs,c,centres)
            if m is None:
                continue
            t = float(c["times"][0])
            lag = min((t-float(r["times"][0]) for r in rows
                      if rs.role(r,m,rs.PRIMARY[2])=="cue" and float(r["times"][0])<t),default=10)
            total.update(like=1,recent=int(lag<=1),early=int(lag<=.2))
            todo.append((c,m,"J1",lag<=1))
        del y
        for c in rows:
            for m in centres:
                key = f"{name} {m:.3f}",c["line"]
                if labels.get(key) in ("early","late"):
                    todo.append((c,m,"marked",False))
        if not todo:
            continue
        found = peaks(*ab,path)
        print("search",name,len(found[0][0]),len(found[1][0]),flush=True)
        for c,m,kind,recent in todo:
            times = list(map(float,c["times"]))
            ann = check.times([r for r in rows if kind=="J1" or r["times"]!=c["times"]])
            for shift in (0,-25,25):
                result = classify([t+shift/1000 for t in times],found,m,ann)
                stats[kind,shift].update(result)
                if recent:
                    stats["recent",shift].update(result)
                if shift==0 and kind=="J1":
                    cases.append((c,result))
                    print("group",name,round(times[0],3),int(recent),
                          *(result[k] for k in ("clicks","common","uncontested","joint","near","lag","strict")))
    print("unmasked",total,flush=True)
    assert total==dict(peaks=7852,groups=184,like=18,recent=9,early=4)
    assert stats["marked",0]["N"]==26
    for k in ("J1","recent","marked"):
        for s in (0,-25,25):
            print("summary",k,s,dict(stats[k,s]))
    passes = (stats["J1",0]["near"]>=10 and stats["marked",0]["near"]>=13
              and max(stats["J1",s]["near"] for s in (-25,25))<=1)
    print("screen",passes,flush=True)
    return cases

def fits(j,rs,mw,recs,cases):
    cache = {}
    for rule in ("base","all","joint","near","strict"):
        extra = defaultdict(list)
        used = []
        for c,s in cases:
            if rule=="all" or s[rule]:
                extra[c["name"]].append(c)
                used.append(c["line"])
        if tuple(used) not in cache:
            sheets = j.sheets_by(rs,recs,lambda c,m:rs.role(c,m,rs.PRIMARY[2]),extra)
            iv,ctx,D,b,ci = j.fit_all(mw,sheets)
            gain,per = mw.heldout(D)
            cache[tuple(used)] = (len(iv),len(D),mw.observed(D),mw.e_own(D),exp(b[0]),
                                  ci[0],ci[1],gain,sum(g>0 for n,g in per.values()))
        out = cache[tuple(used)]
        print("fit",rule,len(used),*out,flush=True)
        start = (*out[:3],round(out[3],7),round(out[4],7))
        if rule=="base":
            assert start==(321,192,26,25.4250561,1.1143752)
        if rule=="all":
            assert start==(333,200,30,28.9648052,1.1839941)
        if rule=="near":
            print("reaches 1.5",out[4]>=1.5,flush=True)


def run(p1068,p737,p1056,p579,data):
    j,rs,mw = check.modules(p1068,p737,p1056)
    ab = searches(p579)
    recs = rs.load(data)
    labels = check.events(j,rs,mw,recs)
    cases = scan(j,rs,ab,recs,labels,data)
    fits(j,rs,mw,recs,cases)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
