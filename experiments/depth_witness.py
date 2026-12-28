"""Remeasure the focal outcome of T-1789 with a second acoustic pipeline."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date
from functools import lru_cache
import gzip
from hashlib import sha1, sha256
from math import atan2, cos, degrees, fsum, isclose, isfinite, radians, sin
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import fmean, median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dwi_verify import verify_links, verify_gain

PINS = {
    "adeon/corrected/heading-windows.csv": "97998e1b4e8e4c86c78e5efb654b013186f14687",
    "adeon/corrected/vertical-forecasts.csv": "0599dcf3f82261d59ea4ca84c8390833a647dc83",
    "adeon/from-sound/tables/base/whales.csv": "c30cd0c6ed7edbd77f5e67a83bdf9b8e3407f1df",
    "adeon/from-sound/tables/base/windows.csv.gz": "b6af8716748e7d7be9315477da0347615e73c3ff",
    "adeon/from-sound/tables/h900/whales.csv": "8034387b6f34e35fb0da1feb047529665f17bbc7",
    "adeon/from-sound/tables/h900/windows.csv.gz": "de0cb5470a90ffccb4ae569c5a8ee0146ba0e76a",
    "adeon/test-files.csv": "79462a9c3fbdcf90aa913ee648c6447fda8c65cd",
    "depth-refresh/score.py": "4c2d6e5a913d5ff0c43c67dc240266076a4c754b"
}
GEOS = ("base", "h900")
TURNS = (0, 90, 180, 270)
FORECAST = "adeon/corrected/vertical-forecasts.csv"
ORIGINAL = "adeon/corrected/heading-windows.csv"


def records(path):
    reader = gzip.open if path.endswith(".gz") else open
    with reader(HERE/path, "rt", newline="", encoding="utf8") as fp:
        yield from csv.DictReader(fp)


def key(r):
    return r["recording"], int(r["whale"]), int(r["second"])


def old(q):
    return q[0], q[1], q[2]-120


def day(q):
    return q[0].split(".")[1][:8]


@lru_cache(None)
def ordinal(s):
    return date.fromisoformat(s).toordinal()


def name(stamp):
    return "AMAR705."+stamp+".flac"


def windows(which):
    if which == "original":
        return ORIGINAL
    return "adeon/from-sound/tables/"+which+"/windows.csv.gz"


def angles(which):
    data = defaultdict(lambda: defaultdict(dict))
    ids = set()
    if which != "original":
        for r in records("adeon/from-sound/tables/"+which+"/whales.csv"):
            f, j = name(r["recording"]), int(r["whale"])
            assert (f, j) not in ids
            ids.add((f, j))
            data[f][j] = {}
    seen = set()
    for r in records(windows(which)):
        f = r["recording"] if which=="original" else name(r["recording"])
        i, k = int(r["whale"]), int(r["window"])
        assert which=="original" or (f, i) in ids
        assert (f, i, k) not in seen
        seen.add((f, i, k))
        x = float(r["bearing"] or "nan")
        if isfinite(x):
            data[f][i][k] = x
    return dict(data)


def wrap(x):
    return (x+180)%360-180


def offsets(first, second):
    out = []
    for f in sorted(first.keys() & second.keys()):
        for x in first[f].values():
            for y in second[f].values():
                ks = sorted(x.keys() & y.keys())
                if len(ks) < 3:
                    continue
                for sign in (1, -1):
                    z = [y[k]-sign*x[k] for k in ks]
                    a = degrees(atan2(fsum(map(sin,z)), fsum(map(cos,z))))
                    out.append((ordinal(day((f,))), sign, wrap(a)))
    return out


def frame(training, held):
    best = None
    for sign in (1,-1):
        x = sorted(a for d,s,a in training if s==sign and abs(d-ordinal(held))>1)
        assert x
        triple = [v+shift for shift in (-360,0,360) for v in x]
        def hits(g):
            return bisect_left(triple,g+3)-bisect_right(triple,g-3)
        g = max((k/2 for k in range(-360,360)), key=hits)
        n = hits(g)
        assert n > 0 and n == sum(abs(wrap(a-g))<3 for a in x)
        adjusted = wrap(g+median(wrap(a-g) for a in x if abs(wrap(a-g))<4))
        if best is None or n>best[0]:
            best = (n, sign, adjusted)
    return best


def link(first, second, t, sign, yaw):
    edges = []
    for i,x in first.items():
        for j,y in second.items():
            dist = [abs(wrap(degrees(y[k]-sign*x[k])-yaw)) for k in sorted(x.keys() & y.keys())
                    if 30*(k+1) <= t-6]
            if len(dist)>=2 and median(dist)<=6:
                edges.append((i,j))
    a = Counter(i for i,j in edges)
    b = Counter(j for i,j in edges)
    unique = {i:j for i,j in edges if a[i]==b[j]==1}
    assert unique == verify_links(first, second, t, sign, radians(yaw))
    return unique, a


def associations(preview=False):
    for path,pin in PINS.items():
        raw = (HERE/path).read_bytes()
        assert sha1(b"blob %d\0" % len(raw)+raw).hexdigest()==pin, path
    files = {r["file"].split("/")[-1] for r in records("adeon/test-files.csv")}
    keys = [key(r) for r in records(FORECAST)]
    assert len(set(keys)) == len(keys) == 629 and all(q[0] in files for q in keys)
    index = set(keys)
    cases = sorted(q for q in keys if old(q) in index)
    dates = sorted(set(map(day, cases)))
    assert len(cases)==257 and len(dates)==13 and all(q[2]%60==0 for q in cases)
    orig = angles("original")
    all_links, hashes = {}, {}
    if preview:
        print("Git pins",len(PINS),"updates/files/dates",len(cases),len({q[0] for q in cases}),len(dates))
    for label in GEOS:
        second = angles(label)
        assert set(second) <= files
        training = offsets(orig, second)
        settings = {d:frame(training,d) for d in dates}
        if preview:
            print(label,"date signs",sorted(Counter(x[1] for x in settings.values()).items()),
                  "yaw degrees",*(f"{fn(x[2] for x in settings.values()):.4f}" for fn in (min,max)))
        receipt = []
        for shift in TURNS:
            result, statuses = {}, Counter()
            for q in cases:
                f,i,t = q
                _, s, yaw = settings[day(q)]
                uniq, counts = link(orig.get(f,{}), second.get(f,{}),t,s,yaw+shift)
                if i in uniq:
                    status = "unique"
                    result[q] = uniq[i]
                elif f not in second:
                    status = "file missing"
                elif counts[i]:
                    status = "ambiguous"
                else:
                    status = "no candidate"
                statuses[status] += 1
                receipt.append((shift,q,status,result.get(q)))
            all_links[label,shift] = result
            if preview:
                print(label, shift, "links/files/dates",len(result),len({q[0] for q in result}),
                      len(set(map(day,result))),"others",*(statuses[k] for k in ("file missing","no candidate","ambiguous")))
                if not shift:
                    print("missing dates", sorted(set(dates)-set(map(day,result))))
        hashes[label] = sha256(repr(receipt).encode()).hexdigest()
        if preview:
            print(label, "locked", hashes[label])
    return cases, all_links, hashes


def depths(label):
    out = {}
    for r in records(windows(label)):
        f = r["recording"] if label=="original" else name(r["recording"])
        z = float(r["depth"] or "nan")
        if isfinite(z):
            k = f, int(r["whale"]), int(r["window"])
            assert k not in out
            out[k] = z
    return out


def alternate(links, table):
    y = {}
    for q, j in links.items():
        f, _, t = q
        a, b = (table.get((f,j,t//30+k)) for k in (1,3))
        if a is not None and b is not None:
            y[q] = (b-a)/60
    return y


def predictions(cases):
    forecast = run_path(str(HERE/"depth-refresh/score.py"))["predict"]
    rows = {key(r):r for r in records(FORECAST)}
    p, y = {}, {}
    for q in cases:
        raw = forecast(rows[q], rows[old(q)], 120)
        p[q] = {k:float(raw[v]) for k,v in zip("FPMH", ("F","projected","M","H"))}
        y[q] = float(rows[q]["next_rate"])
    for k,target in (("P", -.000327396), ("M", .006556444)):
        assert abs(contrast(p, y, k)[0] - target) < 1e-6
    return p, y


def losses(p, y, model, weight="date"):
    groups = defaultdict(list)
    for q,v in sorted(y.items()):
        bucket = q[0] if weight=="file" else day(q)
        base = (p[q][model]-v)**2
        groups[bucket].append((base-(p[q]["F"]-v)**2,base))
    def avg(rows):
        return tuple(map(fmean, zip(*rows)))
    stats = [(g, avg(groups[g])) for g in sorted(groups)]
    if weight=="block":
        blocks = []
        for d,x in stats:
            if not blocks or ordinal(d)>ordinal(prev)+1:
                blocks.append([])
            blocks[-1].append(x)
            prev = d
        return list(map(avg,blocks))
    return [v for g,v in stats]


def ratio(rows):
    num, den = map(fsum, zip(*rows))
    return num/den if den else float("nan")


def contrast(p, y, model, weight="date"):
    rows = losses(p,y,model,weight)
    pair = fmean(i for i,_ in rows), ratio(rows)
    if weight=="date":
        ref = verify_gain([(day(q), v, p[q][model], p[q]["F"]) for q,v in y.items()])
        assert all(isclose(x,z,abs_tol=1e-11) for x,z in zip(pair,ref))
    return pair


def counts(y):
    return (len(y),len({q[0] for q in y}),len({day(q) for q in y}))


def summary(label,p,y,weight="date",models="PMH"):
    if not y:
        print(label,"no eligible outcomes")
        return
    print(label, "n/files/dates", *counts(y), end="")
    for model in models:
        a,b = contrast(p,y,model,weight)
        print(f" {model} {a:+.7f} {b:+.3%}",end="")
    print()


def subset(y, keys):
    return {q:y[q] for q in sorted(keys)}


def agreement(y, ref):
    x = [abs(v-ref[q]) for q,v in y.items()]
    z = [v*ref[q]>0 for q,v in y.items() if v and ref[q]]
    print(f"absolute diff mean {fmean(x):.6f} median {median(x):.6f} m/s",
          "sign agreement", sum(z), "of", len(z))
    return median(x)


def measure(cases, links, p, raw, alt):
    y = alt["base",0]
    ctrl = [len(links["base",x]) for x in TURNS[1:]]
    print("Anchor reproduced. Each model column gives loss minus fresh in (m/s)^2 and fraction saved.")
    summary("all original", p, raw)
    print("Matched before follow-up",len(links["base",0]),"missing future",len(links["base",0])-len(y))
    for q in cases:
        if day(q)=="20200503":
            status = "unlinked" if q not in links["base",0] else "missing outcome" if q not in y else "scored"
            print("3 May", q[0].split(".")[1], q[1], q[2], status)
    if not y:
        print("No pairs to score")
        return
    summary("original on support",p,subset(raw,y))
    summary("second on support",p,y)
    agreement(y,raw)
    units = losses(p,y,"P")
    n = len(units)
    print("Scored dates", sorted(set(map(day,y))))
    if n<2:
        print("Insufficient dates")
        return
    omit = [ratio(units[:i]+units[i+1:]) for i in range(n)]
    rng = Random(4265)
    draws = sorted(ratio(rng.choices(units,k=n)) for _ in range(20000))
    lo, hi = draws[499], draws[19499]
    print("P date wins/ties/losses",sum(u>0 for u,v in units),sum(u==0 for u,v in units),
          sum(u<0 for u,v in units),f"95% [{lo:+.4%}, {hi:+.4%}]",
          f"omit [{min(omit):+.4%}, {max(omit):+.4%}]")
    support = all(x>=k for x,k in zip(counts(y), (60,15,8))) and len(links["base",0])>2*max(ctrl)
    passed = support and ratio(units)>=0.05 and lo>0 and min(omit)>0 and contrast(p,y,"H")[0]>0
    print("support gate",support,"benefit gate before challenges",passed)


def challenge(cases, links, p, raw, alt):
    y = alt["base",0]
    matched = alternate({q:q[1] for q in y},depths("original"))
    if not y:
        print("No complete base outcomes")
        return
    print("Loss minus fresh, absolute and fractional. Fixed predictions throughout.")
    for title,out in (("strict original",raw),("same bins original",matched),("same bins second",y)):
        summary(title,p,subset(out,matched))
    h = alt["h900",0]
    both = y.keys() & h.keys()
    print("900 m before follow-up",len(links["h900",0]),"future missing",len(links["h900",0])-len(h),
          "base only",len(y)-len(both),"900 m only",len(h)-len(both))
    blocks = len(losses(p,y,"P","block"))
    print("contiguous blocks",blocks)
    gates = []
    for name,z,weight in (("overlap 868",subset(y,both),"date"),("overlap 900",subset(h,both),"date"),
                          ("omit 3 May",{q:v for q,v in y.items() if day(q)!="20200503"},"date"),
                          ("equal files",y,"file"),("equal blocks",y,"block")):
        summary(name,p,z,weight)
        gates.append(bool(z) and all(contrast(p,z,m,weight)[0]>0 for m in "PH"))
    true = median(abs(v-raw[q]) for q,v in y.items())
    print("Base absolute median",f"{true:.6f}")
    available = []
    for label in GEOS:
        for angle in TURNS[1:]:
            z = alt[label,angle]
            summary(f"{label} +{angle}",p,z,models="PH")
            if z:
                med = median(abs(v-raw[q]) for q,v in z.items())
                print("rotated absolute median",f"{med:.6f}")
                if len(z)>=10:
                    available.append(true<med)
    print("Rate check",all(available) if available else "unresolved",
          "eligible controls",len(available),"weight and height gates",all(gates),"block gate",blocks>=8)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode = sys.argv[1]
    cases, links, hashes = associations(mode=="links")
    if mode != "links":
        assert hashes == {"base":"e2a43b416d1e4a8428aa9db3c1082606b02e41a4a5397c9cbc1b5b17a67651bb","h900":"2869571e6213b9143219412923f1321414d11221c491df4b6bbc961890cc14f9"}
        p, raw = predictions(cases)
        alt = {("base",0):alternate(links["base",0],depths("base"))}
        if mode=="measure":
            measure(cases,links,p,raw,alt)
        elif mode=="challenge":
            for label in GEOS:
                table = depths(label)
                for shift in TURNS:
                    alt[label,shift] = alternate(links[label,shift],table)
            challenge(cases,links,p,raw,alt)
        else:
            raise ValueError(mode)
