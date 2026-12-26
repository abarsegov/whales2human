"""Try all complete millisecond placements, including on the negative controls."""
from pathlib import Path
from itertools import product
import hashlib
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pf_locate import midpoint, mix, weight
from pf_score import PIN, daily, fmt, template

CENTRES = np.arange(64, 1537, 16)


def measure(y, a, b):
    # Algebra of cancel.agreement, broadcasting over placement.
    i, j, k, l = cancel.I, cancel.J, cancel.K, cancel.L

    def cross(v, m, n):
        return v[..., m]*a[:, n]-v[..., n]*a[:, m]
    left = cross(y,i,j)*cross(b,k,l)
    right = cross(y,k,l)*cross(b,i,j)
    power = np.sum(abs(left)**2+abs(right)**2, axis=(1,2))
    num = 2*np.sum((left*right.conj()).real, axis=(1,2))
    return np.divide(num, power, out=np.full_like(num, -np.inf), where=power>0)


def pick(scores):
    j = int(scores.argmax())
    return CENTRES[j], int(scores[j] > .5)


def scan(patch, a, b, check):
    frames = np.lib.stride_tricks.sliding_window_view(patch,128,axis=0)[::16].transpose(0,2,1)
    assert frames.shape == (93,128,4)
    y = np.fft.rfft(frames*cancel.WEIGHTS, axis=1)[:,cancel.BAND,:]
    v = np.minimum(measure(y,a,b), measure(y,b,a))
    if check:
        def one(frame):
            w = cancel.spectra(frame)
            z = cancel.agreement(w,a,b), cancel.agreement(w,b,a)
            return -np.inf if None in z else min(z)
        ref = np.array([one(frame) for frame in frames])
        assert np.allclose(v, ref, atol=1.e-11, rtol=0) and pick(v) == pick(ref)
    return v


def target(scores, t):
    c, hit = pick(scores)
    dist = abs(CENTRES-t)
    return [hit*(abs(c-t)<=64), hit, hit*(abs(c-t)>64),
            np.any(scores[dist<=64]>.5), scores[np.argmin(dist)]>.5]


def run(d, mode):
    rows, first = [], {}
    checked = 0
    digest = hashlib.sha256()
    assert pick(np.full(93, .6)) == (64,1) and pick(np.full(93,.5)) == (64,0)
    for ix, (site, dev, date, rank, n, alt) in enumerate(d["ledger"]):
        if int(n) < 4 or (mode == "third" and not int(alt)):
            continue
        x, y = (weight(d, f"{ix}{tag}") for tag in "AB")
        a, b = (template(d, f"{ix}{tag}", cancel, True) for tag in "AB")
        if mode == "third":
            z = weight(d, f"{ix}D")
            other = template(d, f"{ix}D", cancel, True)
        check = first.setdefault(dev, ix) == ix
        for ms, db in product(range(4), (-6,0,6)):
            t = midpoint(date, int(rank), ms, db, 0)
            clips = mix(x,y,t,ms,db,int(rank))
            scores = scan(clips[0],a,b,check)
            bits = target(scores,t)
            if mode == "third":
                ad = mix(x,z,t,ms,db,int(rank))[0]
                right = scan(ad,a,other,check)
                wrong = scan(ad,a,b,check)
                bits = [bits[0], target(right,t)[0], pick(wrong)[1]]
                checked += 3*93*check
            else:
                bits += [pick(scan(c,a,b,check))[1] for c in clips[1:]]
                bits.append(pick(scan(clips[0],a,b.conj(),check))[1])
                checked += 6*93*check
            rows.append(dict(site=site, dev=dev, date=date, db=db, ms=ms, bits=bits))
            digest.update(bytes(map(int, bits)))
    print(mode, "verified scalar windows", checked, "devices", sorted(first))
    print("settings, correct, any, far, possible, nearest, A, B, noise, copy, conjugate"
          if mode == "scan" else "settings, AB with AB, AD with AD, AD with AB anywhere")
    for site in ("BLE","SAV"):
        group = [r for r in rows if r["site"] == site]
        values = daily(group)
        print(site, len(group), fmt(values.mean(axis=0)))
        if mode == "third":
            print(site, "raw wrong", sum(r["bits"][2] for r in group))
            continue
        leave = (values[:,0].sum()-values[:,0])/(len(values)-1)
        print(site, "omit-date range", fmt((min(leave), max(leave))))
        for label in ("dev", "ms", "db"):
            for lev in sorted({r[label] for r in group}):
                sub = [r for r in group if r[label] == lev]
                print(site, label, lev, len(sub), fmt(daily(sub).mean(axis=0)))
    print("decision sha256", digest.hexdigest())


if __name__ == "__main__":
    mode, path, src = sys.argv[1:]
    assert mode in ("scan","third")
    assert hashlib.sha256((Path(src)/"cancel.py").read_bytes()).hexdigest() == PIN
    sys.path.insert(0, str(Path(src).resolve()))
    import cancel
    with np.load(path) as d:
        run(d,mode)
