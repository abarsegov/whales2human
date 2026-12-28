"""DGU. Compare the corrected depth updates with a constant-velocity projection."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha1
from pathlib import Path
import random
from statistics import fmean, mean
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from dgu_verify import verify

BLOBS = {
    "test-files.csv": "79462a9c3fbdcf90aa913ee648c6447fda8c65cd",
    "vertical-forecasts.csv": "9a7831161542c6510a4572e4e69661e5f83d4679",
    "corrected/vertical-forecasts.csv": "0599dcf3f82261d59ea4ca84c8390833a647dc83",
}
EXPECTED = [
    [(0.007523,-0.001390,0.022546), (0.016926,0.004149,0.035890),
     (-0.000483,-0.006257,0.004575)],
    [(0.006556444,-0.001395597,0.019869276), (0.014874608,0.003107797,0.032041407),
     (-0.000327396,-0.005238827,0.004252307)],
]


def table(name):
    data = (ROOT / "adeon" / name).read_bytes()
    if sha1(b"blob %d\0" % len(data)+data).hexdigest() != BLOBS[name]:
        raise ValueError("Unexpected export or line endings")
    return list(csv.DictReader(data.decode().splitlines()))


def predict(r, past):
    v, prior, depth, y = (Q(r[c]) for c in ("last_rate", "rate_before", "depth_m", "next_rate"))
    d, s = Q(past["neighbours_depth_m"]), Q(past["neighbours_rate"])
    dn, sn = Q(r["neighbours_depth_m"]), Q(r["neighbours_rate"])
    x, cap = depth/500, min(depth/300, Q(1))
    h = (290 + 332*v + 189*prior - 125*x - 87*cap - 66*x*x)/1000
    base = (215 + 323*v + 187*prior - 35*x - 69*cap - 83*x*x)/1000
    memory = base + s/100 + Q(128,500000)*(d-depth)
    fresh = memory + (sn-s)/100 + Q(128,500000)*(dn-d)
    projected = memory + Q(128,500000)*120*s
    return dict(Y=y, H=h, M=memory, F=fresh, P=projected)


def collect():
    files = table("test-files.csv")
    station = {r["file"].split("/")[-1]: r["file"].split("/")[0] for r in files}
    assert len(station) == len(files) == 439
    versions, identities = [], []
    for name in ("vertical-forecasts.csv", "corrected/vertical-forecasts.csv"):
        raw = table(name)
        keys = [(r["recording"], r["whale"], int(r["second"])) for r in raw]
        assert len(set(keys)) == len(keys) == 629
        assert len({k[0] for k in keys}) == 100
        identities.append(keys)
        data = dict(zip(keys, raw))
        scored = {}
        for k, r in data.items():
            f, animal, sec = k
            day = f.split(".")[1][:8]
            assert r["station_day"] == station[f]+day
            old = (f, animal, sec-120)
            if old in data:
                scored[k] = (day, predict(r, data[old]))
        versions.append(scored)
    print_keys = [identities[0][n-2] for n in (22,26)]
    assert set(identities[0]) == set(identities[1])
    assert versions[0].keys() == versions[1].keys() and len(versions[0]) == 257
    assert {k for k, (day, _) in versions[0].items() if day == "20200503"} == set(print_keys)
    return versions, print_keys


def days(data):
    result = defaultdict(list)
    for day, row in data.values():
        result[day].append(row)
    assert len(result) == 13
    return {d:result[d] for d in sorted(result)}


def diff(r, rival, y=None):
    truth = r["Y"] if y is None else y
    return (r[rival]-truth)**2 - (r["F"]-truth)**2


def by_date(grouped, rival):
    return [mean(diff(r, rival) for r in rows) for rows in grouped.values()]


def anchor(versions):
    print("Three Git pins, station dates, 629 unique keys, 257 matched keys, 13 dates agree")
    for i, data in enumerate(versions):
        grouped = days(data)
        print("corrected" if i else "original")
        for rival, expected in zip("MHP", EXPECTED[i]):
            x = [float(a) for a in by_date(grouped, rival)]
            gen = random.Random(1257)
            draw = sorted(fmean(gen.choices(x, k=len(x))) for _ in range(20000))
            result = fmean(x), draw[499], draw[19499]
            print(rival, "minus fresh", " ".join(f"{p:+.9f}" for p in result))
            assert all(abs(a-b)<(.5001e-9 if i else .5001e-6) for a,b in zip(result, expected))
    print("All published means and interval endpoints reproduced")


def influence(versions, may):
    for label, data in zip(("original", "corrected"), versions):
        g = days(data)
        static = by_date(g, "M")
        print(label, f"May 3 share {float(mean(diff(r,'M') for r in g['20200503'])/sum(static)):.4%}")
        for n, k in zip((22,26), may):
            row = data[k][1]
            order = sorted("FMHP", key=lambda m:(row[m]-row["Y"])**2)
            print(f"original line {n} Y M F P", *(f"{float(row[k]):+.5f}" for k in "YMFP"),
                  "best to worst", "".join(order))
        for omit in (False, True):
            parts = {d:r for d,r in g.items() if not omit or d != "20200503"}
            for rival in ("M","P"):
                vals = by_date(parts, rival)
                print("omit May 3" if omit else "all dates", rival, "minus F",
                      f"{float(mean(vals)):+.8f}", "dates won", sum(v>0 for v in vals), "/", len(vals))
    def value(inputs, target):
        cross = defaultdict(list)
        for k, (day, r) in inputs.items():
            cross[day].append(diff(r, "M", target[k][1]["Y"]))
        return mean(mean(v) for v in cross.values())

    old, new = versions
    a, b, c, d = [value(x, y) for x,y in ((old,old),(new,old),(old,new),(new,new))]
    x = ((b-a)+(d-c))/2
    y = ((c-a)+(d-b))/2
    assert x+y == d-a
    print(f"change in M-F {float(d-a):+.9f}, inputs {float(x):+.9f}, target {float(y):+.9f}")

def factors(rows):
    a = mean((y-p)*(f-p) for y,p,f in rows)
    b = mean((f-p)**2 for _,p,f in rows)
    c = mean((y-p)**2 for y,p,_ in rows)
    return a, b, c


def fit(train):
    a, b = sum(t[0] for t in train), sum(t[1] for t in train)
    return min(Q(1),max(Q(0),a/b)) if b else Q(0)


def gain(triple, w):
    return 2*w*triple[0]-w*w*triple[1]


def held(dates):
    t = list(map(factors, dates))
    w = [fit(t[:j]+t[j+1:]) for j in range(len(t))]
    improvements = [gain(row, u) for row,u in zip(t, w)]
    other_w, other_g = verify([[tuple(map(float, obs)) for obs in d] for d in dates])
    for exact, alternative in ((w, other_w), (improvements, other_g)):
        assert len(exact)==len(alternative)
        assert max(abs(float(a)-b) for a,b in zip(exact,alternative)) < 1.e-9
    return t,w,improvements


def show(label, t, weights, gains):
    rel = mean(gains) / mean(x[2] for x in t)
    versus_f = mean(gains) - mean(gain(x, Q(1)) for x in t)
    print(label, len(gains), "dates", f"weight {float(min(weights)):.5f} to {float(max(weights)):.5f}")
    print(f"saved vs P {float(mean(gains)):+.9f} ({float(rel):+.5%}) "
          f"vs F {float(versus_f):+.9f} wins/ties/losses",
          sum(g>0 for g in gains), gains.count(0), sum(g<0 for g in gains))
    return rel


def partial(data):
    g = days(data)
    dates = [[(r["Y"], r["P"], r["F"]) for r in v] for v in g.values()]
    t, weights, gains = held(dates)
    rel = show("held out", t, weights, gains)
    omitted = [mean(held(dates[:j]+dates[j+1:])[2]) for j in range(len(dates))]
    print(f"refitted omit one: {float(min(omitted)):+.9f} to {float(max(omitted)):+.9f}, "
          f"omit May 3 {float(omitted[list(g).index('20200503')]):+.9f}")
    w = [fit(t[:j]) for j in range(3,len(t))]
    seq = [gain(x,u) for x,u in zip(t[3:], w)]
    forward = show("earlier dates", t[3:], w, seq)
    best = fit(t)
    upper = mean(gain(x,best) for x in t)
    print(f"in-sample best fixed w {float(best):.6f} saved {float(upper):.9f} "
          f"({float(upper/mean(x[2] for x in t)):.5%})")
    print("independent three-point checks passed")
    print("practical gate", rel>=Q(1,100) and min(omitted)>0 and forward>0)


if __name__ == "__main__":
    versions, may = collect()
    if sys.argv[1] == "anchor":
        anchor(versions)
    elif sys.argv[1] == "influence":
        influence(versions, may)
    elif sys.argv[1] == "partial":
        partial(versions[1])
    else:
        raise ValueError("Choose anchor, influence or partial")
