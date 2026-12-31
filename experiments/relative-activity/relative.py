"""Relative movement after a completed regular search train, S299R."""
from collections import Counter
import csv
import hashlib
import io
from pathlib import Path
import sys
import numpy as np


DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
START = {"sw17_182a":60953, "sw17_182b":62236, "sw17_186a":61431, "sw17_186b":83338}
PAIRS = list(START)[:2], list(START)[2:]


def number(s):
    return np.nan if s in ("NA", "", "NaN") else float(s)


def read(path, factors=(1, 1, 1, 1)):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == DIGEST
    tags = {t:[] for t in START}
    scale = dict(zip(START, factors, strict=True))
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        tag = row["ind"]
        if tag not in tags:
            continue
        r = {k:number(row[k]) for k in ("depth_last", "pitch_mean", "vspeed_mean",
                                         "odba_rms", "ICI_med", "ICI_first", "duration")}
        r["start"] = round(START[tag]+number(row["sfromtot"]), 6)
        r["end"] = round(r["start"]+r["duration"], 6)
        r["power"] = scale[tag]*r["odba_rms"]
        r["log"] = np.log(r["power"]) if 0 < r["power"] < np.inf else np.nan
        r["rc"] = row["label"] == "RC"
        r["bp"] = row["ExposureType"] == "BP"
        r["exposure"] = row["ExposureType"] in ("CAS", "HPS", "MPS")
        assert np.isfinite(r["start"])
        tags[tag].append(r)
    for rows in tags.values():
        tied = Counter(r["start"] for r in rows)
        rows.sort(key=lambda r:r["start"])
        for i, r in enumerate(rows):
            r["unique"] = tied[r["start"]] == 1
            r["index"] = i
    return tags


def span(rows, shift=0):
    end = max(r["end"] for r in rows if np.isfinite(r["end"]))
    return rows[0]["start"]+shift, min([end]+[r["start"] for r in rows if r["exposure"]])+shift


def valid(r, lo, hi, shift=0):
    return r["bp"] and r["unique"] and lo <= r["start"]+shift < r["end"]+shift <= hi


def local(rows, lo, hi, shift=0):
    # Append one completed RC at a time. Use no later observation.
    logs = []
    med = {}
    eligible = [r for r in rows if r["rc"] and valid(r, lo, hi, shift) and np.isfinite(r["log"])]
    for r in sorted(eligible, key=lambda r:(r["end"], r["index"])):
        logs.append(r["log"])
        if len(logs) >= 5:
            med[r["index"]] = sorted(logs[-5:])[2]
    return med


def pace(r):
    if .2 <= r["ICI_first"] <= 2.5 and .2 <= r["ICI_med"] <= 2.5:
        return [np.log(r["ICI_med"]), np.log(r["ICI_first"]/r["ICI_med"])]
    return [np.nan, np.nan]


def level(r):
    return [r["depth_last"], r["vspeed_mean"], r["pitch_mean"],
            np.log1p(r["power"]) if r["power"] >= 0 else np.nan]


def select(tags, shift=0, report=True):
    out = []
    for date, pair in enumerate(PAIRS):
        for b, a in (pair, pair[::-1]):
            B, A = tags[b], tags[a]
            blo, bhi = span(B)
            alo, ahi = span(A, shift)
            lo, hi = max(blo, alo), min(bhi, ahi)
            mb, ma = local(B, lo, hi), local(A, lo, hi, shift)
            marks = sorted((q["end"]+shift, j) for j, q in enumerate(A)
                           if q["rc"] and np.isfinite(q["end"]))
            ends = np.array([p[0] for p in marks])
            flow = Counter()
            for i, r in enumerate(B):
                if not r["rc"]:
                    continue
                if not valid(r, lo, hi):
                    flow["anchor"] += 1
                    continue
                if not i or not valid(B[i-1], lo, hi) or r["start"] < B[i-1]["end"]:
                    flow["predecessor"] += 1
                    continue
                t = r["end"]
                k = np.searchsorted(ends, round(t-30, 6), side="right")-1
                if k < 0 or round(t-ends[k], 6) > 600:
                    flow["no_A"] += 1
                    continue
                end, j = marks[k]
                q = A[j]
                if not valid(q, lo, hi, shift):
                    flow["A_invalid"] += 1
                    continue
                assert 30 <= round(t-end, 6) <= 600
                x = level(r)+[np.log(r["duration"]), np.log1p(r["start"]-B[i-1]["end"])]
                x += pace(r)+level(q)+[np.log1p(t-end), np.log(q["duration"])]+pace(q)
                if not np.isfinite(x).all():
                    flow["features"] += 1
                    continue
                stale = np.nan
                if k > 0 and round(t-ends[k-1], 6) <= 600:
                    old = A[marks[k-1][1]]
                    if valid(old, lo, hi, shift):
                        stale = pace(old)[1]
                z = None
                if i in mb and j in ma:
                    z = x.copy()
                    z[3], z[11] = r["log"]-mb[i], q["log"]-ma[j]
                # Attach the outcome only after selecting both histories.
                if i+1 >= len(B) or not valid(B[i+1], lo, hi) or not t <= B[i+1]["start"] <= t+600:
                    flow["successor"] += 1
                    continue
                future = B[i+1]
                if not future["rc"] or not np.isfinite(future["log"]):
                    flow["type" if not future["rc"] else "outcome"] += 1
                    continue
                out.append(dict(date=date, b=b, i=i, key=(a,j), x=x, z=z, old=stale,
                                last=r["log"], mid=mb.get(i, np.nan), y=future["log"]))
                flow["kept" if z is not None else "short_history"] += 1
            assert sum(flow.values()) == sum(r["rc"] for r in B)
            if report:
                print("flow", shift, b, sum(flow.values()), *[f"{k}={v}" for k,v in sorted(flow.items())])
    return out

def arr(rows, key):
    return np.array([r[key] for r in rows])


def fit(train, test, center, width, stale=False):
    def build(rows):
        x = arr(rows, "z" if center else "x")[:, :width]
        if stale:
            assert width == 16
            x[:, -1] = arr(rows, "old")
        return x

    a, b = build(train), build(test)
    y = arr(train, "y")
    if center:
        y -= arr(train, "mid")
    mu, sd = a.mean(axis=0), a.std(axis=0)
    sd[np.ptp(a, axis=0) == 0] = 1.
    a, b = (a-mu)/sd, (b-mu)/sd
    rhs = y-y.mean()
    coef = np.linalg.solve(a.T@a+10*np.eye(width), a.T@rhs)
    aug = np.vstack([a, np.sqrt(10)*np.eye(width)])
    chk = np.linalg.lstsq(aug, np.r_[rhs, np.zeros(width)], rcond=None)[0]
    np.testing.assert_allclose(chk, coef, atol=1e-11, rtol=0)
    pred = y.mean()+b@coef
    if center:
        pred += arr(test, "mid")
    return pred, coef[-1], pred-b[:, -1]*coef[-1]


def fmt(values):
    return " ".join(f"{v:.7f}" for v in values)


def splits(rows):
    for date in range(2):
        yield date, [r for r in rows if r["date"] != date], [r for r in rows if r["date"] == date]


def parent(rows):
    for d, tr, te in splits(rows):
        assert len(te) == (114, 177)[d]
        ps = [fit(tr, te, False, w)[0] for w in (8, 15, 16)]
        ps.append(arr(te, "last"))
        e = np.nanmean(abs(np.column_stack(ps)-arr(te, "y")[:, None]), axis=0)
        print("parent", d, len(te), len({r["key"] for r in te}), fmt(e))
        expected = [(.19594, .20129, .20098, .28208), (.54535, .50508, .50595, .25767)]
        np.testing.assert_allclose(e, expected[d], atol=.00001, rtol=0)


def counts(rows, date):
    return [len({r["key"] for r in rows if r["b"] == tag}) for tag in PAIRS[date]]


def score(rows, label, report=True):
    rows = [r for r in rows if r["z"] is not None]
    if label == "older":
        rows = [r for r in rows if np.isfinite(r["old"])]
    passed = []
    errors = []
    for d, tr, te in splits(rows):
        n = counts(te, d)
        m = counts(tr, 1-d)
        if min(n+m) < 10 or min(sum(n), sum(m)) < 30:
            if report:
                print(label, d, "unsupported", n, m)
            passed.append(False)
            continue
        y = arr(te, "y")
        fits = [fit(tr, te, True, w) for w in (8, 15, 16)]
        _, beta, blind = fits[-1]
        pred = [p[0] for p in fits]+[arr(te, "last"), arr(te, "mid"), blind]
        loss = abs(np.column_stack(pred)-y[:, None])
        errors.append(loss)
        mae = loss.mean(axis=0)
        gain = loss[:, 1]-loss[:, 2]
        by_tag = [gain[arr(te, "b") == tag].mean() for tag in PAIRS[d]]
        keys = sorted({r["key"] for r in te})
        groups = np.array([keys.index(r["key"]) for r in te])
        bal = np.mean([np.mean(gain[groups == j]) for j in range(len(keys))])
        worst = min(np.mean(gain[groups != j]) for j in range(len(keys)))
        if report:
            print(label, d, len(te), "A per B", *n, "MAE", fmt(mae), "slope", fmt([beta]))
            print("gain per B, equal A, worst deletion", fmt([*by_tag, bal, worst]))
        if label == "older":
            old, slope, _ = fit(tr, te, True, 16, True)
            err = np.mean(abs(old-y))
            passed.append(mae[2] < err)
            if report:
                print("stale MAE and slope", fmt([err, slope]))
        elif label == "main":
            raw = np.array([np.mean(abs(fit(tr, te, False, w)[0]-y)) for w in (8, 15, 16)])
            if report:
                print("raw on matched cases and B centering gain", fmt([*raw, raw[0]-mae[0]]))
            gate = [beta < 0, mae[2] <= .97*min(mae[[0, 1, 3, 4]]),
                    min(by_tag) > 0, bal > 0, worst > 0, mae[2] < mae[5]]
            if report:
                print("negative slope, 3%, directions, equal A, omit, beat blind", *(int(g) for g in gate))
            passed.append(all(gate))
        else:
            passed.append(mae[2] < mae[1])
    return all(passed), errors


def main(path):
    assert __debug__
    tags = read(path)
    rows = select(tags)
    parent(rows)
    print("MAE order B both cue copy center blind")
    main_ok, err = score(rows, "main")
    changed = select(read(path, (2, .5, 3, .25)), report=False)
    assert [(r["b"],r["i"],r["key"]) for r in changed] == [(r["b"],r["i"],r["key"]) for r in rows]
    _, verify = score(changed, "main", False)
    for x, y in zip(err, verify, strict=True):
        np.testing.assert_allclose(x, y, atol=1e-10, rtol=0)
    print("tag-scale invariance and augmented solves checked to numerical precision")
    older, _ = score(rows, "older")
    shifts = [score(select(tags, sec), f"shift{sec:+}")[0] for sec in (-10, 10)]
    print("pass main older shifts robust", main_ok, older, *shifts, all([main_ok, older, *shifts]))


if __name__ == "__main__":
    main(*sys.argv[1:])
