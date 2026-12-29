"""Post hoc measurement check on all nominally passing transfer peaks."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from replay import FS, XYZ, fit, axis, input_files

NAMES = ["residual", "correlation", "length", "frequency", "angle", "pass"]
GRID = np.arange(-8, 9)
OFF = np.arange(-16, 17)/16.


def direct(y, k, g):
    """Time-domain check. For even length 256 the interpolation kernel is
    sin(pi*x) / (256*tan(pi*x/256)), taking its limit at zero.
    """
    x = np.hanning(96)[:, None] * y[k-24:k+72]
    pairs = list(combinations(range(4), 2))
    lags = []
    correlations = []
    times = np.arange(-95, 96)
    for i, j in pairs:
        cc = np.correlate(x[:, j], x[:, i], "full")
        coarse = int(cc[86:105].argmax())-9
        trial = coarse + OFF
        diff = trial[:, None] - times[None, :]
        z = np.pi*diff/256
        kernel = np.sinc(diff) * np.divide(z, np.tan(z), out=np.ones_like(z), where=z!=0)
        a = kernel @ cc
        correlations.append(a.max()/np.sqrt((x[:, i] @ x[:, i]) * (x[:, j] @ x[:, j])))
        mid = max(1, min(31, int(a.argmax())))
        left, centre, right = a[mid-1:mid+2]
        den = left - 2*centre + right
        step = .5 * (left-right)/den if den else 0.
        lags.append(trial[mid] + min(.5, max(-.5, step))/16)
    model = np.stack([XYZ[i]-XYZ[j] for i, j in pairs])*FS/1500.
    v = np.linalg.solve(model.T @ model, model.T @ lags)
    norm = np.sqrt(v @ v)
    residual = np.sqrt(np.mean((model @ v - lags)**2))
    # Independent centroid using a direct Fourier matrix in the band.
    f = np.arange(32, 122) * 62.5
    z = np.exp(-2j*np.pi*np.outer(f/FS, np.arange(96))) @ x
    power = (abs(z)**2).sum(axis=1)
    centroid = np.dot(f, power)/power.sum()/1000.
    dot = (v/norm) @ g
    angle = np.degrees(np.arccos(np.clip(dot, -1, 1)))
    passed = (residual < .5, min(correlations) > .4, .88 < norm < 1.12, centroid < 4.6,
              dot > np.cos(np.radians(3))+1e-9)
    return np.array([residual, min(correlations), norm, centroid, angle]), next(
        (i for i, p in enumerate(passed) if not p), 5)


def run(folders):
    panels = defaultdict(list)
    maximum = 0.
    checks = 0
    for name, probes, blocks in input_files(folders):
        for centre, i, method, p, c, old, meta in probes:
            if method != "transfer" or meta["hit"] != "1" or meta["stage"] != "5":
                continue
            g = axis(c)
            sec, off = divmod(int(meta["peak"]), FS)
            y = np.concatenate([blocks[sec+t][1] for t in (-1, 0, 1)])
            scan = []
            for shift in GRID:
                k = FS+off+shift
                v, stage = fit(y, k, g)
                if i in (168, 220):
                    check, level = direct(y, k, g)
                    maximum = max(maximum, float(abs(v-check).max()))
                    assert stage == level and maximum <= 1e-5
                    checks += 1
                scan.append(stage)
            assert scan[8] == 5
            panels[p["kind"]].append((c["day"], int(c["case"]), scan))
    assert checks == 34
    print("Time-domain check: 34 stages and metric vectors agree within 1e-5")
    assert [len(panels[k]) for k in ("visible","gap")] == [285,4]
    print("offset samples", *GRID)
    for group in ("visible", "gap"):
        panel = sorted(panels[group])
        stage = np.array([p[2] for p in panel])
        alive = stage == 5
        print(group, "passes", *alive.sum(0))
        print("  fails at one or both adjacent samples", int((~alive[:, [7,9]].all(1)).sum()))
        for t in (0,16):
            first = Counter(stage[:, t])
            print("  offset", t-8, "first failures and pass", *(f"{name}={first[i]}" for i, name in enumerate(NAMES)))
        if group == "gap":
            for _, case, values in panel:
                def first_failure(sign):
                    for s in range(1,9):
                        j = values[8+sign*s]
                        if j != 5:
                            return f"{sign*s:+d} {NAMES[j]}"
                    return "none"
                print("  case", case, "closest failing offsets", first_failure(-1), "/", first_failure(1))
        else:
            dates = np.array([p[0] for p in panel])
            diff = alive[:, 0].astype(int) - alive[:, -1].astype(int)
            print("  passes only at -8 / only at +8 / both / neither",
                  (diff == 1).sum(), (diff == -1).sum(),
                  (alive[:,0] & alive[:,-1]).sum(), (~alive[:,0] & ~alive[:,-1]).sum())
            print("  day N failures at -8 and +8, full-sample excess loss at +8 omitting this date (pp)")
            for d in np.unique(dates):
                hit = dates == d
                print(" ", d, hit.sum(), (~alive[hit,0]).sum(), (~alive[hit,-1]).sum(),
                      f"{100*diff[~hit].mean():+.4f}")
            print("  overall excess loss at +8 (pp)", f"{100*diff.mean():+.4f}")


if __name__ == "__main__":
    run(sys.argv[1:])
