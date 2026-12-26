"""CR-01. Pin #3279 source, rebuild its two risk sets and check published endpoints."""
import contextlib
from hashlib import sha256
import io
from pathlib import Path
import sys
from types import SimpleNamespace
from urllib.request import urlopen

import numpy as np


PIN = "10f57b58aaf9aa2067338a0b01a7c6dadf899a66"
PREFIX = "experiments/partner-coda-first-click/"
HASHES = {
    PREFIX + "score.py": "785cfe6dd0d195f1b76ce3410dec9132eb11f351179904fdfe15a5cd6b3791c4",
    PREFIX + "lib.py": "bd08c6a2ce164e8139fc5000c8c1e38e38dbeb7ba1b34b88937982cb356cd26e",
    "tools/s06.py": "7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139",
    "experiments/inputs.sha256": "6669ad80142cec467dc2a51f1e66f4121cc177c2f696edfbd5130e50f9fabbbb",
}


def check(root, fetch=False):
    for key, expected in HASHES.items():
        path = root / key
        if fetch and not path.exists():
            path.parent.mkdir(exist_ok=True, parents=True)
            url = f"https://raw.githubusercontent.com/aklto/whales2human/{PIN}/{key}"
            with urlopen(url, timeout=60) as source:
                data = source.read()
            if sha256(data).hexdigest() != expected:
                raise ValueError(key)
            with path.open("xb") as dest:
                dest.write(data)
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(key)


def shared(r, K, Z, S):
    """One fitted lag per start. Return only the classification, never surface the times."""
    listener, start = r["dive"]
    last = dict(S.dives(Z[listener]))[start]
    k = K[listener]
    lo, hi = k.searchsorted([start-60, last])
    t = next((k[j] for j in range(lo, hi) if S.train_start(k,j)), None)
    if t is None or t >= start+600:
        return False
    clicks = k[(k>=t) & (k<t+60)]
    partner = K[r["P"]] + r["shift"]
    other = partner[(partner>t-6) & (partner<t+66)]
    if not len(other):
        return False
    diffs = other[None,:] - clicks[:, None]
    options = np.unique(diffs[abs(diffs)<=5])
    if not len(options):
        return False
    # Find the largest number of listener clicks with any neighbour at one candidate lag.
    count = np.zeros(len(options), dtype=int)
    first = np.zeros_like(count)
    for j, row in enumerate(diffs):
        ids = np.searchsorted(row, options)
        err = np.minimum(abs(row[np.maximum(0,ids-1)]-options),
                         abs(row[np.minimum(len(row)-1,ids)]-options))
        count += err <= .010
        if j < 14:
            first += err <= .010
    candidates = np.flatnonzero(count==max(count))
    best = candidates[np.argmin(abs(options[candidates]))]
    return bool(2*count[best]>=len(clicks) or 2*first[best]>=min(14,len(clicks)))


def data(root, retag, clicks, folder, *other):
    check(root)
    sys.path.insert(0,str((root/PREFIX).resolve()))
    import score as S
    lib = S.lib
    assert set(lib.s06.choice()) == {"faults","end","compass"}
    C = lib.codas(retag)
    tags = sorted({t for pair in lib.PAIRS for t in pair})
    K = lib.clicks(clicks, tags)
    directories = {}
    for tag in tags:
        places = [f for f in (folder, *other) if (f/lib.prh_name(tag)).is_file()]
        if not places:
            raise FileNotFoundError(lib.prh_name(tag))
        directories[tag] = places[0]
        lib.check_prh(places[0], tag)
    Z = {t:lib.depth(directories[t],t) for t in tags}
    with contextlib.redirect_stdout(io.StringIO()):
        X0, info, counts, listing = S.build(C,K,Z)
    assert counts["risk"]==49 and counts["copied"]==8
    C30, _, history, third = S.cue_features(info, listing)
    X = S.design(X0,history,third)
    y = np.asarray([float(r["ev"]) for r in info])
    groups = np.asarray([r["group"] for r in info])
    elapsed = np.array([r["b"]-r["dive"][1] for r in info])
    unique = {r["dive"]:r for r in info}
    flags = {d:shared(r,K,Z,S) for d,r in unique.items()}
    dive_id = {d:j for j,d in enumerate(unique)}
    dive = np.array([dive_id[r["dive"]] for r in info])
    drop = np.array([flags[r["dive"]] for r in info])
    assert len(unique)==41 and sum(flags.values())==4
    assert set(groups)==set("ABC") and np.isfinite(X).all()
    for name, keep, targets in [
        ("original", np.ones(len(y),bool), (2008,38,111,7,5,"0.49","-37.6877")),
        ("filtered", ~drop, (1843,34,48,3,2,"0.13","0.36"))]:
        a = SimpleNamespace(X=X[keep], y=y[keep], groups=groups[keep], cue=C30[keep].astype(bool),
                            elapsed=elapsed[keep], dive=dive[keep], name=name)
        c = a.cue
        a.cell = np.column_stack((a.elapsed//30,a.X[:,0]//50)).astype(int)
        a.matched = np.full(len(c),np.nan)
        for pair in np.unique(a.cell[c], axis=0):
            here = (a.cell==pair).all(1)
            assert np.any(here & ~c)
            a.matched[here & c] = a.y[here & ~c].mean()
        gain, _, a.pred = S.logo(a.X,c.astype(float),a.y,a.groups)
        check_values = (len(c), int(a.y.sum()), int(c.sum()), len(set(a.dive[c])),
                        int(a.y[c].sum()), f"{sum(a.matched[c]):.2f}",
                        format(gain,".4f" if name=="original" else ".2f"))
        print(name,"steps starts exposed dives exposed-starts matched gain",*check_values)
        assert check_values==targets
        if name=="original":
            assert f"{sum(a.pred[c]):.3f}"=="7.914"
        a.S = S
        yield a


if __name__ == "__main__":
    if sys.argv[1]=="fetch":
        check(Path(sys.argv[2]), True)
        print("Four pinned source files verified")
    else:
        for arm in data(*map(Path,sys.argv[1:])):
            print(arm.name, "empirical, held-out hazard sum", f"{sum(arm.matched[arm.cue]):.8f}",
                  f"{sum(arm.pred[arm.cue]):.8f}")
