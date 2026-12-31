"""Necessary distance bounds for a fixed planar reflection. SI distances reported in mm."""
from collections import defaultdict
import csv
from fractions import Fraction as Q
import hashlib
import io
import itertools
from math import ceil, floor, isqrt
from pathlib import Path
import sys

PINS = {"events":"b3fb8a1badef17a2122ff609ed9e291709ba9f1a",
        "reflections":"cb0dba6e28b8141ad7e7d45820ebe60f65e17ba3"}
SCALE = 10**10
PI_HI = Q(31415926536,10**10)


def read(folder,name):
    raw = (Path(folder)/(name+".tsv")).read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==PINS[name]
    rows = list(csv.DictReader(io.StringIO(raw.decode("ascii")),delimiter="\t"))
    assert len(rows)==len(set(r["id"] for r in rows))
    return rows


def inputs(folder):
    data = read(folder,"events")
    scenes = {r["id"]:r for r in read(folder,"reflections")}
    assert len(data)==29 and len(scenes)==22
    assert set(scenes)=={r["id"] for r in data if r["phase"]=="parent"}
    assert {r["phase"] for r in data}=={"parent","forward"}
    assert sum((r["donor"]!="-") for r in scenes.values())==19
    assert len(set(r["file"] for r in data))==11
    for r in data:
        assert r["station"]==r["id"][0] and r["station"] in "AB"
    return data,scenes


def vector(row,key):
    v = [Q(row[key+k])*SCALE for k in "xyz"]
    assert all(x.denominator==1 for x in v)
    v = tuple(map(int,v))
    assert (SCALE-20)**2<=sum(x*x for x in v)<=(SCALE+20)**2
    return v


def bounds(row,local,deg,ms):
    prefix = "local" if local else "far"
    key = "t" if local else "p"
    gap = Q(abs(int(row[key+"1"])-int(row[key+"2"])),16)  # ms
    lo = max(0,gap*100/101-Q(2*ms*100,99))
    hi = (gap+2*ms)*100/99
    x,y = (vector(row,prefix+k) for k in "12")
    # Normalizing either nominal ray moves it by <=20/SCALE.
    # Unit-vector chord from angular uncertainty is at most the angle in radians.
    chord = isqrt(sum((a-b)**2 for a,b in zip(x,y)))
    sine = Q(chord-40,2*SCALE) - deg*PI_HI/180
    low = floor(1400*lo/2)
    high = ceil(1600*hi/(2*sine)) if sine>0 else float("inf")
    assert 0<=low<=high
    return low,high


def rectangle(row,deg,ms):
    return tuple(bounds(row,s==row["station"],deg,ms) for s in "AB")


def test_scene(row,scene,box):
    # Check h^2 exactly from the printed point, image and microphones.
    z,x,w = map(Q,(scene["z"],scene["span"],scene["w"]))
    d2 = x*x+(w-z)**2
    assert d2>0
    for key,(lo,hi) in zip("ab",box if row["station"]=="A" else box[::-1],strict=True):
        rx,ry = Q(scene[key+"x"]),Q(scene[key+"y"])
        a2 = rx*rx+ry*ry+z*z
        b2 = (rx-x)**2+ry*ry+w*w
        assert b2>=a2
        h2 = (b2-a2)**2*1000000/(4*d2)
        assert lo**2<=h2<=hi**2,(row["id"],key,lo,hi,float(h2)**.5)
        print("plane",row["id"],key,"height_mm",isqrt(h2.numerator//h2.denominator),"in",lo,hi)


def max_depth(boxes):
    # A finite intersection contains the two largest lower endpoints.
    corners = itertools.product(*[sorted({b[k][0] for b in boxes}) for k in (0,1)])
    best = max(sum(all(lo<=z<=hi for z,(lo,hi) in zip(p,b,strict=True))
                   for b in boxes) for p in corners)
    # Independent test by subsets and pairwise compatibility.
    n = len(boxes)
    def fits(items):
        for a,b in itertools.combinations(items,2):
            for i in (0,1):
                if a[i][1]<b[i][0] or b[i][1]<a[i][0]:
                    return False
        return True
    check = max(k for k in range(1,n+1) if any(fits(s) for s in itertools.combinations(boxes,k)))
    assert best==check
    return best


def summarize(label,rows,deg=6,ms=4,verbose=False):
    groups = defaultdict(list)
    for row in rows:
        box = rectangle(row,deg,ms)
        groups[int(row["file"])].append((row,box))
        if verbose:
            print("interval",row["file"],row["id"],"A",*box[0],"B",*box[1])
    retained,conflicts,conflictfiles = 0,[],0
    dates = set()
    for file,values in sorted(groups.items()):
        days = {r["day"] for r,b in values}
        assert len(days)==1
        best = max_depth([b for r,b in values])
        retained += best
        start = len(conflicts)
        for (u,a),(v,b) in itertools.combinations(values,2):
            g,s = max((max(x[0]-y[1],y[0]-x[1]),s) for x,y,s in zip(a,b,"AB",strict=True))
            if g>0:
                conflicts.append((g,s,u["id"],v["id"]))
                dates.update(days)
                if verbose:
                    print("edge",file,*conflicts[-1])
        assert (best<len(values))==(len(conflicts)>start)
        conflictfiles += int(best<len(values))
        if verbose and len(values)>1:
            print("file",file,"rows",len(values),"at most",best,"conflicts",len(conflicts)-start)
    print(label,"deg ms",deg,ms,"max retained",retained,"of",len(rows),
          "conflicts",len(conflicts),"files",conflictfiles,"dates",",".join(sorted(dates)) or "-",
          "largest conflict mm",*(max(conflicts) if conflicts else ("-",)))


def main(folder):
    assert __debug__
    data,scenes = inputs(folder)
    for r in data:
        if r["id"] in scenes:
            test_scene(r,scenes[r["id"]],rectangle(r,6,4))
    print("all 22 fitted scenes inside their separate rectangles at both receivers")
    summarize("main",data,verbose=True)
    for phase in ("parent","forward"):
        summarize(phase,[r for r in data if r["phase"]==phase])
    summarize("donor passed",[r for r in data if r["id"] in scenes and scenes[r["id"]]["donor"]!="-"])
    for d in sorted({r["day"] for r in data}):
        summarize("omit "+d,[r for r in data if r["day"]!=d])
    for deg,ms in ((6,8),(9,4),(9,8)):
        summarize("stress",data,deg,ms)
    print("all subset and lower-corner maxima agree")


if __name__=="__main__":
    main(*sys.argv[1:])
