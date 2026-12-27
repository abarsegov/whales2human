"""BDR. Hindsight bounds on the original group-held-out T-3404 predictions."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bdr_verify import verify

CAP = np.log(1.05)
REFERENCE = "18acb633a670b18a8745b88fb90b8d2daaa80a2697abd79480486137f9edb106"
EXPECTED = {
    "199": (434, 111, 104892, 105528), "182": (138, 34, 150804, 148482),
    "186": (301, 88, 113433, 113599), "244": (203, 88, 83728, 84021),
    "255": (436, 232, 151892, 152191), "259": (335, 187, 88273, 88391)
}


def extract(path):
    parent = HERE / "paired-effort.py"
    assert sha256(parent.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == REFERENCE
    api = runpy.run_path(str(parent))
    log = StringIO()
    with redirect_stdout(log):
        tracks = api["read"](Path(path))
        api["run"](tracks, 0)
    owners, pairs = {}, {}
    for group in api["GROUPS"]:
        g, tags = group[:3], group.split()
        pairs[g] = {}
        for a, b in zip(tags, tags[1:] + tags[:1]):
            pairs[g][a, b] = []
            for row in tracks[b].row:
                assert row not in owners
                owners[row] = (g, a, b)
    seen = set()
    for line in log.getvalue().splitlines():
        if not line.startswith("case "):
            continue
        _, g, row, *values = line.split()
        row = int(row)
        date, a, b = owners[row]
        assert g == date and row not in seen and len(values) == 8
        seen.add(row)
        bucket = pairs[g][a, b]
        assert not bucket or bucket[-1][0] < row
        bucket.append((row, *map(float, values)))
    assert len(seen) == 1847 and sum(map(len, pairs.values())) == 13
    return {g: [np.array(v)[:, 1:] for v in sub.values()] for g, sub in pairs.items()}


def columns(data, earlier=False):
    y, recent, old, forecast, _, _, pr, po = data.T
    return y-forecast, old if earlier else recent, po if earlier else pr


def raw(err, x):
    norm, cross = x @ x, x @ err
    free = cross/norm if norm > 0 else 0.
    steps = np.array([free, np.clip(free, -CAP, CAP)])
    return steps*(2*cross-norm*steps)


def anchor(groups, verbose):
    total = np.zeros(3)
    assert list(groups) == list(EXPECTED)
    for g, pairs in groups.items():
        data = np.vstack(pairs)
        err, cue, q = columns(data)
        hist = err @ err / len(data)
        fixed = np.mean((data[:, 0]-data[:, 4])**2)
        np.testing.assert_allclose(err-CAP*(cue-q), data[:, 0]-data[:, 4], atol=1e-12, rtol=0)
        row = len(data), int(cue.sum()), round(hist*1e6), round(fixed*1e6)
        assert row == EXPECTED[g], (g, row)
        gain = raw(err, cue-q)
        np.testing.assert_allclose(gain, verify(err, cue, q, CAP)[:2], rtol=0, atol=1e-9)
        total += [hist, *(gain / len(data))]
        if verbose:
            print(g, "directions", len(pairs), "n recent history fixed", *row)
    free, capped = 100*total[1:]/total[0]
    assert abs(free-.76481) < .00001
    if verbose:
        print(f"date ceilings (%) free {free:.8f} capped {capped:.8f}")
        print("all six history and fixed losses in millionths verified")


def ratios(scores, omit=None):
    pooled = sum(v for g, v in scores.items() if g != omit)
    return 100*pooled[1:]/pooled[0]


def display(name, vals):
    print(name, " ".join(f"{v:.6f}" for v in vals))


def directions(groups):
    scores = {}
    print("date baseline and maximum reductions in millionths, recent free cap, older free cap")
    for g, pairs in groups.items():
        total = np.zeros(5)
        for data in pairs:
            for k in (0, 1):
                err, cue, q = columns(data, k)
                gain = raw(err, cue-q)
                np.testing.assert_allclose(gain, verify(err, cue, q, CAP)[:2], atol=1e-9, rtol=0)
                total[1+2*k:3+2*k] += gain
            total[0] += err @ err
        scores[g] = total / sum(map(len, pairs))
        display(g, scores[g]*1e6)
    display("equal-date saving (%)", ratios(scores))
    print("free recent reaches 1%", bool(ratios(scores)[0] >= 1))


def nested(err, cue, q):
    # Residualize the binary cue against the nuisance span [1, q].
    z, v = cue - cue.mean(), q - q.mean()
    if np.ptp(q) > 0:
        z -= (z @ v)/(v @ v)*v
    d = z @ z
    return (z @ err)**2/d if d > 1e-20 else 0.


def control(groups):
    rng = np.random.Generator(np.random.PCG64(42513404))
    scores = {}
    draws = np.zeros(9999)
    for g, pairs in groups.items():
        total = np.zeros(5)
        n = sum(map(len, pairs))
        for data in pairs:
            for k in (0, 1):
                err, cue, q = columns(data, k)
                free, capped = raw(err, cue-q)
                extra = nested(err, cue, q)
                np.testing.assert_allclose([free, capped, extra], verify(err, cue, q, CAP),
                                           atol=1e-9, rtol=0)
                total[1+k] += free
                total[3+k] += extra
                if k == 0:
                    # Cache every possible roll. Re-optimize the cue for each.
                    vals = np.array([nested(err, np.roll(cue, r), q) for r in range(len(data))])
                    for r in {0, 1 % len(data), len(data)//2, len(data)-1}:
                        check = verify(err, np.roll(cue, r), q, CAP)[2]
                        assert abs(vals[r] - check) < 1e-9
                    draws += vals[rng.integers(len(data), size=len(draws))] / n
            total[0] += err @ err
        scores[g] = total / n
    draws *= 100/sum(v[0] for v in scores.values())
    print("omitted date, % original history loss saved: free recent, free older, nested recent, nested older")
    ok = True
    for omitted in [None, *groups]:
        vals = ratios(scores, omitted)
        display(omitted or "none", vals)
        ok = ok and vals[2] >= 1 and vals[2] > vals[3]
    observed = ratios(scores)[2]
    cutoff = np.quantile(draws, .95)
    display("rotated recent nested mean and p95 (%)", (draws.mean(), cutoff))
    print("rotations at least observed", int((draws >= observed).sum()), "of", len(draws))
    print("timing specificity gate", bool(ok and observed > cutoff))


def main():
    path, mode = sys.argv[1:]
    groups = extract(path)
    anchor(groups, mode == "anchor")
    if mode == "directions":
        directions(groups)
    elif mode == "control":
        control(groups)
    elif mode != "anchor":
        raise ValueError("use anchor, directions or control")


if __name__ == "__main__":
    main()
