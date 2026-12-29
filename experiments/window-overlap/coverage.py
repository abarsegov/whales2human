"""Exact intersection of candidate onset windows and requested tag-time spans."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import NEEDED, D, S, reconstruct, request, ticks


def union(parts):
    merged = []
    for a,b in sorted(parts):
        if merged and merged[-1][1] >= a:
            p,q = merged.pop()
            a,b = p,max(b,q)
        merged.append((a,b))
    return merged


def sec(n):
    return f"{D(n)/S:.9f}"


def amount(a,b,clips,s=0):
    return sum(max(0,min(b,y+s)-max(a,x+s)) for x,y in clips)


def extrema(windows,clips,bound):
    merged = union(clips)
    cuts = {p-q for w in windows for span in merged for p in w for q in span}
    if bound is not None:
        cuts = {k for k in cuts if abs(k)<=bound} | {-bound,bound}
    # Piecewise linear length and closed containment. Endpoints suffice.
    top = whole = 0
    for delta in sorted(cuts | {0}):
        values = [amount(a,b,merged,delta) for a,b in windows]
        top = max(top,sum(values))
        whole = max(whole,sum(z==b-a for z,(a,b) in zip(values,windows)))
    return top,whole


def sample(windows,queue):
    selected = [(ticks(r["start_s"]),ticks(r["end_s"]),r) for r in queue
                if r["date"]=="2015-03-02" and r["tag_hint"]=="sw15_061b"]
    groups = {"required":sorted(NEEDED),"other":sorted(set(windows)-NEEDED),"shortest":[9]}
    return selected,groups


def nominal(windows,panel,indices,strict):
    take = []
    for i in indices:
        a,b,rec = windows[i]
        clips = union((x,y) for x,y,r in panel if not strict or r["REC"] == rec)
        covered = amount(a,b,clips)
        take.append((covered==b-a, covered>0, covered, b-a-covered))
    return tuple(map(sum,zip(*take)))


def main(src,req):
    win = reconstruct(src)
    selected,groups = sample(win,request(req))
    print("list n_same_tag total_s label_mode set full hit covered_s uncovered_s")
    for col in ("B91","pair465","union"):
        panel = [(a,b,r) for a,b,r in selected if col=="union" or r[col]]
        spans = union((a,b) for a,b,_ in panel)
        size = sec(sum(b-a for a,b in spans))
        for strict in (False,True):
            for name,indices in groups.items():
                full,hit,covered,gap = nominal(win,panel,indices,strict)
                print(col,len(panel),size,"REC" if strict else "tag",name,full,hit,sec(covered),sec(gap))
    print("maxima separately, combined same tag. shift_limit set max_seconds max_full")
    for bound in (S//5,None):
        for name,idx in groups.items():
            z,n = extrema([win[i][:2] for i in idx],[(a,b) for a,b,_ in selected],bound)
            print("any" if bound is None else "0.2s",name,sec(z),n)


if __name__ == "__main__":
    main(*sys.argv[1:])
