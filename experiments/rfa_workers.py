"""Do the real read workers inherit geometry? Offline, synthetic, no archive calls."""
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "pacific-boxes"))
import box
import hear
import refill

DEPTH = 641
BEARINGS = tuple(range(0,360,45))
RATE = 64000
# Bypass the screen on purpose. The old worker needs a passing summary,
# the repair receives an already rejected one with a high count.
PASSED = [RATE,1,105,53,15,15,12,0,0,""]
REJECTED = np.array([105,53,15,12,15,0])


def fixture():
    rng = np.random.default_rng(425928)
    t = np.arange(RATE)/RATE
    signals = {}
    for az in BEARINGS:
        a,e = np.deg2rad([az,20])
        u = np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
        delay = -(box.HYD-box.HYD.mean(axis=0)) @ u / 1500.
        for channel, shift in enumerate(delay):
            y = rng.normal(0,.001,size=RATE)
            for t0 in (.09,.22,.38,.54,.72,.91):
                dt = t-(t0+shift)
                y += .3*np.cos(2*np.pi*4500*dt)*np.exp(-.5*(dt/.000095)**2)
            signals[f"{az}-{channel}"] = y.astype("f4")
    return signals


def setup(correct):
    # Replace only file acquisition and the single-channel screen.
    hear.read = fixture().__getitem__
    hear.seek.look = lambda x, fs: PASSED
    if correct:
        box.use(DEPTH)


def same(a,b):
    return a.shape == b.shape and np.allclose(a,b,rtol=0,atol=1e-6)


def run(args):
    how, folder = args
    rows = []
    for az in BEARINGS:
        names = [f"{az}-{ch}" for ch in range(4)]
        saved = []
        for label in ("original","repair"):
            p = folder/f"{label}-{az}.npz"
            if label == "original":
                assert hear.detect((names,p,how)) == 2
            else:
                assert refill.read((names,p,REJECTED,how)) == 1
            with np.load(p,allow_pickle=False) as z:
                assert z["heard"] and np.array_equal(z["screen"],
                    REJECTED if label=="repair" else PASSED[2:8])
                saved.append((z["d"],z["noise"]))
        assert all(same(m,n) for m,n in zip(*saved,strict=True))
        rows.append(saved[1][0])
    geometry = "Canadian" if same(hear.L.VERT,box.HYD-box.HYD.mean(axis=0)) else "other"
    return geometry,float(np.linalg.norm(hear.L.DELTA[0])),rows


def folder(root,label):
    p = Path(root)/label/"clicks"
    p.mkdir(parents=True)
    return p


def report(label,r,ref):
    geometry,edge,rows = r
    matches = sum(int(same(a,b)) for a,b in zip(rows,ref,strict=True))
    print(f"{label}: {geometry}, first spacing {edge:.4f} m,",
          "kept",*[len(d) for d in rows],"total",sum(map(len,rows)),
          "matches",matches,"of",len(ref))
    return matches


def main():
    methods = mp.get_all_start_methods()
    print("Start methods:",*methods)
    print("Azimuths (degrees):",*BEARINGS)
    how = dict(box.use(DEPTH),thr=hear.THR)
    setup(False)
    with TemporaryDirectory() as root:
        ref = run((how,folder(root,"parent")))
        assert ref[0] == "Canadian" and all(len(z) for z in ref[2])
        report("parent",ref,ref[2])
        for method in ("spawn","forkserver","fork"):
            if method not in methods:
                continue
            for fix in (False,True):
                label = method+("-initialized" if fix else "-parent-only")
                with ProcessPoolExecutor(1,mp_context=mp.get_context(method),
                                         initializer=setup,initargs=(fix,)) as executor:
                    result = executor.submit(run,(how,folder(root,label))).result()
                hits = report(label,result,ref[2])
                if fix:
                    assert hits == len(BEARINGS) and result[0] == "Canadian"
    print("Within each condition, hear.detect and refill.read agree for every bearing.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
