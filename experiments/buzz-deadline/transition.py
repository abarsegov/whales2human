"""Resolve the one observed sign discontinuity before measuring any mixed designs."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import model as m
import primary as p
import independent as alt


def gate(show=False):
    tracks, _ = m.replay()
    inputs = {k:v._asdict() for k,v in tracks.items()}
    both = []
    for g,ref in ((18800,-.14894),(18801,.10950)):
        panel = m.select(tracks,g)[0]
        second = alt.make(inputs,g)
        assert panel.keys()==second.keys()
        assert len(panel)==1847 and sum(q[4][1] for q in panel.values())==739
        for i,(d,b,t,x,y) in panel.items():
            record = second[i]
            assert (d,b,t)==record[:3] and np.array_equal(y,record[4])
            assert np.max(np.abs(x-record[3]))<1e-12
        pred = m.predict(panel)
        independent = alt.predict(second)
        assert max(np.max(np.abs(pred[i]-independent[i])) for i in panel)<1e-8
        loss = m.by_date(panel,pred).mean(0)
        save = p.savings(loss)
        assert abs(save[0]-ref)<.00001
        if show:
            print(g,len(panel),"recent and older %",*(f"{q:+.7f}" for q in save))
        both.append(panel)
    l,r = both
    exits,entries = l.keys()-r.keys(),r.keys()-l.keys()
    assert all(l[i][1]=="182a" for i in exits)
    assert all(r[i][1]=="182a" for i in entries)
    x,z = p.matched(l,r)
    moved = set()
    for i in x:
        a,b = x[i][3],z[i][3]
        assert np.array_equal(a[8:16],b[8:16])
        if x[i][1]=="182a":
            assert a[-1]==18.8 and b[-1]==78.8
            moved.add(i)
        else:
            assert np.array_equal(a,b)
    assert moved
    if show:
        print("exits",len(exits),"entries",len(entries),"common",len(x),"changed",len(moved))
        print("A 182b to B 182a. All others identical on both input sets.")
        for data in (x,z):
            other = [a[3][-1] for a in data.values() if a[0]!="182"]
            lag = data[min(moved)][3][-1]
            print("age",lag,"training min/max",min(other),max(other),"outside",not min(other)<=lag<=max(other))
    return l,x,z,r


if __name__ == "__main__":
    gate(True)
