"""Reconstruct the S148M reference without looking at any audit flags."""
from datetime import date, timedelta
import sys

import numpy as np

from minutes import early
from drift_oracle import find


def day(tag):
    return date(2000+int(tag[2:4]),1,1)+timedelta(days=int(tag[5:8])-1)


def groups(dates):
    ordered = sorted(set(dates))
    return len(ordered),int(bool(ordered))+sum((b-a).days>3 for a,b in zip(ordered,ordered[1:]))


def roster(v,limit):
    tag,utc,t,z,p = v
    # Edge i marks the interval joining row i to row i+1.
    adj = (tag[:-1]==tag[1:]) & np.isclose(np.diff(t),60)
    shallow = (z>=1)&(z<=50)
    steep = shallow & (np.abs(p)>=limit)
    edge = adj & steep[:-1] & steep[1:] & (p[:-1]*p[1:]>0) & (np.abs(np.diff(z))<=6)
    transitions = np.diff(np.r_[0,edge.astype(int),0])
    spans = list(zip(np.flatnonzero(transitions==1),np.flatnonzero(transitions==-1)))
    # Spans now include both endpoint rows.
    banned = np.zeros(len(t),dtype=bool)
    for a,b in spans:
        banned[max(0,a-1):b+2] = True
    usable = shallow & np.isfinite(p) & ~steep & ~banned
    available = 1+np.flatnonzero(adj & usable[:-1] & usable[1:])
    def assign(wanted):
        pool = available
        result = []
        for i in wanted:
            if not 0<i<len(tag) or not adj[i-1]:
                continue
            mask = ((tag[pool]==tag[i]) & (abs(z[pool]-z[i])<=5) &
                    (abs(z[pool-1]-z[i-1])<=5))
            if mask.any():
                q = pool[mask]
                c = q[np.argmin(abs(q-i))]
                result.append((int(i),int(c)))
                pool = pool[abs(pool-c)>1]
        return result
    return spans, assign(a for a,b in spans), assign(b+1 for a,b in spans)


def checked(path,show=False):
    v = early(path)
    tag,utc,elapsed,z,pitch = v
    result = {}
    for tilt,expected in [(60,(67,9,18,7,21,7)),(70,(65,9,22,7,24,7))]:
        r = roster(v,tilt)
        alt = find(tag,elapsed,z,pitch,tilt)
        assert all(list(a)==list(b) for a,b in zip(r,alt)) and len(alt)==3
        sizes = tuple(number for pack in r for number in
                      (len(pack),len({day(tag[i]) for i,j in pack})))
        assert sizes==expected,sizes
        if show:
            print(tilt,"drifts/dates starts/dates ends/dates",*sizes)
        for label,pack in zip(("start","end"),r[1:]):
            assert len(set(c for i,c in pack))==len(pack)
            for i,c in pack:
                assert len({tag[t] for t in (i-1,i,c-1,c)})==1
                assert abs(i-c)>=2
            result[tilt,label]=pack
    if show:
        print("Independent drift and control indices agree. No archive flags used.")
    return v,result


if __name__=="__main__":
    checked(sys.argv[1],True)
