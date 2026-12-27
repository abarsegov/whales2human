"""OPC-04. Compare the third mark and retrospective screen to the sample clock."""
import contextlib
import csv
import io
import sys
from collections import Counter
from fractions import Fraction as F
from unittest.mock import patch

from onset_curve import parent, Sources, NAMES

LAGS = (F(3, 2), F(2), F(5, 2))


def order(time, sample):
    return "before" if time < sample else "at" if time == sample else "after"


def times(base, source):
    src = parent(base)
    folder = Sources(source)
    tags = list(src.read(folder))
    with (folder/"s.csv").open() as f:
        csv_rows = dict(enumerate(csv.DictReader(f), 2))
    stats, counts, lead, durations, keys = Counter(), Counter(), [], [], []
    for tag, path, limits, marks, day, group in tags:
        reader = src.s06.loadmat
        rates = []

        def keep(*args, **kwargs):
            rec = reader(*args, **kwargs)
            rates.append(F(str(rec["fs"].item())))
            return rec

        with patch.object(src.s06, "loadmat", side_effect=keep), contextlib.redirect_stdout(io.StringIO()):
            pairs = src.sample(tag, path, limits, marks, stats)
        fs, = rates
        starts = {line: u for u, line, role, n in marks if role == "0.0"}
        reserved = []
        for line, lag, *_ in pairs:
            keys.append((line, lag, day, group))
            record = csv_rows[line]
            u = starts[line]
            assert F(record["TsTo"]) == u and int(record["nClicks"]) >= 3
            v = u + lag
            assert all(abs(s-v) > 2 for s in starts.values())
            for center in (u, v):
                reserved.append((int((center-4)*fs), int((center+5)*fs)))
            counts["earlier" if lag < 0 else "later"] += 1
            counts["control ends before cue"] += int(int((v+5)*fs)/fs < u)
            try:
                x, y = F(record["ICI1"]), F(record["ICI2"])
                duration = x+y if x > 0 and y > 0 else None
            except (ValueError, ZeroDivisionError):
                duration = None
            if duration is not None:
                durations.append(duration)
            else:
                counts["missing"] += 1
            for t in LAGS:
                first = int((u+t)*fs)/fs
                comparison = int((v+t)*fs)/fs
                if duration is not None:
                    counts["cue", t, order(u+duration, first)] += 1
                    lead.append((t, first-u-duration))
                counts["control", t, order(v+2, comparison)] += 1
        reserved.sort()
        assert all(a[1] < b[0] for a, b in zip(reserved, reserved[1:]))
    assert len(keys) == len(set(keys)) == 456
    assert sum(k[0] for k in keys) == 871337 and sum(k[1] for k in keys) == 5352
    assert len({k[2] for k in keys}) == 13 and tuple(sorted({k[3] for k in keys})) == NAMES
    print("pairs", len(keys), "missing", counts["missing"], "longest_two_gaps_s", f"{float(max(durations)):.8f}")
    print("lag_s cue_before at after min_lead_s control_screen_before at after")
    for t in LAGS:
        def tally(key):
            return [counts[key, t, k] for k in ("before", "at", "after")]
        assert sum(tally("cue")) + counts["missing"] == sum(tally("control")) == len(keys)
        print(float(t), *tally("cue"), f"{float(min(v for j, v in lead if j == t)):+.8f}", *tally("control"))
    print("earlier later control_ends_before_cue",
          counts["earlier"], counts["later"], counts["control ends before cue"])
    print("PASS paired sample, support and annotated control clearance")


if __name__ == "__main__":
    assert __debug__
    times(*sys.argv[1:])
