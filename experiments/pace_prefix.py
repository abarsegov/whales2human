"""Audit three published BMH-7 anchors. See pace-prefix-plan.md."""
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from math import log
from pathlib import Path
import csv
import sys

import numpy as np

PARENT = "4e489d10c7d68498f11ff60b812b87a74f106e9c7066f404cd0b21ca9e4789ec"
MANIFEST = "b32375b20ba11d6246b009c076e39b0d940c1f3c14b6ed7804234995309690a2"
CASES = {
    "2023-11-29--21-00-00.flac": [(300, "A#11", "B#0", 12235, -.5, .5),
                                   (350, "B#0", "A#11", 12235, -.5, .5)],
    "2023-12-08--21-00-00.flac": [(370, "A#8", "B#18", 1685, .5, .008)],
}


def check(path, expected):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(path.name)


def read_inputs(path, root):
    check(path, PARENT)
    manifest = root/"bmh-3d-pace.sha256"
    check(manifest, MANIFEST)
    spec = spec_from_file_location("pace", path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    hashes = mod.load_manifest(manifest)
    for name in ["channels.yaml", "bottom_hydrophones.yaml", *CASES]:
        check(root/name, hashes[name])
    meta, positions = mod.load_bmh_geometry(root, hashes)
    dates = {}
    with Path("prefix-views.private.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow("source archive manifest input sha256 group channel coverage clock status".split())
        for name in CASES:
            with mod.sf.SoundFile(str(root/name)) as stream:
                assert stream.samplerate == 200000 and stream.channels == 7
                duration = len(stream)/stream.samplerate
                assert abs(duration-600) < .1
            corrections = mod.get_clock_corrs(meta, mod.flac_midpoint_utc(name))
            dates[name] = corrections
            for label, correction in zip(mod.HIDS, corrections, strict=True):
                writer.writerow(["S09", "10.3929/ethz-b-000722140", MANIFEST, name, hashes[name],
                                 name[:10], label, duration, correction, "spent #1064, no holdout"])
    return mod, mod.TDOASolver3D(positions, c_sound=mod.C_DEFAULT), dates


def verify_blocks(mod, file, t, clicks):
    # A reader with a strict frame budget. Detector internals remain unchanged.
    original = mod.sf.SoundFile

    class Head:
        def __init__(self, name):
            self.f = original(name)
            self.samplerate, self.channels = self.f.samplerate, self.f.channels
            self.left = t*self.samplerate

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.f.close()

        def read(self, frames, dtype):
            chunk = self.f.read(min(frames, self.left), dtype=dtype)
            self.left -= len(chunk)
            return chunk

    try:
        mod.sf.SoundFile = Head
        cut = mod.detect_clicks_7ch(file)
    finally:
        mod.sf.SoundFile = original
    for x, y in zip(clicks, cut, strict=True):
        np.testing.assert_array_equal(x[x < t], y)
    print("prefix samples re-decoded", t, sum(map(len, cut)))


def stats(x, lo):
    gaps = np.diff(x[(x >= lo) & (x < lo+10)])
    good = gaps[(gaps >= .25) & (gaps <= 2.5)]
    if len(good) < 3:
        return None
    q1, med, q3 = np.quantile(good, [.25, .50, .75])
    return med, (q3-q1)/med


def change(first, second):
    return max(-.5, min(.5, log(second[0]/first[0])))


def features(mod, tracks, b, t, delay=0):
    # No B continuation test or future A bin in the selector.
    before = stats(b["t_emit"], t-20)
    now = stats(b["t_emit"], t-10)
    if before is None or now is None:
        return None
    next_bin = stats(b["t_emit"], t+2)
    candidates = []
    for a in tracks:
        if a is b:
            continue
        dist = float(np.linalg.norm(a["xyz"]-b["xyz"]))
        if dist < 400:
            continue
        heard = a["t_emit"]+dist/mod.C_DEFAULT+delay
        x, y = stats(heard, t-20), stats(heard, t-10)
        if x is not None and y is not None:
            candidates.append((dist, -len(heard), a, change(x, y)))
    if not candidates:
        return None
    d, _, a, cue = min(candidates, key=lambda z: z[:2])
    return a, d, np.array([cue, change(before, now), log(now[0]), now[1]]), (
        change(now, next_bin) if next_bin is not None else None)


def link(ref, tracks, t, cap, cor):
    def stamps(w):
        raw = w["t_base"]-cor[w["c0"]]
        return set(w["t_base"][(raw >= t-25) & (raw < min(cap, t+15))])

    old = stamps(ref)
    accepts = []
    for tr in tracks:
        if tr["c0"] != ref["c0"]:
            continue
        new = stamps(tr)
        count = len(old & new)
        if count >= 6 and 2*count > max(len(old), len(new)):
            accepts.append(tr)
    return accepts


def fixed(tracks, cap, cor):
    trimmed = []
    for w in tracks:
        keep = w["t_base"]-cor[w["c0"]] < cap
        trimmed.append(dict(w, t_emit=w["t_emit"][keep], t_base=w["t_base"][keep]))
    return trimmed


def compare(label, tracks, a, b, base, t, mod, cap, cor, delay=0):
    la = link(a, tracks, t, cap, cor)
    lb = link(b, tracks, t, cap, cor)
    print("check", t, label, "tracks", len(tracks), "links", len(la), len(lb), end=" ")
    if len(la) != 1 or len(lb) != 1:
        print("unresolved")
        return
    linked_a, linked_b = la[0], lb[0]
    if linked_a is linked_b:
        print("unresolved: one prefix track")
        return
    res = features(mod, tracks, linked_b, t, delay)
    if res is None:
        print("unavailable")
        return
    selected, dist, x, y = res
    same = selected is linked_a
    dx = np.max(abs(x-base[2]))
    print("same", same, "d", round(dist, 3), "cue", round(x[0], 7),
          "maxdiff", round(dx, 8), "outcome", round(y, 7) if y is not None else None,
          "stable", bool(same and dx <= 1e-6 and abs(dist-base[1]) <= 1))


def main(script, root):
    mod, solver, dates = read_inputs(script, root)
    for name, cor in dates.items():
        file = root/name
        print("decode", name, "correction range s", cor.min(), cor.max(), flush=True)
        clicks = mod.detect_clicks_7ch(file)
        assert len(clicks) == 7
        verify_blocks(mod, file, CASES[name][0][0], clicks)
        tracks = mod.localize_whales(clicks, cor, solver)
        scored, _ = mod.extract_windows_from_whales(tracks, name[:10], name)
        decoy = mod.localize_whales(clicks, cor, solver, decoy=True)
        false_rows, _ = mod.extract_windows_from_whales(decoy, name[:10], name)
        print("tracks and windows", len(tracks), len(scored), "decoy", len(decoy), len(false_rows))
        by_id = {w["src"]: w for w in tracks}
        for t, aid, bid, d, da, y in CASES[name]:
            row = [r for r in scored if (r["t0"], r["a_src"], r["b_src"]) == (t, aid, bid)]
            if len(row) != 1:
                print("unreproduced", t, len(row))
                continue
            r = row[0]
            print("anchor", t, r["d_ab"], r["da"], r["y"])
            if abs(r["d_ab"]-d) > 1 or abs(r["da"]-da) > .001 or abs(r["y"]-y) > .001:
                print("mismatch", t)
                continue
            a, b = by_id[aid], by_id[bid]
            base = features(mod, tracks, b, t)
            if base is None or base[0] is not a:
                print("full selection mismatch", t)
                continue
            ref = [r[k] for k in ("da", "db_prev", "log_ici_b", "iqr_b")]
            if base[3] is None or not np.allclose([base[1], *base[2], base[3]],
                                                 [r["d_ab"], *ref, r["y"]], rtol=0, atol=1e-10):
                print("full feature mismatch", t)
                continue
            # Arrival of the last used detection at its reference receiver,
            # including reference travel time, on the raw file clock.
            def last(w, shift, lo, hi):
                z = w["t_emit"]+shift
                mark = w["t_base"][(z >= t+lo) & (z < t+hi)]-cor[w["c0"]]
                return round(float(max(mark)-t), 6)

            print("latest relative to issue A/B/Y", last(a, base[1]/1471., -20, 0),
                  last(b, 0, -20, 0), last(b, 0, 2, 12))
            for shift in (-.1, .1):
                compare("delay"+str(shift), tracks, a, b, base, t, mod, 600, cor, shift)
            for pad in (40, 20, 0):
                cap = t+pad
                compare("fixed+"+str(pad), fixed(tracks, cap, cor), a, b, base, t, mod, cap, cor)
                part = [x[x < cap] for x in clicks]
                early = mod.localize_whales(part, cor, solver)
                compare("refit+"+str(pad), early, a, b, base, t, mod, cap, cor)
            print("finished", t, flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
