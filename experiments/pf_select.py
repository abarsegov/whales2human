"""Select same-file examples on the 26 previously inspected T-1060 dates."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

FS = 16000
LENGTH = {"amar384": .4914, "amar509": .4924, "amar679": .4779, "amar705": .4920}
SEP = np.cos(np.deg2rad(20))


def candidates(name, track, x, width=4):
    stamps = np.rint(track[:, 0]*FS).astype(int)
    marks = track[:, -1].astype(int)
    angles = track[:, 1:4]
    assert np.allclose(np.linalg.norm(angles, axis=1), 1.)
    # Keep each of the four foreground peaks isolated in the accepted list.
    d = np.diff(stamps, prepend=-FS, append=len(x)+FS)
    clear = (d[:-1] > 256) & (d[1:] > 256)
    left = np.searchsorted(stamps, stamps-1920-256)
    right = np.searchsorted(stamps, stamps-1920+256, side="right")
    out, counts = [], Counter()
    for label in sorted(set(marks)-{-1}):
        ii = np.flatnonzero(marks == label)
        if len(ii) < width:
            continue
        for ids in np.lib.stride_tricks.sliding_window_view(ii, width):
            t = stamps[ids]
            dt = np.diff(t)
            if min(dt) < 4000 or max(dt) > 32000:
                counts["interval"] += 1
                continue
            u = angles[ids]
            if min(u@u[1]) < np.cos(np.deg2rad(8)):
                counts["direction"] += 1
                continue
            if t[0] < 2240 or t[-1] > len(x)-2240 or (width == 3 and t[2]+32000 > len(x)):
                counts["edge"] += 1
                continue
            if not clear[ids].all():
                counts["other"] += 1
                continue
            k = ids[2]
            if left[k] != right[k]:
                counts["background"] += 1
                continue
            c = int(t[2])
            if any(np.max(abs(x[j-128:j+128])) >= .999 for j in (*t, c-1920)):
                counts["clip"] += 1
                continue
            if not x[c-64:c+64].any():
                counts["zero"] += 1
                continue
            key = sha256(f"{name}:{c}".encode()).digest()
            out.append((key, c, label, t, u))
    counts["kept"] = len(out)
    return sorted(out, key=lambda z: z[0]), counts


def apart(a, b, sec):
    return (a[2] != b[2] and abs(a[1]-b[1]) >= sec*FS
            and a[4][1] @ b[4][1] <= SEP)


def select(records):
    pool = list(records)
    chosen = []
    while len(chosen) < 12:
        pair = next(((a, b) for i, a in enumerate(pool)
                     for b in pool[i+1:] if apart(a, b, 12)), None)
        if pair is None:
            break
        a, b = pair
        chosen.append((a, b))
        pool = [z for z in pool if min(abs(z[1]-v[1]) for v in (a, b)) > 8*FS]
    return chosen


def build(track_path, data, out, source, wide=None):
    sys.path.insert(0, str(source.resolve()))
    for f, digest in [("adeon_listener.py","e43937eb6a565e5d13cdb54829a8c938fecc6e3d6b7d77e04c67a82a4a18ab27"),
                      ("adeon-listener.sha256","ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5")]:
        assert sha256((source/f).read_bytes()).hexdigest() == digest
    import adeon_listener as ad
    manifest = ad.HOLDOUT_MANIFEST
    assert len({s.date_utc for s in manifest}) == len(manifest) == 26
    digests = ad.load_sha256_map(source/"adeon-listener.sha256")
    tracks = np.load(track_path)
    totals, ledger, pack = Counter(), [], {}
    sizes = []
    print("site recorder date candidates pairs")
    for sp in manifest:
        name = sp.filename
        assert str(tracks[name+"_meta"][1]) == digests[name]
        x = ad.load_flac_4ch(data/name, digests[name])
        records, counts = candidates(name, tracks[name], x)
        totals.update(counts)
        pairs = select(records)
        sizes.append((sp.site, sp.amar, len(pairs)))
        print(sp.site, sp.amar, sp.date_utc, len(records), len(pairs), flush=True)
        for rank, (a, b) in enumerate(pairs, 1):
            other = next((z for z in records if apart(z, a, 8) and apart(z, b, 8)), None)
            row = len(ledger)
            ledger.append((sp.site, sp.amar, sp.date_utc, rank, len(pairs), int(other is not None)))
            for tag, r in zip("ABD", (a, b, other)):
                if r is None:
                    continue
                key = f"{row}{tag}"
                c, times = r[1], r[3]
                pack[key+"p"] = np.stack([x[t-64:t+64] for t in times])
                pack[key+"u"] = r[4]
                pack[key+"s"] = np.array(LENGTH[sp.amar]/sp.c_mps)
                if wide is not None:
                    pack[key+"w"] = np.stack([x[j-1600:j+1600] for j in (c, c-1920)])
                if tag != "D":
                    pack[key+"c"] = np.stack([x[j-256:j+256] for j in (c, c-1920)])
        del x
    print("candidate dispositions", sorted(totals.items()))
    for site in sorted({a[0] for a in sizes}):
        ok = [(dev, n) for s, dev, n in sizes if s == site and n >= 4]
        print(site, len(ok), "supported dates", sum(n for _, n in ok), "pairs",
              sorted(set(dev for dev, _ in ok)))
    print("pairs incl thin", len(ledger))
    if wide is not None:
        with np.load(wide) as orig:
            assert set(orig.files) == {"ledger"} | {k for k in pack if not k.endswith("w")}
            assert np.array_equal(np.array(ledger, dtype=str), orig["ledger"])
            assert all(np.array_equal(pack[k], orig[k]) for k in orig.files if k != "ledger")
            print("exact previous inputs", len(orig.files))
    with out.open("wb") as f:
        np.savez_compressed(f, ledger=np.array(ledger, dtype=str), **pack)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
