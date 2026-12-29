"""Match the number of retained qualified tracks in every Hatteras recording."""

from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import roster, check, VERSIONS

N = 999


def identity(x):
    return (x[0], x[1], x[6])


def compare(full, version, seed):
    selected = {identity(x) for x in roster(version)}
    ids = [identity(x) for x in full]
    if len(set(ids)) != len(ids) or not selected.issubset(ids):
        raise ValueError("unmatched original track")
    by_rec = defaultdict(list)
    for j, key in enumerate(ids):
        by_rec[key[:2]].append(j)
    counts = np.array([key in selected for key in ids])
    exposure = np.zeros((N+1,len(full)))
    rng = np.random.default_rng(seed)
    free = 0
    for rec, index in sorted(by_rec.items()):
        size = int(counts[index].sum())
        if size == 0:
            continue
        weight = size**(-.5)
        exposure[0,index] = counts[index]*weight
        if size == len(index):
            exposure[1:,index] = weight
        else:
            free += 1
            for k in range(1,N+1):
                exposure[k,rng.choice(index,size,replace=False)] = weight
        if not np.all(np.count_nonzero(exposure[:,index],axis=1)==size):
            raise ValueError("incorrect recording count")
    rec = np.array([r[0] for r in full])
    hours = np.array([r[2] for r in full])
    bearings = np.radians([r[4] for r in full])
    slopes = np.array([r[5] for r in full])
    mask = (rec[:,None]!=rec[None,:]) & (np.abs(np.subtract.outer(hours,hours))>720)
    matrix = np.outer(slopes,slopes) * np.cos(np.subtract.outer(bearings,bearings)) * mask

    def scores(w):
        numerator = ((w @ matrix)*w).sum(axis=1)
        denominator = ((w @ np.abs(matrix))*w).sum(axis=1)
        if np.any(denominator == 0):
            raise ValueError("empty comparison")
        return numerator/denominator

    w0 = np.array([[len(by_rec[k[:2]])**(-.5) for k in ids]])
    base, observed, *null = np.r_[scores(w0), scores(exposure)]
    if abs(base-check("whole")[3]) > 1e-8 or abs(observed-check(version)[3]) > 1e-8:
        raise ValueError("point mismatch")
    lo, med, hi = np.percentile(null,[2.5,50,97.5])
    print(version, free, int(len(selected)), f"{observed:+.8f} {lo:+.8f} {med:+.8f} {hi:+.8f}",
          sum(x>=observed for x in null))
    return (int(observed>hi)-int(observed<lo)) if free else 0


if __name__ == "__main__":
    tracks = sorted(roster("whole"),key=identity)
    print("version recordings-with-choice retained observed low median high draws-at-or-above /", N)
    signs = [compare(tracks,v,468000+i) for i,v in enumerate(VERSIONS[1:],1)]
    print("same direction beyond all three envelopes", abs(sum(signs)) == 3)
