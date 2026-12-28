"""ALT. Paired checks of the T-2986 tracker calibration summarized in #4270."""
from collections import Counter, defaultdict
import csv
from hashlib import sha1
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alt_verify import paired

PIN = "70eb52a28c97acc112f5c9d93d14f6a95eee285d"
LEVELS = (6,8,10,12,14,16,18,20)
VERSIONS = ("all","half","other half")
MARK = [2,3,4,5,6]


def get_data(path):
    data = path.read_bytes()
    if sha1(b"blob %d\0" % len(data)+data).hexdigest() != PIN:
        raise ValueError("Unexpected found.csv or changed line endings")
    sources = defaultdict(dict)
    for r in csv.DictReader(data.decode().splitlines()):
        key = r["recorder"], r["recording"]
        k = int(r["level"]), r["version"]
        assert k not in sources[key] and r["found"] in {"yes","no"}
        assert float(r["level_reached"]) == k[0]
        sources[key][k] = r
    fast, slow = [], []
    for src in sources.values():
        labels = {r["kind"] for r in src.values()}
        assert labels in ({"fast"},{"slow"})
        bg = {r["quiet_recording"] for r in src.values()}
        assert len(bg) == 1 and "" not in bg
        versions = VERSIONS if "fast" in labels else ("all",)
        assert set(src) == {(level,v) for v in versions for level in LEVELS}
        if "fast" in labels:
            for lev in LEVELS:
                a, h, b = (int(src[lev, v]["true_clicks"]) for v in versions)
                assert h+b == a
            fast.append(src)
        else:
            slow.append(src)
    assert (len(fast),len(slow)) == (66,22)
    return fast,slow


def found(r):
    return r["found"] == "yes"


def loud(r):
    return found(r) and float(r["loud"]) >= 20


def pace(r):
    return (loud(r) and int(r["steady"]) >= 60 and
            .5 <= float(r["uneven"] or 99) < 10 and float(r["fit"] or 0) >= 70)


def cube(fast, predicate=found):
    return np.array([[[int(predicate(src[lev,v])) for v in VERSIONS]
                      for lev in LEVELS] for src in fast])


def anchor(fast, slow):
    x = cube(fast)
    full, half = x[:,:,0], x[:,:,1:].mean(axis=2)
    natural = np.array([[found(src[level,"all"]) for level in LEVELS] for src in slow])
    gen = np.random.default_rng(1)
    idx = gen.integers(66, size=(10000,66))
    limits = np.percentile((full-half)[idx].mean(axis=1), [2.5,97.5], axis=0)
    assert limits.shape == (2,len(LEVELS))
    gap = (full-half)[:,MARK].mean(axis=1)
    idx = gen.integers(66, size=(10000,66))
    lo,hi = np.percentile(gap[idx].mean(axis=1), [2.5,97.5])
    print("Git pin, balanced versions, levels, backgrounds and true_clicks partition OK")
    print("injected dB:", *LEVELS)
    for label, x, target in [("all", full, [3,8,27,59,89,94,97,97]),
                             ("halves", half, [0,2,5,21,39,67,77,84]),
                             ("natural", natural, [0,0,5,41,64,68,91,95])]:
        print(label,len(x), " ".join(f"{v:.2%}" for v in x.mean(axis=0)))
        assert [int(f"{v:.0%}"[:-1]) for v in x.mean(axis=0)] == target
    print(f"gap at 10 to 18 dB {gap.mean():.4%} [{lo:.4%}, {hi:.4%}]")
    assert [int(f"{v:.0%}"[:-1]) for v in (gap.mean(),lo,hi)] == [31,26,37]


def components(fast):
    # Join on every recorder-day, whether it supplied the source or the background.
    groups = list(range(len(fast)))
    labels = {}
    for i, src in enumerate(fast):
        r = src[10,"all"]
        for col in ("recording","quiet_recording"):
            key = r["recorder"], r[col][:8]
            assert key[1].isdigit() and len(key[1]) == 8
            j = labels.setdefault(key,i)
            old,new = groups[i],groups[j]
            groups = [new if x==old else x for x in groups]
    return np.unique(groups,return_inverse=True)[1].ravel()


def favourable(fast):
    x = cube(fast)[:,MARK,:]
    all_,h,b = x.transpose(2,0,1)
    union = np.maximum(h,b)
    mixed = np.column_stack([
        (all_-(h+b)/2).mean(axis=1),
        all_.mean(axis=1)-np.maximum(h.mean(axis=1),b.mean(axis=1)),
        (all_-union).mean(axis=1),
        (h!=b).mean(axis=1),
    ])
    np.testing.assert_allclose(mixed.mean(axis=0), paired([list(map(tuple, rows)) for rows in x.tolist()]), atol=1.e-12)
    print("full only", int(((all_==1)&(union==0)).sum()),
          "thinning only", int(((all_==0)&(union==1)).sum()),
          "disagreeing thinnings", int((h!=b).sum()), "of", all_.size)
    labels = components(fast)
    n = np.bincount(labels)
    print("components", len(n), "largest", max(n), "sources", sum(n))
    totals = np.array([mixed[labels==j].sum(axis=0) for j in range(len(n))])
    draws = np.random.default_rng(4270).integers(len(n),size=(20000,len(n)))
    bootstrap = totals[draws].sum(axis=1)/n[draws].sum(axis=1)[:,None]
    lo,hi = np.percentile(bootstrap,[2.5,97.5],axis=0)
    for j, title in enumerate(("mean half","best per source","best per cell","disagreement")):
        print(f"{title} {mixed[:,j].mean():.4%} [{lo[j]:.4%}, {hi[j]:.4%}]")
    unit = np.array([src[10,"all"]["recorder"] for src in fast])
    omit = [mixed[unit!=u,2].mean() for u in sorted(set(unit))]
    print(f"omit one recorder ({len(omit)}) {min(omit):.4%} to {max(omit):.4%}")
    print("scalar contingency check passed, stronger gate",
          bool(len(n)>=8 and lo[2]>.10 and min(omit)>.10))

def cut(fast):
    test = [cube(fast, fn)[:,-1,:] for fn in (found,loud,pace)]
    keep = test[1][:,0].astype(bool)
    print("Injected 20 dB, full denominator", len(fast), "thinned", len(fast)*2)
    print("Condition: the full version passed loud >= 20,", int(sum(keep)), "sources")
    print("conditional counts in order neither / exactly one / both halves")
    for name, flags in zip(("found","loud","pace and loud"),test):
        a,h = int(flags[:,0].sum()), int(flags[:,1:].sum())
        print(f"{name}: full {a} ({a/len(fast):.3%}), thinned {h} ({h/(2*len(fast)):.3%})")
        print("conditional", *np.bincount(flags[keep,1:].sum(axis=1), minlength=3))
    f,l,p = [m[keep,1:].sum() for m in test]
    print("conditional halves missing", 2*keep.sum()-f, "found below cut", f-l,
          "passing loud but failing pace", l-p, "retained", p)
    print("reported 94/77 matches",
          [int(f"{v:.0%}"[:-1]) for v in (keep.mean(),test[1][:,1:].mean())]==[94,77])


if __name__ == "__main__":
    fast,slow = get_data(Path(sys.argv[2]))
    if sys.argv[1] == "anchor":
        anchor(fast,slow)
    elif sys.argv[1] == "favourable":
        favourable(fast)
    elif sys.argv[1] == "cut":
        cut(fast)
    else:
        raise ValueError("Choose anchor, favourable or cut")
