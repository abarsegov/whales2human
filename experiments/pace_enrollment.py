"""Fixed-track enrollment examples for #1064, no recording inputs."""
from importlib.util import module_from_spec, spec_from_file_location
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pace_prefix import check, PARENT, stats


def main(path):
    check(path, PARENT)
    spec = spec_from_file_location("pace", path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    n = 0
    for t in range(100, 200, 10):
        for gap in (.55, .85):
            # Known synthetic tracks 1471 m apart, A takes one second
            # to reach B. A stops at issue and resumes 20 s later.
            seen = t+np.r_[np.arange(-40, 0, .75), np.arange(20, 39, .75)]
            emitted = t+np.arange(-40, 12, gap)

            def extract(times, arrivals):
                a, b = [dict(src=label, t_emit=marks, xyz=np.array([x, 0., -200.]), n_ch=7)
                        for label, marks, x in [("a", arrivals-1, 0.), ("b", times, 1471.)]]
                rows, pauses = mod.extract_windows_from_whales([a, b], "synthetic", "fixed")
                # A has no target-bin clicks, so only B can enter at t.
                return ([r for r in rows if r["t0"] == t and r["b_src"] == "b"],
                        [r for r in pauses if r["t0"] == t])

            chosen = []
            for delay in (19.999, 20., 20.001, 30.):
                times = np.r_[emitted, t+delay]
                for lo in (t-20, t-10, t+2):
                    assert stats(times, lo) == stats(emitted, lo)
                rows, _ = extract(times, seen)
                assert len(rows) == int(delay >= 20)
                if rows:
                    r = rows[0]
                    chosen.append([r[k] for k in ("da", "db_prev", "log_ici_b", "iqr_b", "y")])
                    prev, now, future = (stats(times, lo) for lo in (t-20, t-10, t+2))
                    expected = [log(stats(seen, t-10)[0]/stats(seen, t-20)[0]),
                                log(now[0]/prev[0]), log(now[0]), now[1], log(future[0]/now[0])]
                    np.testing.assert_allclose(chosen[-1], expected, rtol=0, atol=1e-10)
            np.testing.assert_array_equal(chosen[0], chosen[1])
            np.testing.assert_array_equal(chosen[0], chosen[2])

            # The pause rows omit track IDs. With seven B clicks in the
            # prior bin, B qualifies only as the listener (at least six)
            # and cannot be the partner (at least eight).
            b_only = np.r_[t+np.arange(-30, -10, gap), t+np.linspace(-9, -1, 7),
                           t+np.array([1., 20., 21.])]
            flags = []
            for extra in ([], [2.25, 3.25, 4.25, 5.25], [8., 9., 10., 11.]):
                arrivals = np.sort(np.r_[seen, t+np.array(extra)])
                np.testing.assert_array_equal(seen[seen < t+2], arrivals[arrivals < t+2])
                _, pause = extract(b_only, arrivals)
                assert len(pause) == 1 and pause[0]["b_halt"] == 1
                flags.append(pause[0]["a_halt"])
            assert flags == [1, 0, 1]
            n += 1
    print(n, "fixed histories: absent before 20 s, present at and after 20 s")
    print(n, "secondary examples: A halt flipped only for overlapping additions, B fixed")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
