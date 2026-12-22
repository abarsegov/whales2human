"""Check the known S07 crop convention against later EC1, without assuming coverage."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_destination as rd


def screen(file, candidates):
    with wave.open(str(file)) as w:
        fs, channels, frames = w.getframerate(), w.getnchannels(), w.getnframes()
        assert w.getsampwidth() == 2
        if not candidates:
            return []
        pcm = np.frombuffer(w.readframes(frames), dtype="<i2").reshape(-1, channels).astype(float)
    sos = butter(4, (2000, min(30000, .45*fs)), fs=fs, output="sos", btype="bandpass")
    power = sosfiltfilt(sos, pcm, axis=0)**2
    floor = np.median(power, axis=0)*100
    radius = round(.002*fs)

    def passes(gaps):
        idx = np.rint((.5+np.cumsum([0.]+gaps))*fs).astype(int)
        values = power[idx[:, None]+np.arange(-radius, radius+1)]
        coherent = np.ptp(values.argmax(axis=1), axis=0) <= fs*.001
        return ((values.max(axis=1) >= floor).all(axis=0) & coherent).any()

    result = []
    for c in candidates:
        gaps = [x/1e9 for x in c.gaps]
        result.append((c, passes(gaps), passes(gaps[::-1]), passes(gaps[-1:]+gaps[:-1])))
    return result


def run(args):
    rc, rows, n, _, _ = rd.inputs(args)
    later = [e for e in rows if e.b.tag in rc.LATER]
    trains = {c for e in later for c in (e.p, e.a, e.b)}
    peak, = [e for e in later if e.b.row == 3793]
    target = peak.p, peak.a, peak.b
    assert [n[c] for c in target] == [11, 9, 9]
    meta = json.loads(args.listing.read_bytes())
    assert meta["sha"] == "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
    hashes = {r["rfilename"]: r["lfs"]["sha256"] for r in meta["siblings"]
              if r["rfilename"].endswith(".wav")}
    assert len(hashes) == 1501
    durations, passed = Counter(), Counter()
    eligible = {c for c in trains if n[c] >= 5 and min(c.gaps, default=0) >= 15_000_000}
    by_tag = Counter()
    for name, digest in sorted(hashes.items()):
        assert name == Path(name).name
        path = args.wav / name
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest
        with wave.open(str(path)) as w:
            rate, frames = w.getframerate(), w.getnframes()
        cand = [c for c in trains if c.end is not None and
                abs((rc.S+sum(c.gaps))*rate - frames*rc.S) <= 2*rc.S]
        durations.update(cand)
        for c, forward, reverse, rotate in screen(path, eligible.intersection(cand)):
            if forward and not (reverse or rotate):
                passed[c] += 1
                by_tag[c.tag] += 1
    print("hashes trains complete dates duration hits trains", len(hashes), len(trains),
          sum(c.end is not None for c in trains), len({c.tag for c in trains}),
          durations.total(), len(durations))
    print("eligible duration forwardOnly tags", len(eligible), len(eligible.intersection(durations)),
          passed.total(), sorted(by_tag.items()))
    print("max P A B row durationCandidates forwardOnly")
    for c in target:
        print(c.row, durations[c], passed[c])


if __name__ == "__main__":
    parser = ArgumentParser()
    for arg in ["code", "retagged", "s01", "s04", "listing", "wav"]:
        parser.add_argument("--"+arg, type=Path, required=True)
    run(parser.parse_args())
