"""Audit all published trials after the first unexpected flag discrepancy."""
from collections import Counter
from inputs import read, counts3


def audit():
    old,new = (read(n) for n in ("plants-near.csv.gz","near-replay.csv.gz"))
    assert len(old)==len(new)==5000
    print("flag spellings",sorted({a["told_apart"] for a in old}),sorted({b["pair"] for b in new}))
    stats, changed, migrations = Counter(),Counter(),Counter()
    changed_rows = []
    oldrates, newrates, denominator = Counter(),Counter(),Counter()
    status = Counter()
    for lineno,(a,b) in enumerate(zip(old,new,strict=True),2):
        assert (a["encounter"],a["lag"]) == (b["encounter"],b["lag"])
        assert a["told_apart"] in ("0","1") and b["pair"] in ("","0","1")
        start = min(2,int(float(a["lag"])))
        denominator[start]+=1
        p,q = int(a["told_apart"]),int(b["pair"] == "1")
        oldrates[start]+=p
        newrates[start]+=q
        i,j = (None if b[name]=="" else int(b[name]) for name in ("row_first","row_planted"))
        assert all(z is None or 0<=z<int(b["rows"]) for z in (i,j))
        flags = (int(a["earlier_found"]),int(a["later_found"]),p)
        after = (int(i is not None),int(j is not None),q)
        assert p<=min(flags[:2]) and q<=min(after[:2])
        distinct = i is not None and j is not None and i!=j
        assert bool(b["pair"]) == distinct
        assert bool(b["lag_found"]) == bool(b["degrees"]) == distinct
        if not distinct:
            reason = ("neither matched" if i is None and j is None else
                      "first coda not matched" if i is None else
                      "planted coda not matched" if j is None else "both in one row")
            assert not q and b["end"]==reason
        elif not q:
            assert b["end"] in ("pulses not told apart","same rhythm","4 degrees or more")
        else:
            assert b["end"].startswith("a pair, ")
            val = float(b["lag_found"])
            found = min(3,int(abs(val)))
            category = ("0 to 1 s","1 to 2 s","2 to 3 s","later").index(b["end"].split(", ")[-1])
            migrations[start,found]+=1
            stats["reversed"]+=val<0
            stats["changed-second"]+=start!=found
            stats["different-category"]+=category!=found
            stats["different-sign"]+=(val<0)!=("reversed" in b["end"])
        stats["at-three"] += a["lag"]=="3.0000"
        stats["angles-at-least-4-as-printed"] += distinct and float(b["degrees"])>=4
        status[b["end"]]+=1
        if flags!=after:
            changed_rows.append((lineno,b["encounter"],a["lag"],flags,after,b["degrees"],b["end"]))
            for name,x,y in zip(("first","second","pair"),flags,after,strict=True):
                if x!=y:
                    changed[name,start,x,y]+=1
    print("aligned trials",len(new),"unique encounter-lag keys",len({(b["encounter"],b["lag"]) for b in new}))
    print("inputs, old, replay",*[tuple(c[k] for k in range(3)) for c in (denominator,oldrates,newrates)])
    print("flag mismatches by input second and direction",sorted(changed.items()))
    print("different rows",len(changed_rows),"CSV lines, group, lag, old and new flags, angle, end")
    for row in changed_rows:
        print(*row)
    print("summary",sorted(stats.items()))
    print("by planted second, recovered columns at 0,1,2,3 or more")
    for t in range(3):
        print(t,*(migrations[t,f] for f in range(4)))
    print("failures",sorted((k,v) for k,v in status.items() if not k.startswith("a pair,")))
    assert sum(migrations.values())==sum(newrates.values())
    rows=read("cases.csv")
    keys = {(r["encounter"],r["recorder"],r["recording"],r["later"]) for r in rows}
    z=[(r["encounter"],r["recorder"],r["recording"],r["later"],int(float(r["lag"])))
       for r in rows if 0<=float(r["lag"])<3]
    print("field records, later rows, groups, occupied, raw",len(rows),len(keys),len({s[0] for s in keys}),
          counts3(set(z)),counts3(z))


if __name__=="__main__":
    audit()
