"""Offline synthetic checks for the SXP audio reader and prior-link rules."""
from collections import Counter
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxp_audio import RATE, b, fixture, read
from sxp_forecast import forecasts


def reference_reader():
    # Compare to the unmodified project resampling pipeline using in-memory
    # channels. Replacing the network fetch cannot provide any later samples.
    native = np.random.default_rng(4265).normal(0, .12, (4, 3*RATE+1)).astype("float32")
    blocks = []
    for row in native:
        buf = io.BytesIO()
        sf.write(buf, row, RATE, subtype="PCM_16", format="FLAC")
        blocks.append(buf.getvalue())
    before = b.lander.fetch
    try:
        def local_fetch(i, last=None):
            assert last is None
            return blocks[i]
        b.lander.fetch = local_fetch
        expected = b.lander.load_low(range(4))
    finally:
        b.lander.fetch = before
    actual = read([io.BytesIO(x) for x in blocks], native.shape[1])
    assert np.array_equal(expected, actual)


def links():
    def state(i, depth, rate):
        return dict(ids=[(k+1)*16000+i for k in range(30)], v=rate,
                    depth=depth, previous=rate/2, distance=1700.)

    old = {"graph": [[1, 0]], "tracks": [state(0, 300., .5), state(1, 500., -.5)]}
    current = {"graph": [[1, 0]], "tracks": [state(1, 450., -.4), state(0, 320., .2)]}

    def run():
        return list(forecasts("fixture", 240, old, current, Counter()))

    a, c = run()
    assert a["key"] == ["fixture", 1, 240] and a["earlier"] == 0
    assert c["key"] == ["fixture", 0, 240] and c["earlier"] == 1
    assert a["single"] and c["single"]
    for row, sign in ((a, 1), (c, -1)):
        s, m, h, p, f = map(Q, row["predicted"])
        assert m-s == sign*(200*Q("0.000256")-Q("0.010"))
    # A new track that overlaps only after the shared cutoff cannot veto a link.
    original = run()
    late = [114*16000+k for k in range(40)]
    current["tracks"][0]["ids"].extend(late)
    assert run() == original
    # Ambiguity on either side eliminates the corresponding forecast.
    current["tracks"].append(state(1, 400., .3))
    # The first focal link survives but its neighbour is now ambiguous.
    assert run() == [dict(a, single=False)]
    old["tracks"][0]["ids"].pop()
    assert not run()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    fixture()
    reference_reader()
    links()
    print("SXP synthetic channel, native boundary, role reversal and ambiguity checks passed")
