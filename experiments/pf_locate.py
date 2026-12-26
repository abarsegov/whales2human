"""Find a measurement window inside a given 100 ms sound patch. No time passed to locate()."""
import hashlib
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.signal.windows import tukey

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pf_score import PIN, daily, fmt, template


def locate(patch, channels, verify):
    assert patch.shape == (1600, 4)
    if verify:
        diff = np.zeros((1600, channels))
        diff[1:] = patch[1:, :channels]-patch[:-1, :channels]
        e = np.einsum("ij,ij->i", diff, diff)
        # Independent expression of a Tukey taper with alpha = .5.
        k = np.arange(128)
        edge = np.minimum(k, 127-k)
        taper = .5-.5*np.cos(np.pi*np.minimum(1, 4*edge/127))
        score = np.lib.stride_tricks.sliding_window_view(e, 128) @ (taper**2)
    else:
        v = patch[:, :channels]
        e = np.sum(np.diff(v, axis=0, prepend=v[:1])**2, axis=1)
        score = np.convolve(e, tukey(128, .5)**2, mode="valid")
    return int(score.argmax())+64


def detect(patch, a, b, channels, method, verify):
    def call(clip, other):
        if verify:
            return int(min(method.scores(clip, a, other)) > .5)
        return int(method.decide(method.spectra(clip), a, other) == 1)
    pos = locate(patch, channels, verify)
    clip = patch[pos-64:pos+64]
    return pos, call(clip, b), call(clip, b.conj())


def weight(d, key):
    x = d[key+"w"].astype(float)
    assert x.shape == (2, 3200, 4)
    return x/np.linalg.norm(x[0, 1536:1664])


def mix(x, y, t, ms, db, rank):
    half = 8*ms*(1 if rank%2 else -1)
    a0 = 1600-t+half
    b0 = 1600-t-half
    assert a0 >= 48 and b0 > 0 and max(a0,b0) <= 1600
    a, na = x[:, a0:a0+1600]
    b, nb = 10**(db/20)*y[:, b0:b0+1600]
    return a+b, a+nb, na+b, na+nb, a+.5*x[0,a0-48:a0+1552]+nb


def midpoint(date, rank, ms, db, k):
    seed = f"{date}:{rank}:{ms}:{db}:{k}".encode()
    return 160+int(hashlib.sha256(seed).hexdigest(), 16)%1281


def evaluate(data, mode, method, verify):
    runs = [(0, 4)] if mode != "stress" else [(0, 1)]+[(i,4) for i in range(1,5)]
    trials = {j: [] for j in runs}
    for ix, (site, dev, date, rank, n, alt) in enumerate(data["ledger"]):
        rank, n = int(rank), int(n)
        if n < 4 or (mode == "third" and int(alt) == 0):
            continue
        x, y = (weight(data, f"{ix}{tag}") for tag in "AB")
        a, b = (template(data, f"{ix}{tag}", method, True) for tag in "AB")
        if mode == "third":
            z = weight(data, f"{ix}D")
            other = template(data, f"{ix}D", method, True)
        for (k, ch), ms, db in product(runs, range(4), (-6, 0, 6)):
            t = midpoint(date, rank, ms, db, k)
            clips = mix(x, y, t, ms, db, rank)
            pos, found, conj = detect(clips[0], a, b, ch, method, verify)
            delta = abs(pos-t)
            hit = int(found and delta <= 64)
            if mode == "third":
                substitute = mix(x,z,t,ms,db,rank)[0]
                where, wrong, _ = detect(substitute, a, b, ch, method, verify)
                newpos, true, _ = detect(substitute, a, other, ch, method, verify)
                assert where == newpos
                bits = [hit, int(true and abs(where-t)<=64), wrong]
            else:
                controls = [detect(c, a, b, ch, method, verify)[1] for c in clips[1:]]
                oracle = clips[0][t-64:t+64]
                if verify:
                    oracle_hit = min(method.scores(oracle, a, b)) > .5
                else:
                    oracle_hit = method.decide(method.spectra(oracle), a, b) == 1
                bits = [hit, oracle_hit, found, *controls, conj, delta>16, delta>32, delta>64]
            trials[k,ch].append(dict(site=site, dev=dev, date=date, rank=rank, ms=ms, db=db,
                                     where=pos, t=t, bits=bits))
    return trials

def show(trials, mode, ledger):
    for (k,ch), rows in trials.items():
        print("repeat, channels", k, ch, "raw settings", len(rows))
        if mode == "third":
            print("AB with AB, AD with AD, AD with AB anywhere")
        else:
            print("recovery oracle anywhere A B noise copy conjugate err>1ms >2 >4")
        for site in ("BLE", "SAV"):
            group = [r for r in rows if r["site"] == site]
            z = daily(group)
            avg = z.mean(0)
            print(site, len(group), fmt(avg))
            if mode == "third":
                total = sum(v[0] == site and int(v[4])>=4 for v in ledger)
                print(site, "coverage", len(group)//12, total, "wrong passes",
                      sum(r["bits"][2] for r in group))
                continue
            print(site, "gates", [bool(x) for x in (avg[0]>=.5, avg[1]-avg[0]<=.1,
                  max(avg[3:7])<=.05, avg[0]-avg[7]>=.2)])
            leave = (z[:,0].sum()-z[:,0])/(len(z)-1)
            print(site, "omit-date range", fmt((min(leave), max(leave))))
            for tag in ("dev", "db", "ms"):
                for level in sorted({r[tag] for r in group}):
                    subset = [r for r in group if r[tag] == level]
                    print(site, tag, level, len(subset), fmt(daily(subset).mean(0)))
        h = hashlib.sha256()
        for r in rows:
            h.update(int(r["where"]).to_bytes(2, "big"))
            h.update(bytes(map(int, r["bits"])))
        print("positions and decisions sha256", h.hexdigest())


if __name__ == "__main__":
    mode, datafile, src = sys.argv[1:4]
    assert mode in ("nominal", "stress", "third")
    verify = "--verify" in sys.argv
    if verify:
        import pf_verify as method
    else:
        assert hashlib.sha256((Path(src)/"cancel.py").read_bytes()).hexdigest() == PIN
        sys.path.insert(0, str(Path(src).resolve()))
        import cancel as method
    with np.load(datafile) as data:
        show(evaluate(data, mode, method, verify), mode, data["ledger"])
