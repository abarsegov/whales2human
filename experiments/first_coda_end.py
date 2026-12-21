"""Keep the first other-voice ending in a wearer pause. See first-coda-end-plan.md."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import hashlib
import math
import runpy
import shutil
import sys
import tempfile

import numpy as np

PINS = {
    "catch_up.py":"033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667",
    "catch-up.sha256":"7b07bddcec0cfb7e74529e5b94ae4e814f022725503e0b8a3ee8a38aa284a4c4",
    "own_cycle.py":"d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47",
    "own-cycle.sha256":"7b07bddcec0cfb7e74529e5b94ae4e814f022725503e0b8a3ee8a38aa284a4c4",
    "own_cycle_2018.py":"75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c",
    "inputs.sha256":"1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b",
    "sensor-shape.sha256":"bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac",
}


def cohort(p929,p738,p465,early,may,return_ctx=False):
    for src,names in [(p929,["catch_up.py","catch-up.sha256"]),
                      (p738,["own_cycle_2018.py","inputs.sha256","sensor-shape.sha256"]),
                      (p465,["own_cycle.py","own-cycle.sha256"])]:
        for f in names:
            if hashlib.sha256((src/f).read_bytes()).hexdigest()!=PINS[f]:
                raise ValueError(f)
    cu = runpy.run_path(str(p929/"catch_up.py"))
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        for name in ["S01","S19A","S04","t738","t465"]:
            (d/name).mkdir()
        for src,folder,files in [
            (p738,"t738",["own_cycle_2018.py","inputs.sha256","sensor-shape.sha256"]),
            (p465,"t465",["own_cycle.py","own-cycle.sha256"])]:
            for f in files:
                shutil.copyfile(src/f,d/folder/f)
        for line in (p929/"catch-up.sha256").read_text().splitlines():
            f = line.split()[1]
            shutil.copyfile(early/f,d/f)
        for f in may.glob("*.xls"):
            shutil.copyfile(f,d/"S04"/f.name)
        m,oc = cu["load"](d)
        g,own,_ = cu["cohorts"](m,oc,d)
    ivs = []
    for source,n,events in [("S19A",1002,959),("S04",244,234)]:
        sample = g[source][2]
        assert len(sample)==n and sum(v["event"] for v in sample)==events
        ivs.extend([dict(v,cohort=source) for v in sample])
    ctx = {**g["S19A"][4],**g["S04"][4]}
    tags = cu["tags_from"](oc,ctx,own)
    if return_ctx:
        return cu,oc,ivs,tags,ctx
    return cu,oc,ivs,tags


def clocks(ends,E,t,edges):
    # Bands are right-closed. Bin 4 means no end or age >8 s.
    i,j = bisect_right(ends,E),bisect_right(ends,t)
    if i>=j:
        return 4,4,False
    last,first = ends[j-1],ends[i]
    return (sum(t-last>x for x in edges),sum(t-first>x for x in edges),
            last!=first)


def checks():
    e = (1,8,16,32)
    assert clocks([8,9],8,8,e)==(4,4,False)
    assert clocks([8,9],8,10,e)==(0,0,False)
    assert clocks([9,9],8,17,e)==(1,1,False)
    assert clocks([9,17],8,18,e)==(0,2,True)
    assert clocks([9,17],8,25,e)==(1,2,True)
    assert clocks([9,17],8,41,e)==(3,3,True)
    assert clocks([9,17],8,42,e)==(3,4,True)


def summarize(z):
    # O minus E in each band, or in absolute count units for the contrast.
    diff = z[0]-z[1]
    shortage,excess = -diff[1],diff[2]
    c = excess/shortage if shortage>0 else np.nan
    margin = excess-.5*shortage
    return np.array([shortage,excess,c,margin])


def print_row(title,z):
    print(title,"O",*z[0,:4].astype(int),"E",*z[1,:4].round(4),
          "short excess C margin",*summarize(z).round(4),flush=True)


def matched(z):
    short,_,_,margin = summarize(z)
    return bool(min(z[1,1:3])>=10 and short>0 and margin>=0)


def fit_stats(oc,cu,C):
    b = oc.fit_w(C)
    _,_,o,e = cu["catch_up"](C,b)
    return b,np.array([o,e],float)


def score(cu,oc,ivs,tags):
    rs = oc.risk_sets(ivs)
    D = cu["design"](ivs,rs,tags)
    beta,original = fit_stats(oc,cu,cu["comp"](oc,D))
    np.testing.assert_array_equal(original[0],[38,121,287,64])
    np.testing.assert_allclose(original[1],[33.83,156.46,242.76,52.84],atol=.01)
    np.testing.assert_allclose(np.exp(beta[:4]),[1.167,.792,1.260,1.360],atol=.002)
    print("original HR",*np.exp(beta[:4]).round(5))
    print_row("latest",original)
    edges = cu["edges"](oc)
    days = sorted({v["date"] for v in ivs})
    assert len(days)==16
    # Date by observed/expected by reset status by original and first band.
    ledger = np.zeros((16,2,2,5,5))
    cohorts = {}
    first_rows = []
    for (i,R,e),(day,X,pos) in zip(rs,D,strict=True):
        assert i==R[pos] and day==ivs[i]["date"]
        assert cohorts.setdefault(day,ivs[i]["cohort"])==ivs[i]["cohort"]
        idx = days.index(day)
        w = [math.exp(sum(b*v for b,v in zip(beta[4:],x[4:]))) for x in X]
        total = sum(w)
        changed = []
        for k,(j,x) in enumerate(zip(R,X,strict=True)):
            v = ivs[j]
            old,new,reset = clocks(tags[v["tag"]].ends,v["E"],v["E"]+e,edges)
            assert x[:4]==tuple(int(old==a) for a in range(4))
            assert new>=old and (reset or new==old)
            ledger[idx,:,int(reset),old,new] += [float(k==pos),w[k]/total]
            changed.append(tuple(int(new==a) for a in range(4))+x[4:])
        first_rows.append((day,changed,pos))
    by_day = ledger.sum(axis=(2,3))
    latest = ledger.sum(axis=(0,2,4))
    np.testing.assert_allclose(latest[:,:4],original,atol=1e-8)
    np.testing.assert_allclose(latest.sum(axis=1),[1193,1193])
    np.testing.assert_allclose(by_day.sum(axis=(0,2)),[1193,1193])
    for a in (0,1):
        print_row(["unreplaced","replaced"][a],ledger[:,:,a].sum(axis=(0,3)))
    for label,z in zip(["O","E"],ledger.sum(axis=(0,2))):
        print("latest rows to first columns",label)
        print(z.round(3))
    first = by_day.sum(axis=0)
    print_row("first",first)
    passed = matched(first)
    for source in ["S19A","S04"]:
        sub = by_day[[cohorts[d]==source for d in days]].sum(axis=0)
        print_row(source,sub)
        passed &= matched(sub)
    drops = first-by_day
    stats = np.array([summarize(z) for z in drops])
    print("deletion range min",*np.nanmin(stats,axis=0).round(4),
          "max",*np.nanmax(stats,axis=0).round(4),"undefined C",np.isnan(stats[:,2]).sum())
    bad = [d for d,z in zip(days,drops) if not matched(z)]
    print("failed deletions",bad,"descriptive gate",passed and not bad)
    C = cu["comp"](oc,first_rows)
    refit,z = fit_stats(oc,cu,C)
    np.testing.assert_array_equal(z[0],first[0,:4])
    print("refit HR",*np.exp(refit[:4]).round(5))
    print_row("refit first",z)
    print("refit gate",bool(refit[1]<0<refit[2] and matched(z)))
    margins = []
    for d in days:
        _,sub = fit_stats(oc,cu,[row for row in C if row[0]!=d])
        margins.append(summarize(sub)[3])
    print("date jackknife margin interval",*np.round(cu["jack"](margins,summarize(z)[3]),4))


if __name__=="__main__":
    checks()
    score(*cohort(*map(Path,sys.argv[1:])))
