"""DRC. Reopen DSC with the actual depth array fit, leaving the old replay intact."""
from hashlib import sha1, sha256
import json
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from depth_sound import FILES, SITE, sources, tracks, match
from drc_verify import calculate
import scan

DEPTH_BLOB = "a89bca1fdadfdd5b02ebf77feac265e36b5bf357"
ORIGINAL = {
    "AMAR705.20200503T153956Z.flac": (
        "1402f054c88d405ef21de749b36c71c8e3677bac2fe134ae70ab0ea59f0327cf",
        "e48a5ca0b7b1fe7d"),
    "AMAR705.20200503T155956Z.flac": (
        "17c215e4590f1bcc066d479143342dca18ade875b4ce3f72fde4fe81b037fdc3",
        "03f55fe9f46457eb"),
}


def replay(folder, calibration, show):
    previous = sources(folder,show)
    raw = calibration.read_bytes()
    assert sha1(b"blob %d\0" % len(raw)+raw).hexdigest()==DEPTH_BLOB
    c = json.loads(raw)["bleAMAR705"]
    assert c["station"]==SITE
    fit = dict(c,T=np.array(c["T"]),up=np.array(c["up"]))
    assert fit["T"].shape==(3,3) and fit["up"].shape==(3,)
    assert abs(np.linalg.norm(fit["up"])-1)<1e-9
    angle = np.degrees(np.arccos(np.clip(fit["up"] @ previous["up"], -1, 1)))
    if show:
        print("Depth calibration blob verified. Vertical difference", f"{angle:.6f}", "degrees")
    real = scan.track
    checked = set()

    def inspected(args):
        path, cal, depth = args
        assert cal is fit and depth==868
        name = path.stem+".flac"
        with np.load(path) as z:
            d = z["d"]
            digest = sha256(d.astype("<f4").tobytes()).hexdigest()
            times = np.rint(d[:,0].astype(float)*16000).astype("<i4")
            clock = sha256(times.tobytes()).hexdigest()
        assert digest == ORIGINAL[name][0]
        key, result = real(args)
        checked.add(name)
        if show:
            print(name, "trains",len(result[0]),"unchanged detections",
                  "sample SHA256",clock,"prefix agrees",clock.startswith(ORIGINAL[name][1]))
        return key, result

    try:
        scan.track = inspected
        files, linked = tracks(folder, fit, show)
    finally:
        scan.track = real
    assert checked == set(FILES)
    saved, current, passed = match(files, show)
    valid = linked and passed and len(saved)==7
    print("Attribution gate", "PASS" if valid else "FAIL")
    return valid, files, saved, current


def contributors(f, b, t, verbose):
    import depth_checks as checks
    near = {}
    own = None
    for i, x in enumerate(f["whales"]):
        if i != b and not f["apart"][i,b]:
            continue
        far = checks.range_before(x, t, True)
        m = (x["t"] >= t-66) & (x["t"] < t-6) & x["paired"]
        n = int(m.sum())
        span = np.ptp(x["t"][m]) if n else 0.
        move = None if far is None else checks.move(x, 868., t-66, t-6, far)
        valid = move is not None and np.isfinite(move[0])
        if verbose:
            flag = "valid" if valid else ("no earlier range" if far is None else "no rate")
            estimates = f"{move[0]:+.4f} m/s {move[1]:.1f} m" if valid else "-"
            print(" ", "focal" if i==b else "other", i, n, f"{span:.3f}s", flag, estimates)
        if valid:
            assert n >= 12 and span >= 36
            if i == b:
                own = move
            else:
                near[i] = move
    return own, near


def compare(old, fresh):
    left, right = set(old), set(fresh)
    return (sorted(left & right), sorted(right-left), sorted(left-right))


def attribution(files, saved, current):
    import depth_checks as checks
    from dsc_verify import trace
    from fractions import Fraction
    predict = run_path(str(HERE/"depth-refresh/score.py"))["predict"]
    targets = [(k, 0, t-j) for k, (_, _, t) in FILES.items() for j in (120, 0)]
    actual = trace(checks, files, targets)
    print("Contributor audit. Paired detections, span, valid move per track")
    both = True
    for f in files:
        name = f["name"]
        t = FILES[name][2]
        for s in (t-120, t):
            q = (name, 0, s)
            print(name, s, "contributors", actual[q])
            own, near = contributors(f, 0, s, True)
            assert own is not None and tuple(sorted(near)) == actual[q]
            x = current[q]
            got = [own[0], own[1], *np.mean(list(near.values()), axis=0)]
            np.testing.assert_allclose(got, [x[4], 500*x[6], x[11], 500*x[12]], atol=1e-9, rtol=0)
            print("  group",f"{got[2]:+.4f} m/s, {got[3]:.1f} m")
        q0, q1 = (name, 0, t-120), (name, 0, t)
        first, last = actual[q0], actual[q1]
        stable = first==last and len(first)==1
        both &= stable
        print("Shared, gained, lost", *compare(first, last), "stable singleton", stable)
        p = predict(saved[q1], saved[q0], 120)
        y = Fraction(saved[q1]["next_rate"])
        a, b = calculate(saved[q1], saved[q0])
        assert a == p["F"] and b == p["projected"]
        gain = (b-y)**2-(a-y)**2
        assert gain == (b-a)*(b+a-2*y)
        print("Y, F, P", *(f"{float(z):+.6f}" for z in (y,a,b)),
              "P minus F loss",f"{float(gain):+.9f}")
        for shift in (-6,6):
            pair = [contributors(f,0,s+shift,False) for s in (t-120,t)]
            print(" shift",shift,"focal valid", *(own is not None for own,z in pair),
                  "old/current", *(sorted(z) for own,z in pair),
                  "same memberships", [tuple(z) for own,z in pair]==[first,last])
    print("Both updates kept one identical local ID",both)
    print("Checks of traced memberships, means and exact forecast algebra passed")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode = sys.argv[1]
    valid, files, saved, current = replay(Path(sys.argv[2]), Path(sys.argv[3]), mode=="gate")
    if mode=="trace":
        if not valid:
            raise SystemExit("Inconsistent replay. No attribution.")
        attribution(files,saved,current)
    elif mode!="gate":
        raise ValueError(mode)
