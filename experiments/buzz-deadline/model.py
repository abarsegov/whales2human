"""Deadline audit of the fixed #3404 / #4563 forecast. Times are integer ms."""
import ast
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

PIN = "7975f76d18dd620d8624bb677755d446af6904b6"
CODE = {
    "paired-online.py": "ba7378ca4764db1dea9c3e9c6a32e3c21244e95bafad02dc216a055e5239a676",
    "paired-effort.py": "18acb633a670b18a8745b88fb90b8d2daaa80a2697abd79480486137f9edb106",
}
MIN = 60000
SETS = ("199a 199b 199c","182a 182b","186a 186b","244a 245a","255b 255c","259a 259b")
DATES = [q[:3] for q in SETS]


def parent():
    # Run reviewed, hash-pinned code. The argument to this script is the
    # S2648R v1 path. The original decoder checks the full-file digest.
    with TemporaryDirectory(dir=Path.cwd()) as temp:
        for leaf,digest in CODE.items():
            raw = subprocess.check_output(["git","show",f"{PIN}:experiments/{leaf}"])
            assert sha256(raw).hexdigest() == digest
            (Path(temp)/leaf).write_bytes(raw)
        with redirect_stdout(StringIO()):
            return runpy.run_path(str(Path(temp)/"paired-online.py"))


def directions():
    for name in SETS:
        tags = name.split()
        for a,b in zip(tags,tags[1:]+tags[:1]):
            yield name[:3],a,b


def measured(track,i):
    if i < 5:
        return None
    w = slice(i-5,i)
    z = track.depth[i-5:i+1]
    y = track.effort[w]
    s = track.strokes[w]
    if not (z[-1] >= 100 and track.valid[w].all() and np.all(y>0)
            and np.all(s>=0) and np.isfinite(np.r_[z,y,s]).all()):
        return None
    logy = np.log(y)
    return [z[-1],z[-1]-z[-2],z[-1]-z[0],logy[-1],logy.mean(),s[-1],s.mean()]


def select(tracks, guard):
    """Last eligible time boundary first, then quality screen without fallback."""
    result, reasons = {}, {}
    for d,a,b in directions():
        A,B = tracks[a],tracks[b]
        stop = min(A.stop,B.stop)
        counts = reasons[b] = Counter()
        for i,t in enumerate(B.time):
            if t >= stop:
                counts["protocol"] += 1
                continue
            j = int(np.searchsorted(A.time,t-guard,side="right"))-1
            if j < 0 or t-guard-A.time[j] >= MIN:
                counts["alignment"] += 1
                continue
            boundary = A.time[j]
            assert guard <= t-boundary < guard+MIN
            ha,hb = measured(A,j),measured(B,i)
            if ha is None or hb is None:
                counts["history/depth"] += 1
                continue
            recent = (A.end > t-75000) & (A.end <= t-15000)
            old = (A.end > t-255000) & (A.end <= t-195000)
            both = recent | old
            # All tested A completions precede t. B events must have ended.
            if any(np.any((B.end <= t) & (np.abs(B.end-A.end[k]) <= 1000) &
                          (np.abs(B.start-A.start[k]) <= 1000)) for k in np.flatnonzero(both)):
                counts["copy"] += 1
                continue
            ca = np.sum((A.end > boundary-5*MIN) & (A.end <= boundary) & ~both)
            cb = np.sum((B.end > t-5*MIN) & (B.end <= t))
            x = np.array([*ha, ca, *hb, cb, abs(ha[0]-hb[0]), (t-boundary)/1000])
            mark = int(recent.any())
            if t+MIN>stop or not B.valid[i] or not 0 < B.effort[i] < np.inf:
                counts["lost"+str(mark)] += 1
                continue
            counts["score"+str(mark)] += 1
            row = int(B.row[i])
            assert row not in result
            result[row] = (d,b,int(t),x,np.array([np.log(B.effort[i]),mark,int(old.any())]))
    return result,reasons


def predict(data):
    """History, two rates, and three final predictions in each recipient row."""
    if {v[1] for v in data.values()} != {b for _,_,b in directions()}:
        raise ValueError("missing direction")
    ids = list(data)
    dates, tags, times, x, y = map(np.asarray,zip(*data.values()))
    out = np.empty((len(y),6))
    for d in DATES:
        test = dates==d
        train = x[~test]
        scale = train.std(axis=0)
        scale[np.ptp(train,axis=0)==0] = 1
        z = (x-train.mean(0))/scale
        mu = y[~test].mean(0)
        beta = np.linalg.solve(z[~test].T@z[~test]+10*np.eye(x.shape[1]),
                               z[~test].T@(y[~test]-mu))
        out[test,:3] = z[test]@beta+mu
    out[:,1:3] = out[:,1:3].clip(0,1)
    for tag in sorted(set(tags)):
        stream = np.flatnonzero(tags==tag)
        stream = stream[np.argsort(times[stream])]
        assert np.all(np.diff(times[stream]) >= MIN)
        base = np.c_[np.ones(len(stream)),out[stream,1:3]]
        for col in range(3):
            design = np.c_[base,y[stream,col]] if col else base
            g = 10*np.eye(design.shape[1])
            h = np.zeros(len(g))
            for ix, v in zip(stream,design):
                out[ix,3+col] = out[ix,0]+v@np.linalg.solve(g,h)
                g += np.outer(v,v)
                h += v*(y[ix,0]-out[ix,0])
    assert np.isfinite(out).all()
    return dict(zip(ids,out))


def by_date(data, pred):
    result = []
    for d in DATES:
        errors = np.array([pred[i][3:]-r[4][0] for i,r in data.items() if r[0]==d])
        result.append((errors**2).mean(axis=0))
    return np.array(result)


def replay(show=False):
    src = parent()
    tracks = src["tracks"]
    data,reasons = select(tracks,0)
    for line in src["out"].getvalue().splitlines():
        if line.startswith("counts "):
            _,_,a,b,n,dic = line.split(maxsplit=5)
            assert Counter(ast.literal_eval(dic)) == reasons[b]
            assert sum(reasons[b].values()) == int(n)
    with redirect_stdout(StringIO()):
        listed = list(src["model"]["cases"](tracks,0,src["model"]["GROUPS"]))
    assert [int(q[1]) for q in listed] == list(data)
    for d,i,x,y in listed:
        assert data[i][0]==d
        np.testing.assert_allclose(np.concatenate(data[i][3:]),np.r_[x,y],atol=1e-12,rtol=0)
    assert len(data)==1847 and sum(r[4][1] for r in data.values())==740
    pred = predict(data)
    for stream in src["streams"].values():
        for _,i,_,_,_,base,_,_,q,p in stream:
            np.testing.assert_allclose(pred[i][:3],[base,q,p],atol=1e-10,rtol=0)
    for d in DATES:
        for (tag,i,mark),loss in zip(src["locators"][d],src["losses"][d]):
            assert data[i][1]==tag and data[i][4][1]==mark
            np.testing.assert_allclose((pred[i][3:]-data[i][4][0])**2,loss[1:4],atol=1e-10,rtol=0)
    means = by_date(data,pred)
    np.testing.assert_allclose(means.mean(0),[.11035869,.11053437,.11061363],atol=5.1e-9,rtol=0)
    if show:
        print("Parent",PIN)
        print("Verified 13 streams, 1847 targets, all features, marks, date fits and row losses")
        print("Counts",sorted(sum(reasons.values(),Counter()).items()))
        print("group n recent adapted recent_MSE older_MSE")
        for d,loss in zip(DATES,means):
            part = [r[4] for r in data.values() if r[0]==d]
            print(d,len(part),int(sum(y[1] for y in part)),*(f"{z:.9f}" for z in loss))
        print("mean",*(f"{z:.9f}" for z in means.mean(0)))
    return tracks,data


if __name__ == "__main__":
    replay(True)
