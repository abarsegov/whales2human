"""Rebuild the frozen mono cohort and its detected click anchors."""
from collections import Counter, defaultdict
import random

import numpy as np


def rebuild(wav, ac, anchored, dc, mapping, ids, audio, links):
    """Return clip -> [date, IDN, click count, sample anchors, 0].

    links must cover exact shared-audio overlaps across all 362 clips; only
    pairs retained by the blind match and map checks are relevant here.
    Input integrity and the completeness of links are the caller's responsibility.
    """
    by_count = defaultdict(list)
    for row in dc.values():
        if row["ok"]:
            by_count[row["n"]].append(row)

    matched = {}
    for i in range(1, 363):
        fs, dur, times, _, _ = ac.clip_detections(str(wav / f"{i}.wav"))
        assert fs == 44100 and len(times) == 1
        t = np.sort(times[0])
        ranks = sorted(((anchored([t], ac.pattern(row["ici"])), line)
                        for line, row in dc.items() if row["ok"]
                        and abs(row["dur"] + 1 - dur) * fs <= 1.00001),
                       reverse=True)
        if not ranks:
            continue
        hits, line = ranks[0]
        row = dc[line]
        if (row["n"] < 5 or hits / row["n"] < .9 or
                hits - (ranks[1][0] if len(ranks) > 1 else 0) < 2):
            continue
        pool = [r for r in by_count[row["n"]] if r["date"] != row["date"]]
        decoys = random.Random(1600 + i).sample(pool, 40)
        if sum(anchored([t], ac.pattern(r["ici"])) >= .8 * r["n"]
               for r in decoys) <= 10:
            matched[i] = (line, t)

    counts = Counter(line for line, _ in matched.values())
    matched = {i: (line, t) for i, (line, t) in matched.items()
               if counts[line] == 1 and mapping[i] == line}
    bad = set()
    for i, j, _ in links:
        if (i in matched and j in matched and
                dc[matched[i][0]]["date"] != dc[matched[j][0]]["date"]):
            bad.update((i, j))

    result = {}
    offsets = np.arange(.495, .505125, .00025)
    for i, (line, t) in matched.items():
        if i in bad or ids[line] in ("", "0"):
            continue
        row = dc[line]
        pred = ac.pattern(row["ici"])
        _, scale, offset = max((int(n), s, o) for s in (.99, 1.0, 1.01)
                               for n, o in zip(ac.match_counts(
                                   t, pred * s, offsets, .002), offsets))
        peaks = []
        for q in pred * scale + offset:
            a = t[np.argmin(abs(t - q))]
            if abs(a - q) <= .002:
                peaks.append(int(round(a * 44100)))
        # The T-1519 selector checks uniqueness and completeness on each pair.
        assert i in audio
        result[i] = [row["date"], ids[line], row["n"], peaks, 0]
    assert len(result) == 231
    return result
