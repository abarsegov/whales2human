"""Test whether #579's two unlabelled searches reproduce #1056 C3 groups."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from math import exp
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_picks import load,marked,matched

SEARCHES = {
    "quiet_detect.py":"f675a629371460c5c3332338f6873d68ad90b9e5607abcf399f084436b77d3aa",
    "quiet_spectral.py":"2d3e1bde7d91044675cea07ecfff54ebdb458f44ebd345080b5379ff8ca1b056",
}


def detect(folder,data):
    for name,d in SEARCHES.items():
        if sha256((folder/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(folder.resolve()))
    import quiet_detect,quiet_spectral
    lists = {}
    with TemporaryDirectory() as td:
        for label,mod,n,k in [("A",quiet_detect,1013,5013),("B",quiet_spectral,993,4853)]:
            path = Path(td)/(label+".csv")
            mod.main(data/"Remote",path)
            found = defaultdict(list)
            with path.open(encoding="utf8",newline="") as src:
                for row in csv.DictReader(src):
                    train = tuple(map(float,row["times"].split()))
                    assert all(x<y for x,y in zip(train,train[1:]))
                    found[row["rec"]].append(train)
            flat = [t for v in found.values() for t in v]
            print("retained",label,len(flat),sum(map(len,flat)),flush=True)
            assert (len(flat),sum(map(len,flat)))==(n,k)
            lists[label] = found
    return lists


def count(x,y):
    i = j = m = 0
    while i<len(x) and j<len(y):
        if abs(x[i]-y[j])<=.005:
            m += 1
            i += 1
            j += 1
        elif x[i]<y[j]:
            i += 1
        else:
            j += 1
    return m


def compare(trains,rows,label):
    tally,links = Counter(),Counter()
    by_id = {}
    for name,c in rows:
        x = tuple(map(float,c["times"]))
        support = set()
        parts = []
        for method,all_rows in trains.items():
            exact,primary,secondary,partial = False,False,False,False
            top = 0
            for index,y in enumerate(all_rows[name]):
                n = count(x,y)
                top = max(top,n)
                secondary |= matched(x,y)
                if n>=4 and matched(x,y):
                    primary = True
                    exact |= n==len(x)==len(y)
                    links[(name,method,index)] += 1
                if n>=4 and abs(x[0]-y[0])>.005:
                    partial = True
            if primary:
                support.add(method)
            for suffix,value in [("full",primary),("complete",exact),("three",secondary),
                                 ("fragment_only",partial and not primary)]:
                tally[method+"_"+suffix] += int(value)
            for shift in [-25,25]:
                z = [v+shift/1000 for v in x]
                tally[method+str(shift)] += int(any(matched(z,y) and count(z,y)>=4 for y in all_rows[name]))
            parts.append((method,top,primary,exact,partial))
        by_id[c["line"]] = support
        tally["both"] += len(support)==2
        tally["either"] += bool(support)
        tally["neither"] += not support
        if label=="unmarked":
            print("match",c["line"],name,round(x[0],4),len(x),*parts)
    assert len(by_id)==len(rows)
    print("matches",label,len(rows),dict(tally),"contested",sum(v>1 for v in links.values()),flush=True)
    return by_id


def controls(ph,recs,names):
    out = {True:[],False:[]}
    for name in names:
        centres = [m for m,w in ph.rs.listeners(recs[name])]
        distinct = {}
        for r in sorted(recs[name],key=lambda c:c["row"]):
            distinct.setdefault(tuple(r["times"]),r)
        for k,c in distinct.items():
            if not any(ph.rs.role(c,m,ph.rs.PRIMARY[2])=="own" for m in centres):
                continue
            blocked = any(float(v[0])-ph.WIDEN<=float(t)<=float(v[-1])+ph.WIDEN
                          for v in distinct if k!=v for t in k)
            out[blocked].append((name,c))
    assert [len(out[i]) for i in (False,True)]==[192,169]
    return out


def score(ph,oc,recs,rows,label,details):
    extra = defaultdict(list)
    for n,c in rows:
        extra[n].append(c)
    calls,dates,unknown,found = ph.timelines(oc,recs,ph.never,extra)
    iv,_,ctx,_ = ph.rs.silences(oc,calls,dates,unknown)
    oth,own = ph.rs.clocks(oc,ctx)
    def build(v):
        return oc.design(v,oc.risk_sets(v),oth,own)
    D = build(iv)
    gain,per = oc.heldout(D)
    beta = oc.fit(D,oc.FULL)[0]
    if details:
        se = ph.rs.jackknife(oc,iv,build)
        biggest = Counter(d for d,X,k in D).most_common(1)[0][0]
        drop = oc.fit([r for r in D if r[0]!=biggest],oc.FULL)[0]
        print("subset",label,len(rows),len(D),oc.observed(D),oc.e_own(D),exp(beta),
              exp(beta-1.96*se),exp(beta+1.96*se),gain,biggest,drop,flush=True)
    else:
        print("omit",*label,len(D),oc.observed(D),exp(beta),gain,flush=True)
    return gain


def run(source,p465,data,search):
    ph,oc,recs,names = load(source,p465,data)
    extra = marked(ph,oc,recs,names,data)
    tests = [(name,c) for name,calls in extra.items() for c in calls]
    trains = detect(search,data)
    by = compare(trains,tests,"unmarked")
    ctrl = controls(ph,recs,names)
    for k,v in ctrl.items():
        compare(trains,v,"masked" if k else "clear")
    for name in ["both","either","A","B","either_no_tail"]:
        rows = []
        for n,c in tests:
            s = by[c["line"]]
            use = {"both":len(s)==2,"either":bool(s),"A":"A" in s,"B":"B" in s,
                   "either_no_tail":bool(s) and not ph.tail(c,recs[n])}[name]
            if use:
                rows.append((n,c))
        score(ph,oc,recs,rows,name,True)
    gains = []
    for name,c in tests:
        onset = round(float(c["times"][0]),3)
        other = [(n,r) for n,r in tests if r["line"]!=c["line"]]
        key = (c["line"],name,onset)
        g = score(ph,oc,recs,other,key,False)
        if (name,onset)==("CETI23-222",182.108):
            assert round(g,6)==.008789
        gains.append((g,key))
    print("influence",min(gains),max(gains),[k for g,k in gains if g>0])


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
