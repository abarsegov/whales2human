"""One-view boundary sensitivity after the duplicate observation in #1002 review."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import runpy
import sys
from statistics import mean

edge = runpy.run_path(str(Path(__file__).with_name("exchange_edge.py")))


def detect(api,path,keys):
    streams = defaultdict(list)
    with path.open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            key = row["REC"]
            if key in keys:
                n = int(float(row["nClicks"]))
                assert 1<=n<=29
                gaps = tuple(Fraction(row[f"ICI{i}"]) for i in range(1,n))
                streams[key].append((Fraction(row["TsTo"]),gaps))
    for seq in streams.values():
        seq.sort(key=lambda r:r[0])
    def match(X,Y,offset):
        # Earliest compatible match is safe. A point already too early
        # cannot match any later point, and crossing matches can be uncrossed.
        i=j=timed=same=0
        while i<len(X) and j<len(Y):
            t,a = X[i]
            u,b = Y[j]
            diff = u-t-offset
            if diff>Fraction(1,10):
                i += 1
            elif diff<-Fraction(1,10):
                j += 1
            else:
                timed += 1
                same += int(len(a)==len(b) and all(abs(v-w)<Fraction(1,500) for v,w in zip(a,b)))
                i += 1
                j += 1
        return timed,same
    pairs = []
    for label,offset in [("sw119",Fraction("-1870.16")),("sw090",Fraction("-1449.7"))]:
        for k in sorted(t for t in keys if t.startswith(label+"a")):
            for l in sorted(t for t in keys if t.startswith(label+"b")):
                x,y = streams[k],streams[l]
                assert x and y
                count,same = match(x,y,offset)
                if count*10>=9*max(len(x),len(y)):
                    print("matches",k,l,"sizes",len(x),len(y),"timing",count,"with gaps",same)
                    assert 2*same>=min(len(x),len(y))
                    pairs.append((k,l))
    assert len(pairs)==4 and len(set(sum(pairs,())))==8
    return pairs


def summarise(rows):
    per = edge["per_date"](rows)
    assert len(rows)==35 and len(per)==7
    avg = mean(sum(per.values(),[]))
    dates = list(map(mean,per.values()))
    ref = abs(sum(dates))
    prob = sum(abs(sum(s*v for s,v in zip(signs,dates)))>=ref-1e-12
               for signs in product((-1,1),repeat=7))/128
    drop = mean([v for d,values in per.items() if d!="2015-03-31" for v in values])
    return [avg,mean(dates),prob,drop,
            sum(a[0] for date,a,b in rows),sum(a[1] for date,a,b in rows),
            sum(b[0] for date,a,b in rows),sum(b[1] for date,a,b in rows)]


def run(pinned,source,detector=detect):
    code = pinned/"sync_buildup.py"
    assert sha256(code.read_bytes()).hexdigest()==edge["PIN"]
    api = runpy.run_path(str(code))
    streams = api["load"](source,True)
    selected = {}
    for key,(d,c) in streams.items():
        a,b = api["split"](c)
        if not (api["ineligible"](a) or api["ineligible"](b)):
            selected[key] = d,c
    assert len(selected)==39
    pairs = detector(api,source,selected)
    data = {}
    for key,(date,c) in selected.items():
        hist = [edge["analyse_half"](api["keep_active"](part),c[0][1],c[-1][1],k)
                for k,part in enumerate(api["split"](c))]
        data[key] = (date,*hist)
    print("D, equal date, date p, D without 31 March, early O E and late O E, fraction removed")
    reports = defaultdict(list)
    passes = 0
    for bits in product([0,1],repeat=4):
        omit = {pair[1-b] for b,pair in zip(bits,pairs)}
        assert len(omit)==4
        def measure(label,early,late,base=None):
            subset = [(d,a[early],b[late]) for k,(d,a,b) in data.items() if k not in omit]
            stats = summarise(subset)
            if base is not None:
                stats.append(1-stats[0]/base)
            if not any(bits):
                print("first",label,*[round(v,6) for v in stats])
            reports[label].append(stats)
            return stats[0]
        original = measure("original",0,0)
        assert original<0
        keep = True
        for k,kind in [(1,"mark"),(2,"location")]:
            first = measure(kind+" first",k,0,original)
            last = measure(kind+" last",0,k,original)
            both = measure(kind+" both",k,k,original)
            keep &= first>=original/2 and last<original/2 and both>=original/2
        passes += int(keep)
    for k,g in reports.items():
        assert len(g)==16
        print("range",k,*[(round(min(v),6),round(max(v),6)) for v in zip(*g)])
    print("boundary criterion",passes,"of 16")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
