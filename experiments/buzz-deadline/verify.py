"""Check prediction times, gates, and all outputs against a second implementation."""
from pathlib import Path
from types import SimpleNamespace
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import model as m
import primary as p
import independent as alt
import delays


def agree(data,other,name):
    assert data.keys()==other.keys(), (name,len(data),len(other))
    for row,r in data.items():
        a = other[row]
        assert r[:3]==a[:3] and np.array_equal(r[4],a[4])
        np.testing.assert_allclose(r[3],a[3],atol=1e-12,rtol=0)
    predictions = m.predict(data)
    check = alt.predict(other)
    assert set(predictions)==set(check)==set(data)
    assert max(np.max(np.abs(v-check[i])) for i,v in predictions.items()) < 1e-8
    print(name,len(data),"exact rows/labels, feature error <1e-12, forecast error <1e-8")


def boundaries():
    tracks = {}
    for n,(_,_,tag) in enumerate(m.directions()):
        raw = np.arange(16)
        tracks[tag] = SimpleNamespace(time=raw*m.MIN,depth=raw+120.,effort=raw+1.,
            strokes=raw*0.,valid=raw>=0,stop=np.inf,row=n*100+raw,
            start=np.array([],dtype=int),end=np.array([],dtype=int))
    A,B = tracks["182a"],tracks["182b"]
    A.time -= 15000
    t = int(B.time[10])
    idx = B.row[10]
    A.end = t-np.array([255000,195000,75000,15000])
    A.start = A.end-500
    def select(g):
        return m.select(tracks,g)[0][idx]
    first = select(15000)
    assert first[3][-1]==15 and first[3][7]==2
    assert np.array_equal(first[4][1:],[1,1])
    assert select(15001)[3][-1]==75
    assert select(75000)[3][-1]==75
    A.effort[10:] *= 100
    A.strokes[10:] += 500
    A.depth[11:] = 0
    A.end = np.r_[A.end,t-7000,t+50000]
    A.start = np.r_[A.start,t-18000,t+30000]
    changed = select(15000)
    assert np.array_equal(first[3],changed[3]) and np.array_equal(first[4],changed[4])
    A.valid[9] = False
    assert idx not in m.select(tracks,15000)[0]
    assert idx in m.select(tracks,15001)[0]
    print("Guard ties, completion-window edges, unfinished observations and no fallback passed")


def controls():
    # Balanced 3-bit cycles give a nonconstant outcome with zero mark
    # contrast, then add a known response. Numerical controls, not power.
    for strength in (0.,1.):
        data = {}
        for d,_,tag in m.directions():
            for i in range(160):
                signal,old,noise = i%2,(i//2)%2,(i//4)%2
                y = .2*(noise-.5)+strength*(signal-.5)
                data[len(data)] = (d,tag,i*m.MIN,np.zeros(18),np.array([y,signal,old]))
        score = p.savings(p.fit(data).mean(0))
        if strength:
            assert score[0]>50 and score[0]>score[1]
        else:
            assert score[0]<1
        print("synthetic strength",strength,"recent / older %",*(f"{z:+.5f}" for z in score))


def verify(tracks):
    plain = {k:tr._asdict() for k,tr in tracks.items()}
    actual, expected = [],[]
    for g in (0,15000,75000):
        data = m.select(tracks,g)[0]
        compare = alt.make(plain,g)
        agree(data,compare,str(g))
        actual.append(data)
        expected.append(compare)
    for ix in (2,3):
        a = p.matched(*actual[:ix])
        b = p.matched(*expected[:ix])
        for j,(data,check) in enumerate(zip(a,b)):
            agree(data,check,f"common{ix}-{j}")
        if ix==3:
            # B-only built in the other reconstruction from the first endpoint.
            only = {k:(d,tag,t,x[8:16],y) for k,(d,tag,t,x,y) in b[0].items()}
            agree(delays.just_b(a[-1]),only,"common3-B")


if __name__ == "__main__":
    alt._smoke()
    boundaries()
    controls()
    verify(m.parent()["tracks"])
