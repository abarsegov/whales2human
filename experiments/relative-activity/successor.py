"""Pool next mark types before forecasting movement. S299R only."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relative as r


def load(path):
    tags = r.read(path)
    labels = {tag:[] for tag in tags}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row["ind"]
            if tag in labels:
                labels[tag].append((round(float(row["sfromtot"])+r.START[tag], 6), row["label"]))
    for tag, data in labels.items():
        data.sort(key=lambda p:p[0])
        for rec, (start, kind) in zip(tags[tag], data, strict=True):
            assert rec["start"] == start and rec["rc"] == (kind == "RC")
            rec["kind"] = kind
    return tags


def cases(tags, shift):
    pooled = []
    total = Counter()
    for d, pair in enumerate(r.PAIRS):
        for b, a in (pair, pair[::-1]):
            B, A = tags[b], tags[a]
            bb, aa = r.span(B), r.span(A, shift)
            lo, hi = max(bb[0],aa[0]), min(bb[1],aa[1])
            mb = r.local(B, lo, hi)
            ma = r.local(A, lo, hi, shift)
            flow = Counter()
            for i, q in enumerate(B):
                if not q["rc"] or not i or not r.valid(q, lo, hi):
                    continue
                prev, t = B[i-1], q["end"]
                if not r.valid(prev, lo, hi) or prev["end"] > q["start"]:
                    continue
                # Scan all A marks before any quality selection.
                eligible = sorted((u["end"]+shift,j) for j,u in enumerate(A) if
                                  u["rc"] and 30 <= round(t-u["end"]-shift, 6) <= 600)
                if not eligible:
                    continue
                end, j = eligible[-1]
                u = A[j]
                if not r.valid(u, lo, hi, shift):
                    continue
                z = r.level(q)+[np.log(q["duration"]),np.log1p(q["start"]-prev["end"])]
                z += r.pace(q)+r.level(u)+[np.log1p(t-end),np.log(u["duration"])]+r.pace(u)
                if not np.isfinite(z).all():
                    continue
                old = np.nan
                if len(eligible) >= 2:
                    stale = A[eligible[-2][1]]
                    if r.valid(stale, lo, hi, shift):
                        old = r.pace(stale)[1]
                ready = i in mb and j in ma
                if ready:
                    z[3], z[11] = q["log"]-mb[i], u["log"]-ma[j]
                if i+1 == len(B):
                    continue
                target = B[i+1]
                if not r.valid(target, lo, hi) or not (t <= target["start"] <= t+600):
                    continue
                kind = target["kind"]
                if kind not in ("RC", "BUZZ"):
                    continue
                total[kind] += 1
                if not np.isfinite(target["log"]):
                    flow[kind+"_missing"] += 1
                elif not ready:
                    flow[kind+"_short"] += 1
                else:
                    flow[kind] += 1
                    pooled.append(dict(b=b, i=i, date=d, key=(a,j), z=z, mid=mb[i], old=old,
                                       last=q["log"], y=target["log"], kind=kind))
            print("parent to pooled", shift, b, sum(flow.values()),
                  " ".join(f"{k}={v}" for k,v in sorted(flow.items())))
    if not shift:
        assert total == {"RC":293, "BUZZ":181}
    original = [p for p in r.select(tags, shift, False) if p["z"] is not None]
    for p,q in zip(original, (v for v in pooled if v["kind"] == "RC"), strict=True):
        assert all(p[k]==q[k] for k in ("b", "i", "key", "y", "last", "mid"))
        np.testing.assert_allclose([*p["z"],p["old"]], [*q["z"],q["old"]], atol=1e-12, rtol=0)
    return pooled


def losses(tr, te):
    y = r.arr(te, "y")
    models = [r.fit(tr, te, True, w) for w in (8, 15, 16)]
    mat = np.column_stack([p[0] for p in models]+[r.arr(te, "last"),r.arr(te,"mid")])
    return abs(mat-y[:,None]), models[2][1]


def compare(rows, label):
    if label == "older":
        rows = [z for z in rows if np.isfinite(z["old"])]
    ok = True
    for d, tr, te in r.splits(rows):
        n, m = r.counts(te,d), r.counts(tr,1-d)
        if min(n+m) < 10 or min(sum(n), sum(m)) < 30:
            print(label, d, n, m, "unsupported")
            ok = False
            continue
        loss, slope = losses(tr, te)
        avg = loss.mean(axis=0)
        gain = loss[:,1]-loss[:,2]
        print(label, d, len(te), "A counts", *n, "errors", r.fmt(avg),
              "slope and gain", r.fmt([slope,gain.mean()]))
        if label == "older":
            stale = r.fit(tr, te, True, 16, True)[0]
            older = abs(stale-r.arr(te,"y")).mean()
            print("stale error", r.fmt([older]))
            ok &= bool(avg[2] < older)
        elif label == "main":
            regular = r.arr(te, "kind") == "RC"
            groups = Counter(t["key"] for t in te)
            w = np.array([1/groups[t["key"]] for t in te])
            equal = np.average(gain, weights=w)
            drop = [np.mean([u for u,t in zip(gain,te) if t["key"] != k]) for k in groups]
            direction = [gain[r.arr(te,"b")==tag].mean() for tag in r.PAIRS[d]]
            print("gains per tag, equal A, omission min max, max abs change",
                  r.fmt([*direction,equal,min(drop),max(drop),max(np.abs(np.asarray(drop)-gain.mean()))]))
            ok &= bool(slope < 0 and avg[2] <= .97*min(avg[[0,1,3,4]]) and
                       min(*direction,equal,min(drop)) > 0)
            weighted = 0.
            for kind, panel in (("RC",regular), ("BUZZ",~regular)):
                unique = len({t["key"] for t,c in zip(te,panel) if c})
                if unique < 10:
                    print("stratum unsupported", kind, unique)
                    ok = False
                if unique:
                    g = gain[panel].mean()
                    print(kind, int(sum(panel)), unique, "gain", r.fmt([g]))
                    ok &= bool(g > 0)
                    weighted += g*panel.mean()
            np.testing.assert_allclose(weighted, gain.mean(), atol=1e-12)
            rc = lambda subset:[s for s in subset if s["kind"]=="RC"]
            reg, _ = losses(rc(tr),rc(te))
            before = (reg[:,1]-reg[:,2]).mean()
            a = gain[regular].mean()-before
            b = gain.mean()-gain[regular].mean()
            np.testing.assert_allclose(before+a+b, weighted, atol=1e-12)
            print("RC-only gain, training delta, mix delta, pooled gain",
                  r.fmt([before,a,b,weighted]))
        else:
            ok &= bool(gain.mean() > 0)
    return ok


def main(path):
    assert __debug__
    tags = load(path)
    print("MAE order B both cue copy median")
    rows = cases(tags,0)
    gate = [compare(rows,t) for t in ("main","older")]
    gate.extend(compare(cases(tags,shift), f"shift{shift:+}") for shift in (-10,10))
    print("pass main stale shifts overall", *gate, all(gate))


if __name__ == "__main__":
    main(*sys.argv[1:])
