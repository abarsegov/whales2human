"""9ab71e64. Additional QA only. python -I hawaii_prefix.py UPSTREAM_EXPERIMENTS DATA_DIR"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_forward as fw


def check(reader, root):
    bp = fw.source(reader)
    for date in ("2017-07-16", "2017-09-18", "2017-10-28"):
        x, starts, ok, _ = fw.load(reader, root, date)
        _, v = fw.forecast(bp, x, starts, ok)
        cutoff = np.sort(v[:, 2])[len(v)//2]
        # Stop at the middle forecast itself. No detection after this time is available.
        _, early = fw.forecast(bp, x[x[:, 0] <= cutoff], starts, ok)
        expected = v[v[:, 2] <= cutoff]
        closed = early[:, 4] <= cutoff
        assert np.any(~closed) and np.any(early[:, 2] == cutoff)
        np.testing.assert_array_equal(expected[:, :5], early[:, :5])
        np.testing.assert_allclose(expected[:, 5:8], early[:, 5:8], atol=1e-9, rtol=0)
        np.testing.assert_array_equal(expected[closed, 8], early[closed, 8])
        print("same forecasts, pending deadlines, changed censored labels",
              len(early), int(sum(~closed)), int(sum(expected[:, 8] != early[:, 8])))


if __name__ == "__main__":
    check(Path(sys.argv[1])/"beat_pace.py", Path(sys.argv[2]))
