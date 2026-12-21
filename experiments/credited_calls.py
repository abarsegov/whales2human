"""All focal-credit patterns for sw091a/b. Inputs and interpretation in credited-calls-plan.md."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import product
from math import isclose, isfinite
from pathlib import Path
import runpy
import sys

from scipy.io import loadmat

A,B = "sw091a","sw091b"
PINS = {
    "own_tag_reply.py":"58b29e2ff3e620d9575bed9127aa7b03d831d6d451f297f8c2369e7351fe0f52",
    "own-tag-reply-run.sha256":"06d12a081b1df2ab71bd6d104c2a3772b89862f566c5b2bc4931b76c3cdc1326"
}
CREDITS = {"A":(1,0),"B":(0,1),"N":(0,0),"X":(1,1)}


def verify(path,h):
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=h:
            raise ValueError(path.name)


def inputs(code,early,sensors):
    for name,h in PINS.items():
        verify(code/name,h)
    api = runpy.run_path(str(code/"own_tag_reply.py"))
    manifest = (code/"own-tag-reply-run.sha256").read_text().splitlines()
    hashes = {file:h for h,file in (line.split() for line in manifest if line.strip())}
    s = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    verify(early/s,hashes[s])
    raw = api["load_s19a"](early)
    def depth(tag):
        name = api["S06"][tag]
        verify(sensors/name,hashes["S06/"+name])
        m = loadmat(sensors/name,variable_names=["p","fs"])
        return m["p"].ravel(),float(m["fs"].ravel()[0])
    return api,{tag:raw[tag] for tag in (A,B)},(depth(A),depth(B))


def build(api,rows,depth):
    pair = api["build_pair"](rows[A],rows[B],*depth)
    pair.update(date="2015-04-01",A=A,B=B,pair=A+"/"+B)
    return pair


def ids(pair):
    return [(a["id"],b["id"]) for a,b,_ in pair["matches"]]


def assign(raw,conflicts,state):
    flags = {ix:CREDITS[c][k] for m,c in zip(conflicts,state,strict=True)
             for k,ix in enumerate(m)}
    assert len(flags)==12
    return {tag:[dict(row,focal=flags[row["id"]]) if row["id"] in flags else row
                 for row in seq] for tag,seq in raw.items()}


@dataclass(frozen=True)
class Score:
    state: str
    O: int
    E: float
    ratio: float
    n: int


def direct(calls,rows):
    # Independent comparison-2 window counts given the upstream arrival times.
    observed = eligible = 0
    expected = Fraction()
    for c in calls:
        group = rows[c["direction"].split("->")[1]]
        own = [r["start"] for r in group if r["focal"]==1]
        def clock(t):
            return min((t-u for u in own if u<=t and t-u<=30),default=None)
        def hit(t):
            return int(any(t+.25<u<=t+2 for u in own))
        t = c["arrival"]
        recs = {r["rec"] for r in group}
        times = [(min(r["start"] for r in group if r["rec"]==rec),
                  max(r["end"] for r in group if r["rec"]==rec)) for rec in recs]
        l,r = min((a,b) for a,b in times if a<=t and t+5<=b)
        age = clock(t)
        shifted = []
        for tick in range(-120,121):
            v = t+tick/4
            if abs(tick)<20 or v<l or v+5>r:
                continue
            z = clock(v)
            if z is None or age is None:
                keep = z is age
            else:
                keep = abs(age-z)<=.5
            if keep:
                shifted.append(hit(v))
        info = c["res"]
        assert len(shifted)==info["n2"] and hit(t)==info["obs"][1]
        if len(shifted)<5:
            assert info["e2"] is None
            continue
        part = Fraction(sum(shifted),len(shifted))
        assert float(part)==info["e2"][1]
        expected += part
        observed += hit(t)
        eligible += 1
    return observed,float(expected),eligible


def score(api,pair,rows,state,check=False):
    assert "failed" not in pair
    calls = [call for way in (True,False) for call in api["calls_for"](pair,rows,way,"own")]
    o,e,r,n = api["oe"](calls,2,1)
    if check:
        oo,ee,nn = direct(calls,rows)
        assert (o,n)==(oo,nn) and abs(ee-e)<1e-10
    return Score(state,o,e,r,n)


def print_ranges(seq,label):
    print(label,"valid",len(seq),"undefined",sum(not isfinite(a.ratio) for a in seq))
    known = [a for a in seq if isfinite(a.ratio)]
    if not known:
        return set()
    low = [a for a in known if a.ratio<1]
    high = [a for a in known if a.ratio>=1]
    print("below / at least 1",len(low),len(high),"E >= 15",sum(a.E>=15 for a in known))
    witnesses = set()
    for name in ["n","O","E","ratio"]:
        bounds = []
        for f in (min,max):
            x = f(known,key=lambda a:getattr(a,name))
            witnesses.add(x.state)
            bounds.append(round(getattr(x,name),9))
            if name in ("E","ratio"):
                print(name,f.__name__,x)
        print(name,bounds)
    if high and low:
        def hamming(x,y):
            return sum(u!=v for u,v in zip(x.state,y.state))
        # Find and verify one-flip neighbours first.
        by_state = {x.state:x for x in high}
        found = None
        for x in low:
            for k in range(6):
                for letter in CREDITS:
                    y = by_state.get(x.state[:k]+letter+x.state[k+1:])
                    if y is not None:
                        found = x,y
                        break
                if found:
                    break
            if found:
                break
        if not found:
            found = min(product(low,high),key=lambda xy:hamming(*xy))
        x,y = found
        witnesses.update([x.state,y.state])
        print("nearest opposite sides",hamming(x,y),x,y)
    return witnesses


def run(code,early,sensors):
    api,raw,depth = inputs(code,early,sensors)
    fixed = build(api,raw,depth)
    assert len(fixed["matches"])==57 and len(fixed["anchors"])==23
    assert fixed["order"]==1 and fixed["depth_passed"]==fixed["depth_checked"]==49
    conflicts = [(a["id"],b["id"]) for a,b,l in fixed["matches"] if l=="conflict"]
    assert len(conflicts)==6
    print("matches 57, anchors 23, conflicts 6, order 23/23, depth 49/49")
    for state,n,e in [("XXXXXX",39,9.497565),("NNNNNN",37,8.497565)]:
        s = score(api,fixed,assign(raw,conflicts,state),state,True)
        print("reference",s)
        assert s.n==n and s.O==9 and isclose(s.E,e,abs_tol=5.1e-7)
    observed,fresh,fail,anchors = {},{},{},{}
    for letters in product("ABNX",repeat=6):
        state = "".join(letters)
        rows = assign(raw,conflicts,state)
        observed[state] = score(api,fixed,rows,state)
        trial = build(api,rows,depth)
        assert ids(trial)==ids(fixed)
        anchors[state] = len(trial["anchors"])
        if "failed" in trial:
            fail[state] = trial["failed"]
        else:
            fresh[state] = score(api,trial,rows,state)
        if len(observed)%512==0:
            print("processed",len(observed),flush=True)
    assert len(observed)==4096==len(fail)+len(fresh)
    assert fresh["XXXXXX"]==observed["XXXXXX"] and fresh["NNNNNN"]==observed["NNNNNN"]
    for alphabet in ("AB","ABN","ABNX"):
        states = sorted(k for k in observed if set(k)<=set(alphabet))
        assert len(states)==len(alphabet)**6
        accepted = [k for k in states if k in fresh]
        print("alphabet",alphabet,"total",len(states),"rebuild failures",
              dict(Counter(fail[k] for k in states if k in fail)))
        print("anchor range",min(anchors[k] for k in states),max(anchors[k] for k in states))
        for label,results in [("fixed",observed),("rebuilt",fresh)]:
            subset = [results[k] for k in states if k in results]
            witnesses = print_ranges(subset,label)
            for k in sorted(witnesses):
                rows = assign(raw,conflicts,k)
                pair = fixed if label=="fixed" else build(api,rows,depth)
                assert score(api,pair,rows,k,True)==results[k]
        good = [k for k in accepted if isfinite(fresh[k].ratio) and isfinite(observed[k].ratio)]
        changed = [k for k in good if (observed[k].ratio<1)!=(fresh[k].ratio<1)]
        print("changed side",len(changed),"of",len(good))
    print("all endpoint counts checked")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
