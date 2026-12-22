"""Which part of the duration comparison contributes to a forecast?"""
from collections import Counter
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("rank",Path(__file__).with_name("role_rank.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def predictions(seq):
    for i in range(len(seq)-1):
        r = m.opening(seq,i)
        if not r or r.latest is None or r.target is None:
            continue
        a,b = seq[i:i+2]
        earlier = [k for k in reversed(seq[:i]) if k.valid and k.t+k.length<=a.t and k.size==a.size]
        olda,oldb = [next(k.length for k in earlier if k.role==call.role) for call in (a,b)]
        old = m.sign(olda-oldb)
        fresh_a = m.sign(a.length-oldb)
        fresh_b = m.sign(olda-b.length)
        both = m.sign(a.length-b.length)
        assert old==r.latest and both==r.rank
        yield r,(old,fresh_a,fresh_b,both,1,-1)


def date_scores(rows):
    groups = {}
    for r,p in rows:
        values = [m.point(v,r.target) for v in p]
        groups.setdefault(r.day,[]).append(values)
    return {d:tuple(map(m.mean,zip(*v))) for d,v in groups.items()}


def summarize(label,rows,detail=False):
    dates = date_scores(rows)
    vals = m.means(dates)
    old,a,b,both,pa,pb = vals
    print(label,len(rows),len(dates),m.numbers(vals+(both-a,both-b)))
    if not detail:
        return
    ab = (a-old+both-b)/2
    ba = (b-old+both-a)/2
    assert abs(ab+ba-(both-old))<1e-12
    print("Mean marginal contribution of A, B, total",m.numbers([ab,ba,both-old]))
    for ix,partial in ((1,"only A"),(2,"only B")):
        diffs = [(v[3]-v[ix]) for v in dates.values()]
        leave = [m.mean(diffs[:k]+diffs[k+1:]) for k in range(len(diffs))]
        changes = Counter()
        for r,p in rows:
            if p[3]==p[ix]:
                changes["same"]+=1
            else:
                gap = m.point(p[3],r.target)-m.point(p[ix],r.target)
                changes["help" if gap>0 else "hurt" if gap<0 else "tie"] += 1
        print("Both vs",partial,"date deletion range",m.numbers([min(leave),max(leave)]),
              "prediction differences",len(rows)-changes["same"],dict(sorted(changes.items())))
    print("Positive/zero/negative dates for adding B then for adding A",
          *[tuple(sum(int((v[3]>v[ix])-(v[3]<v[ix])==k) for v in dates.values()) for k in [1,0,-1])
            for ix in (1,2)])


def run(csvpath,folder):
    files = m.read(csvpath,folder)
    for source in ("S01","S04"):
        runs,base = m.known(source,files[source])
        clean = [p for seq in runs for p in predictions(seq)]
        raw = [p for seq in files[source].values() for p in predictions(seq)]
        full = [(r,p) for r,p in clean if r.full]
        assert [r for r,p in full]==[r for r in base if r.full and r.latest is not None and r.target is not None]
        expected = {"S01":(468,495,645,.786347,.035980),"S04":(28,29,29,.738095,.107143)}
        a,b,c,score,gain = expected[source]
        assert (len(full),len(clean),len(raw))==(a,b,c)
        old,_,_,both,_,_ = m.means(date_scores(full))
        assert round(both,6)==score and round(both-old,6)==gain
        print("Group, cases, dates, old, only A, only B, both, always A, always B, both-A, both-B")
        summarize("full",full,True)
        for i in range(6):
            summarize("offset"+str(i),[(r,p) for r,p in full if r.phase==i])
        summarize("include_tails",clean)
        summarize("whole_file",raw)
    print("Prior and reference comparisons passed")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
