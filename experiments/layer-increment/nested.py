"""T-5200 plus a joint forecast. Read only the pinned public Git objects."""
from contextlib import redirect_stdout
from hashlib import sha1, sha256
from pathlib import Path
from types import ModuleType
import io
import math
import random
import subprocess
import tempfile

import numpy as np

BASE = "78a081996c67239df27178f3bed317eab64bed8d"
FOLDER = "experiments/lagged-depth-layer/"


def git(name, oid=None):
    buf = subprocess.check_output(["git", "show", BASE + ":" + name],
                                  cwd=Path(__file__).resolve().parents[2])
    if oid:
        assert sha1(b"blob " + str(len(buf)).encode() + b"\0" + buf).hexdigest() == oid
    return buf


def rebuild(top):
    plan = git(FOLDER + "plan.md", "0c6406913f4175aac3a1b783d8e1b94df58f0da1")
    src = git(FOLDER + "analyze.py", "ae22da82ec502ff6554acd99cdbdb5469e5761e9")
    paths = {FOLDER + "plan.md": plan}
    for line in plan.decode().split("```text\n")[1].split("```")[0].splitlines():
        h, name = line.split()
        assert name.startswith("experiments/") and ".." not in name
        paths[name] = git(name)
        assert sha256(paths[name]).hexdigest() == h
    assert len(paths) == 17
    for name, data in paths.items():
        path = top / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    t = ModuleType("lagged")
    t.__file__ = str(top / FOLDER / "analyze.py")
    exec(compile(src, t.__file__, "exec"), vars(t))
    p = t.parent()
    with redirect_stdout(io.StringIO()):
        early, later = [p.sample(d) for d in (True, False)]
    dev, ev = map(p.observed, (early, later))
    beta = p.predict(dev, early + later, 1)["P"]
    base = t.pool(t.group(t.errors(ev, beta=beta)).values())
    assert [len(early), len(dev), len(later), len(ev)] == [2034, 1115, 3583, 2085]
    assert [round(math.sqrt(x), 4) for x in base] == [178.2705, 155.7672]
    assert round(beta, 8) == .22459852
    print("parent H P slope", *(f"{math.sqrt(v):.4f}" for v in base), f"{beta:.8f}")
    cat = t.index(p)
    match = t.find(cat, set(map(p.recording, early + later)), False)
    for r in early + later:
        if p.recording(r) in match:
            rec, f, r["L"], gap = match[p.recording(r)]
            assert rec == r["rec"] and (f < "2019") == (r["file"] < "2019")
            assert gap >= 0 and 600 <= t.timestamp(r["file"]) - t.timestamp(f) <= 3600
            r["delta"] = r["A"] - r["L"]
    tr, te, issues = [[r for r in rows if "L" in r] for rows in (dev, ev, later)]
    blocks = t.group(t.errors(te, match, beta=beta))
    counts = len(tr), len(set(map(p.recording, tr))), len(te), len(set(map(p.recording, te))), len(blocks)
    assert counts == (1108, 137, 2050, 326, 22)
    losses = t.pool(blocks.values())
    assert [round(math.sqrt(v), 4) for v in losses] == [179.2266, 156.5214, 158.6118]
    print("matched train files test files blocks issued missing", *counts, len(issues), len(issues)-len(te))
    center = p.dot(p.weights(dev), [r["A"] for r in dev])
    x = [r["L"] - center for r in tr]
    wx = [w*v for w, v in zip(p.weights(tr), x)]
    y = [r["y"] - r["P"] + beta*(r["A"] - center) for r in tr]
    slope = p.dot(wx, y) / p.dot(wx, x)
    assert round(slope, 8) == .56453169
    free = t.pool(t.group(t.errors(te, match, beta=beta, change=slope-beta, center=center)).values())[-1]
    assert round(math.sqrt(free), 2) == 143.99
    print("matched H P lag free_lag free_slope", *(f"{math.sqrt(v):.4f}" for v in losses+[free]),
          f"{slope:.8f}")
    return t, p, tr, issues


def fit(p, tr, issues, keys, offset=None):
    def matrix(rows):
        return np.array([[1.] + [r[k] for k in keys] for r in rows])

    def anchor(r):
        return r[offset] if offset else 0.

    w = np.sqrt(p.weights(tr))
    y = np.array([r["y"] - anchor(r) for r in tr])
    x = matrix(tr)
    z = matrix(issues)
    coef, _, rank, _ = np.linalg.lstsq(x*w[:, None], y*w, rcond=None)
    assert rank == len(keys)+1
    pred = z @ coef + [anchor(r) for r in issues]
    # Cross-check unscaled SVD with parent's centered standardized elimination.
    alt = [dict(r, y=r["y"]-anchor(r)) for r in tr]
    a, b = p.fit(alt, keys, 0)
    check = [a + anchor(r) + math.fsum(r[k]*v for k, v in b.items()) for r in issues]
    assert np.max(abs(pred - check)) < 1e-6
    if "delta" not in keys:
        # Replacing A by L in the joint model adds a zero column.
        dup = np.column_stack([x, np.zeros(len(tr))])
        fake = np.linalg.lstsq(dup*w[:, None], y*w, rcond=None)[0]
        assert np.max(abs(z @ fake[:-1] - z @ coef)) < 1e-6
    return pred, dict(zip(keys, coef[1:]))


def pair(p, tr, issues, keys, offset=None):
    prior, c0 = fit(p, tr, issues, keys+("L",), offset)
    joint, c1 = fit(p, tr, issues, keys+("L", "delta"), offset)
    print("slopes earlier_L joint_L joint_delta", *(f"{x:.7f}" for x in (c0["L"], c1["L"], c1["delta"])))
    return [(r, [(float(a)-r["y"])**2, (float(b)-r["y"])**2])
            for r, a, b in zip(issues, prior, joint) if r["y"] is not None]


def gain(row):
    return 100*(1-row[1]/row[0])


def stats(t, label, pairs, details=False):
    blocks = t.group(pairs)
    units = list(blocks.values())
    mse = t.pool(units)
    n = len(units)
    rng = random.Random(2331)
    boot = sorted(gain(t.pool(rng.choices(units, k=n))) for _ in range(20000))
    omit = [gain(t.pool(units[:i] + units[i+1:])) for i in range(n)]
    print(label, len(pairs), sum(x[0] for x in units), n,
          t.numbers([*map(math.sqrt, mse), gain(mse), boot[499], boot[19499], min(omit), max(omit)]))
    if details:
        equal = t.pool([(1, a/k, b/k) for k, a, b in units])
        print("equal_block", t.numbers([*map(math.sqrt, equal), gain(equal)]))
        print("omit date files rmse0 rmse1 within_gain deletion_gain")
        for (d, (k, a, b)), without in zip(blocks.items(), omit):
            print("omit", d, k, t.numbers([math.sqrt(a/k), math.sqrt(b/k), gain([a,b]), without]))


def main():
    with tempfile.TemporaryDirectory() as root:
        t, p, tr, issues = rebuild(Path(root))
    print("sample rows files blocks rmse0 rmse1 gain_pct lo hi omit_min omit_max")
    primary = pair(p, tr, issues, p.H)
    stats(t, "H", primary, True)
    for name in (t.LEFT, t.RIGHT):
        stats(t, name, [(r, x) for r, x in primary if r["rec"] == name])
    for miss in (True, False):
        stats(t, "B_missing" if miss else "B_seen",
              [(r, x) for r, x in primary if (r["current"] is None) == miss])
    stats(t, "E", pair(p, tr, issues, p.E))
    stats(t, "H_locked", pair(p, tr, issues, (), "H"))
    print("input hashes, nesting null, gaps and independent linear solvers passed")


if __name__ == "__main__":
    main()
