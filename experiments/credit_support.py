"""Conflict sensitivity of the development anchor requirement. No listener outcomes."""
from collections import Counter
from itertools import combinations, product
from math import comb, floor
from pathlib import Path
import runpy
import sys

from scipy.io import loadmat

helper = runpy.run_path(str(Path(__file__).with_name("credited_calls.py")))
verify = helper["verify"]


def load(code,early,sensors):
    for f,h in helper["PINS"].items():
        verify(code/f,h)
    api = runpy.run_path(str(code/"own_tag_reply.py"))
    manifest = (code/"own-tag-reply-run.sha256").read_text().splitlines()
    hashes = {f:h for h,f in (line.split() for line in manifest if line.strip())}
    s = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    verify(early/s,hashes[s])
    tags = api["load_s19a"](early)
    def depth(tag):
        f = api["S06"][tag]
        verify(sensors/f,hashes["S06/"+f])
        m = loadmat(sensors/f,variable_names=["p","fs"])
        return m["p"].ravel(),float(m["fs"].ravel()[0])
    return api,tags,depth


def baseline(api,tags):
    # Matches, conflicts, anchor count (zero when build exits early).
    standard = [(0,0,0),(0,0,0),(69,37,5),(0,0,0),(0,0,0),(4,0,0),(0,0,0)]
    amended = standard.copy()
    amended[4],amended[6] = (9,0,0),(169,8,1)
    out = {}
    for hour,target in [(False,standard),(True,amended)]:
        for (date,a,b),expected in zip(api["DEV"],target,strict=True):
            p = api["build_pair"](tags[a],tags[b],hour=hour)
            rows = p.get("matches",[])
            actual = len(rows),sum(m[2]=="conflict" for m in rows),len(p.get("anchors",[]))
            print("hour",hour,date,a,b,actual)
            assert actual==expected and "failed" in p
            if actual[1]:
                if a in out:
                    assert helper["ids"](out[a][1])==helper["ids"](p)
                out[a] = b,p
    assert set(out)=={"sw090a","sw119a"}
    return out


class Instrument:
    def __init__(self,api,tags,depth,a,b,p):
        self.api = api
        self.raw = tags[a],tags[b]
        self.depth = depth(a),depth(b)
        self.ids = helper["ids"](p)
        self.labels = [m[2] for m in p["matches"]]
        self.conflicts = [k for k,s in enumerate(self.labels) if s=="conflict"]
        self.t = [m[0]["start"] for m in p["matches"]]
        self.d = [m[1]["start"]-m[0]["start"] for m in p["matches"]]
        # For each mark, sort all neighbours by distance then earlier time.
        self.near = [[j for _,_,j in sorted((abs(t-v),v,j) for j,v in enumerate(self.t)
                                              if i!=j and abs(t-v)<=10)]
                     for i,t in enumerate(self.t)]

    def test(self,state):
        labels = self.labels.copy()
        flags = {}
        for k,s in zip(self.conflicts,state,strict=True):
            if s=="X":
                continue
            labels[k] = s
            flags.update(zip(self.ids[k],helper["CREDITS"][s]))
        pairs = set()
        for i,l in enumerate(labels):
            if l not in ("A","B"):
                continue
            for j in self.near[i]:
                if labels[j]==("B" if l=="A" else "A"):
                    pairs.add((i,j) if l=="A" else (j,i))
                    break
        counts = Counter(k for x in pairs for k in x)
        summary = dict(anchors=len(pairs),distinct=len(counts),max_uses=max(counts.values(),default=0))
        raw = [[dict(r,focal=flags[r["id"]]) if r["id"] in flags else r for r in seq] for seq in self.raw]
        p = self.api["build_pair"](*raw,*self.depth,hour=True)
        assert helper["ids"](p)==self.ids and [m[2] for m in p["matches"]]==labels
        assert len(p["anchors"])==len(pairs)
        expected = sorted(((self.t[i]+self.t[j])/2,(self.d[i]-self.d[j])/2) for i,j in pairs)
        assert expected==sorted((m["time"],m["travel"]) for m in p["anchors"])
        if len(pairs)<10:
            assert p["failed"]=="fewer than ten anchors"
            return False,summary
        order = sum(self.d[i]-self.d[j]>-.001 for i,j in pairs)
        assert order/len(pairs)==p["order"]
        checked = good = 0
        for fix in p["fixes"]:
            levels = []
            for side,(z,rate) in zip(("a","b"),self.depth):
                q = floor(rate*fix[side]["start"])
                if 0<=q<len(z):
                    levels.append(float(z[q]))
            if len(levels)==2:
                checked += 1
                good += int(abs(levels[1]-levels[0])<=5+1.02*1536*fix["travel"])
        assert (checked,good)==(p["depth_checked"],p["depth_passed"])
        assert p["order_ok"]==(10*order>=9*len(pairs))
        assert p["depth_ok"]==(checked>0 and 20*good>=19*checked)
        summary.update(order=order,depth=(good,checked),order_ok=p["order_ok"],depth_ok=p["depth_ok"])
        valid = p["order_ok"] and p["depth_ok"]
        assert valid==("failed" not in p)
        return valid,summary


def changes(n,k):
    for idx in combinations(range(n),k):
        for values in product("AB",repeat=k):
            state = ["X"]*n
            for i,v in zip(idx,values):
                state[i] = v
            yield "".join(state)


def inspect(design,states,size):
    best,passed = [],[]
    totals = Counter()
    for state in states:
        ok,info = design.test(state)
        totals["tests"] += 1
        if not best or info["anchors"]>best[0][1]["anchors"]:
            best = []
        if not best or info["anchors"]==best[0][1]["anchors"]:
            best.append((state,info))
        if info["anchors"]>=10:
            totals["floor"] += 1
            totals["order"] += int(info["order_ok"])
            totals["depth"] += int(info["depth_ok"])
        if ok:
            passed.append((state,info))
    assert totals["tests"]==size
    print("totals",dict(totals),"built",len(passed),flush=True)
    for label,group in [("maximum",best),("successful",passed)]:
        if not group:
            continue
        distinct = [m["distinct"] for s,m in group]
        degree = [m["max_uses"] for s,m in group]
        print(label,len(group),"anchors",dict(Counter(m["anchors"] for s,m in group)),
              "distinct range",min(distinct),max(distinct),"max uses range",min(degree),max(degree),
              "any reuse",sum(n>1 for n in degree))
        print("example",group[0])
    return passed


def run(*paths):
    api,tags,depth = load(*paths)
    source = baseline(api,tags)
    march = Instrument(api,tags,depth,"sw090a",*source["sw090a"])
    april = Instrument(api,tags,depth,"sw119a",*source["sw119a"])
    assert len(march.conflicts)==8 and len(april.conflicts)==37
    print("090a/b all decisions",flush=True)
    m = inspect(march,map("".join,product("XAB",repeat=8)),3**8)
    for k in (1,2,3):
        print("119a/b changes",k,flush=True)
        a = inspect(april,changes(37,k),comb(37,k)*2**k)
        if a:
            s = a[0][0]
            for j,c in enumerate(s):
                if c!="X":
                    ok,info = april.test(s[:j]+"X"+s[j+1:])
                    assert not ok
                    print("revert",j+1,c,info)
            break
    print("development dates upper bound",1+int(bool(m)))
    print("verified passing possibilities",int(bool(m))+int(bool(a)))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
