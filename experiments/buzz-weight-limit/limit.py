"""Bound the gain of every zero-sum monotone five-minute recency rule."""
from collections import Counter
import csv
import hashlib
import io
from itertools import combinations, islice
from pathlib import Path
import subprocess
import sys
import types
import warnings

import numpy as np


SOURCE = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
READER = "ba6dcbe7c7eac03c8986f71b0c097b8669f6f3b0"
TABLE = "b1ab92d91f4b0b15540919bc07a9231688b00381"


def blob(key):
    raw = subprocess.check_output(["git", "cat-file", "blob", key])
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == key
    return raw.decode("utf8")


def archive(path, libs=None):
    if libs is not None:
        sys.path.insert(0, libs)
    import rdata
    m = types.ModuleType("budget")
    exec(compile(blob(READER), "surface_budget.py", "exec"), vars(m))
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == SOURCE
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        pack = rdata.read_rda(Path(path))
    table = pack["mtab"]
    t, d, f, x = table[["datetime", "depth_first", "fluken", "BUZZ_pres"]].to_numpy(
        dtype=float, na_value=np.nan).T
    keep = np.asarray(pack["fitBool_baseline"], dtype=float).reshape(-1) == 1
    tag = np.asarray(table["ind"], str)
    idx = np.arange(1,len(t)+1)
    assert len(idx) == len(keep) == 17710
    # S300F locators are 1-based positions. #553 uses the distinct R row names.
    rnames = table.index.to_numpy(dtype=int)
    assert len(set(rnames)) == len(idx)
    add = np.zeros(len(t), bool)
    for item in csv.DictReader(io.StringIO(blob(TABLE))):
        if int(item["add_starts_per_row"]) > 0:
            span = slice(int(item["first_row"])-1, int(item["last_row"]))
            assert (tag[span] == item["deployment"]).all() and (x[span] == 0).all()
            add[span] = True
    assert Counter(tag[add]) == {"sw19_244a":140, "sw19_255b":117}
    skip = np.zeros(len(t),bool)
    empty = np.zeros_like(skip)
    counts = Counter()
    source = blob("cff3391c7042dd83a604b896d2084ec281c23c6c")
    scope = dict(np=np)
    for name in ("dives","hit_dives"):
        piece = source[source.index("def "+name+"("):].split("\n\ndef ",1)[0]
        exec(compile(piece, "plots.py", "exec"),scope)
    partial = []
    dives = 0
    for code in sorted(set(tag[add])):
        keys = np.flatnonzero(tag == code)
        assert np.all(np.diff(t[keys]) == 60)
        edge = np.diff(np.r_[False, ~(d[keys] < 15), False].astype(int))
        for i,j in zip(np.flatnonzero(edge==1),np.flatnonzero(edge==-1),strict=True):
            dive = keys[i:j]
            if add[dive].sum() >= 5:
                skip[dive] = True
                dives += 1
                counts[code] += 1
                positives = int((x[dive] > 0).sum())
                if positives == 0:
                    empty[dive] = True
                    counts["empty"] += 1
                else:
                    partial.append((len(dive),positives,int(add[dive].sum())))
        adapter = types.SimpleNamespace(tab={code:(t[keys],d[keys])}, lost=lambda _:add[keys])
        np.testing.assert_array_equal(scope["hit_dives"](adapter,code),skip[keys])
    assert counts == {"sw19_244a":6, "sw19_255b":6, "empty":10}
    assert partial == [(53,2,25),(48,3,17)]
    print("empty, extra partial (length, original, added)",counts["empty"],partial)
    print("added, added on baseline, omitted dives and baseline minutes",
          int(add.sum()), int(sum(add & keep)), dives, int(sum(skip & keep)))
    variants = {}
    for policy in ("filled", "original", "dropped", "empty-only"):
        tags = {}
        for pair in m.TEST.values():
            for code in pair:
                mask = keep & ~skip if policy == "dropped" else keep
                if policy == "empty-only":
                    mask = keep & ~empty
                flag = np.where(add, 1., x) if policy=="filled" else x
                ii = np.flatnonzero(tag=="sw19_"+code)
                ii = ii[np.argsort(t[ii])]
                assert len(ii) and (np.diff(t[ii]) == 60).all()
                assert np.isin(flag[ii][np.isfinite(flag[ii])], [0.,1.]).all()
                tags[code] = m.Tag(rnames[ii], t[ii], d[ii], f[ii], flag[ii],
                                   mask[ii] & np.isfinite(d[ii]), mask[ii])
        rows = m.select(tags,m.TEST)
        for rec in rows:
            a = tags[rec["a"]]
            k, = np.flatnonzero(a.row == rec["last"])
            bits = a.buzz[k-4:k+1]
            assert len(bits)==5 and bits.sum()==rec["x"]
            rec["bits"] = bits
            b = tags[rec["b"]]
            i = rec["index"]
            assert 30 <= b.time[i]-a.time[k]-60 < 90
            assert rec["y"] == sum(b.depth[i+1:i+16] <= 10)
        variants[policy] = rows
    return m, variants


def fit(m, rows):
    pred = []
    for held in m.TEST:
        train = [r for r in rows if r["group"] != held]
        test = [r for r in rows if r["group"] == held]
        count = Counter(r["group"] for r in train)
        assert test and len(count) == 3
        weights = np.array([1/(3*count[r["group"]]) for r in train])
        y = m.column(train, "y")
        avg = weights@y
        def solve(keys):
            A = np.array([[r[k] for k in keys] for r in train+test], float)
            A = A[:, np.ptp(A[:len(train)],axis=0)>0]
            A -= weights@A[:len(train)]
            A /= np.sqrt(weights@(A[:len(train)]**2))
            U, V = A[:len(train)], A[len(train):]
            beta = np.linalg.solve((U.T*weights)@U+.2*np.eye(U.shape[1]),
                                   (U.T*weights)@(y-avg))
            aug = np.vstack([U*np.sqrt(weights[:,None]), np.sqrt(.2)*np.eye(U.shape[1])])
            check = np.linalg.lstsq(aug, np.r_[(y-avg)*np.sqrt(weights),np.zeros(U.shape[1])],
                                    rcond=None)[0]
            np.testing.assert_allclose(check,beta,rtol=0,atol=1e-10)
            return avg+V@beta
        own = solve(m.OWN)
        base = solve(m.JOINT+["x"])
        parent = m.predict(train,test)
        np.testing.assert_allclose(own.clip(0,15), [p["self"] for p in parent], atol=1e-10, rtol=0)
        for r, o, v in zip(test,own,base,strict=True):
            pred.append(dict(r,own_pred=o,raw=v,avg=avg))
    return pred

def design(flags):
    # Each column corresponds to one centered unit jump.
    F = np.array([[int(k>j) for j in range(4)] for k in range(5)],float)
    return flags@(F-F.mean(axis=0))


def vertices(raw,y,C):
    basis = np.eye(4)
    V = [*basis, np.ones(4)]
    H = [0.,0.,0.,0.,1.]
    for r,t,c in zip(raw,y,C):
        if np.allclose(c,0,atol=1e-12):
            continue
        lo, hi = min(0,c.min())-1e-10, max(0,c.max())+1e-10
        for split in sorted(set([0.,t,15.])):
            if lo <= r-split <= hi:
                V.append(c)
                H.append(r-split)
    V,H = np.array(V),np.array(H)
    subsets = combinations(range(len(H)),4)
    found = []
    while batch := list(islice(subsets,16000)):
        idx = np.asarray(batch)
        A, b = V[idx],H[idx]
        # Coefficients are multiples of 1/5, so nonzero |det| >= 1/625.
        keep = np.abs(np.linalg.det(A)) > 1e-5
        if not keep.any():
            continue
        pts = np.linalg.solve(A[keep], b[keep,:,None])[:,:,0]
        good = (pts.min(axis=1) >= -1e-9) & (pts.sum(axis=1) <= 1+1e-9)
        if good.any():
            found.append(pts[good])
    pts = np.vstack(found).clip(0,1)
    pts /= np.maximum(1.,pts.sum(axis=1))[:,None]
    assert np.min(np.linalg.norm(pts,axis=1)) < 1e-10
    return len(H),pts


def grid():
    return np.array([(a,b,c,d) for a in range(21) for b in range(21-a)
                     for c in range(21-a-b) for d in range(21-a-b-c)],float)/20


def fmt(values):
    return " ".join(f"{v:.8f}" for v in values)


def compare(m, policy, cases, verify=None):
    p = fit(m,cases)
    y, raw, own, constant = (m.column(p,k) for k in ("y","raw","own_pred","avg"))
    g = np.array([r["group"] for r in p])
    flags = np.stack([r["bits"] for r in p])
    C = design(flags)
    lin = np.full(4,.25)
    np.testing.assert_allclose(C@lin,flags@np.arange(-.5,.51,.25),atol=1e-12)
    single = np.stack([(g==k)/(g==k).sum() for k in m.TEST])
    primary = single.mean(axis=0)
    omit = (4*primary-single)/3
    W = np.vstack([primary,single,omit])
    np.testing.assert_allclose(W.sum(axis=1),1)
    assert np.all(W > -1e-12)
    sub = ["macro",*m.TEST,*["drop-"+k for k in m.TEST]]
    err = abs(raw.clip(0,15)-y)
    def gain(D):
        pred = np.clip(raw[None,:]-D@C.T, 0, 15)
        return (err-np.abs(pred-y))@W.T
    def maxgain(pts):
        best = np.full(len(W), -np.inf)
        arg = np.zeros((len(W),4))
        for i in range(0,len(pts),4000):
            cand = pts[i:i+4000]
            loss = gain(cand)
            selection = np.argmax(loss,axis=0)
            val = loss[selection,np.arange(len(W))]
            take = val > best
            arg[take] = cand[selection[take]]
            best[take] = val[take]
        return best,arg
    ncuts,V = vertices(raw,y,C)
    best,D = maxgain(V)
    gridbest,_ = maxgain(grid())
    bound = W@np.abs(C).sum(axis=1)/20
    assert (best+1e-9 >= gridbest).all() and (best <= gridbest+bound+1e-9).all()
    weights = np.column_stack([np.zeros(len(D)), np.cumsum(D,axis=1)])
    weights -= weights.mean(axis=1)[:,None]
    direct = np.abs(np.clip(raw-weights@flags.T,0,15)-y)
    np.testing.assert_allclose(np.sum((err-direct)*W,axis=1),best,rtol=0,atol=1e-10)
    linear = gain(lin[None,:])[0]
    print(policy, "n, cuts and feasible intersections",len(y),ncuts,len(V))
    print("group n nonconstant linear-nonzero")
    for k in m.TEST:
        keep = g==k
        print(k,int(sum(keep)),int(sum(np.ptp(flags[keep],axis=1)>0)),
              int(sum(abs(C[keep]@lin)>1e-10)))
    print("losses count own mean fixed best",
          fmt([primary@err, primary@abs(own.clip(0,15)-y),primary@abs(constant-y),
               primary@err-linear[0],primary@err-best[0]]))
    print("objective fixed-gain oracle-gain grid-best allowance")
    for i, name in enumerate(sub):
        print(name,fmt([linear[i],best[i],gridbest[i],bound[i]]))
    print("macro winner w",fmt(weights[0]))
    print("at macro winner per-group gains",fmt(gain(D[:1])[0,1:5]))
    optimal = primary@err-best[0]
    print("possible in isolation .05, beat B, beat constant, help 241",
          bool(best[0]>=.05-1e-9), bool(optimal<primary@abs(own.clip(0,15)-y)-1e-9),
          bool(optimal<primary@abs(constant-y)-1e-9), bool(best[1]>1e-9))
    if verify is not None:
        for k,w,v in zip(sub,W,best):
            val,d = verify(raw,y,flags,w.clip(0))
            assert np.min(d)>=-1e-7 and sum(d)<=1+1e-7
            actual = w@(err-np.abs(np.clip(raw-C@d,0,15)-y))
            np.testing.assert_allclose([val,actual],v,rtol=0,atol=1e-7)
        print("second solver agrees on",len(W),"maxima")


def main(path, libs=None, verify=None):
    assert __debug__
    m, variants = archive(path,libs)
    def key(rec):
        return (rec["group"],rec["b"],rec["row"])
    original = {key(r):r for r in variants["original"]}
    for policy, cases in variants.items():
        assert len({key(r) for r in cases}) == len(cases)
        delta = Counter()
        for row in cases:
            prior = original[key(row)]
            assert prior["y"]==row["y"] and prior["last"]==row["last"]
            if prior["own"]!=row["own"]:
                delta["B_count"] += 1
            if prior["x"]!=row["x"]:
                delta["A_count"] += 1
        print(policy, "vs original removed, A and B count changes",
              len(original)-len(cases),delta["A_count"],delta["B_count"])
        compare(m,policy,cases,verify)


if __name__ == "__main__":
    main(*sys.argv[1:])
