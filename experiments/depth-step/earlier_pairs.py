"""FL35. Freeze all earlier unordered peer edges, retaining their focal orientations."""
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prefix import C3, C15, attached, build, frozen_hash, stamp_key


@dataclass
class Trial:
    key: tuple
    day: str
    block: str
    links: tuple
    x: object
    y: object
    labels: dict = field(default_factory=dict)

    @property
    def measured(self):
        return any(self.labels.values())

    @property
    def pair(self):
        return self.key[1], *self.key[-2:]


def collect(cases):
    assert len(cases)==438
    locked = frozen_hash(cases)
    assert "preselection "+locked in (HERE/"prefix.txt").read_text().splitlines()
    counts, rows, pairs = Counter(), {}, {}
    for e,(a,b,u,t),r,edges,x,y in cases:
        ok, i, m = r["y"] is not None, r["b"], r["m"]
        assert b==r["file"] and t==60*(m+1)
        rowkey = e,stamp_key(r)
        assert rowkey not in rows
        rows[rowkey] = (ok,r["peers"],{})
        counts[e,ok,"total"]+=1
        links = edges[0]
        if i not in links:
            continue
        for j in r["peers"]:
            if j not in links or np.dot(links[i].axis,links[j].axis)>C15:
                continue
            lo,hi = sorted((i,j))
            key = e,b,m,lo,hi
            both = links[lo],links[hi]
            assert lo<hi and set(both[0].used).isdisjoint(both[1].used)
            if key not in pairs:
                pairs[key] = Trial(key,r["day"],r["block"],both,x,y)
            p = pairs[key]
            assert (p.day,p.block,p.links)==(r["day"],r["block"],both)
            assert p.x is x and p.y is y and i not in p.labels
            p.labels[i] = ok
            rows[rowkey][2][j]=key
        assert len(rows[rowkey][2])==attached(r,links)
        counts[e,ok,"edge"]+=bool(rows[rowkey][2])
    for e,ok,n,k in [(False,True,171,65),(False,False,48,18),
                     (True,True,171,18),(True,False,48,8)]:
        assert counts[e,ok,"total"]==n and counts[e,ok,"edge"]==k
    return dict(sorted(pairs.items())),rows


def compatible(p,q):
    return all(np.dot(a.axis,b.axis)>C3 and abs(a.twice-b.twice)<=30000
               for a,b in zip(p.links,q.links,strict=True))


def digest(pairs):
    data = []
    for key,p in sorted(pairs.items()):
        meta = "|".join(map(str,(*key,p.day,p.block)))
        labels = ",".join(f"{i}:{int(v)}" for i,v in sorted(p.labels.items()))
        fixed = ["%d," % link.twice + ",".join(f"{v:.12f}" for v in link.axis)
                 for link in p.links]
        data.append("|".join([meta,labels,*fixed])+"\n")
    return hashlib.sha256("".join(data).encode()).hexdigest()


def main():
    pairs,rows = collect(build())
    print("locked pairs",digest(pairs))
    print("echo measured rows linkedRows edges unique mixed reciprocal files dates blocks distinctTrackPairs")
    for e in (False,True):
        for ok in (True,False):
            r = [z for (echo,k),z in rows.items() if echo==e and z[0]==ok]
            u = [p for key,p in pairs.items() if key[0]==e and p.measured==ok]
            print(int(e),int(ok),len(r),sum(bool(x[2]) for x in r),sum(len(x[2]) for x in r),
                  len(u),sum(len(set(p.labels.values()))==2 for p in u),
                  sum(len(p.labels)==2 for p in u),len({p.key[1] for p in u}),
                  len({p.day for p in u}),len({p.block for p in u}),len({p.pair for p in u}))
            print("block counts",dict(sorted(Counter(p.block for p in u).items())))
    for ok in (True,False):
        overlap = [(p,pairs[(True,*k[1:])]) for k,p in pairs.items() if not k[0]
                   and p.measured==ok and (True,*k[1:]) in pairs]
        assert all(p.labels==q.labels for p,q in overlap)
        print("measured",int(ok),"shared",len(overlap),"compatible",
              sum(compatible(p,q) for p,q in overlap))


if __name__=="__main__":
    main()
