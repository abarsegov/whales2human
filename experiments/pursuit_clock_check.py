"""Independent PC-01 risk-set reconstruction using the shared S299R reader."""
import math


def check(tags, window, offset=0):
    """Return issued B keys mapped to A/B train keys and capped log wait.

    Times in marks and offset are milliseconds; window values are seconds.
    """
    result = {}
    for day, (lo_s, hi_s, _run_s) in window.items():
        lo, hi = lo_s * 1000, hi_s * 1000
        for b_side, a_side in (("a", "b"), ("b", "a")):
            bs = tags[day + b_side]
            aa = [m._replace(start=m.start + offset, end=m.end + offset)
                  for m in tags[day + a_side]]
            for buzz in bs:
                if not buzz.buzz or buzz.start < lo or buzz.end - buzz.start <= 1000:
                    continue
                onset = buzz.start
                if onset + 16000 > hi:
                    continue
                bh = [m for m in bs if m.start >= lo and m.end <= onset]
                ah = [m for m in aa if m.start >= lo and m.end <= onset]
                if not bh:
                    continue

                def pair(history):
                    candidates = [m for m in history if m.good
                                  and 60000 <= onset - m.end <= 600000]
                    if len(candidates) < 2:
                        return None
                    old, new = candidates[-2:]
                    if not all(math.isfinite(m.ici) and m.ici > 0 for m in (old, new)):
                        return None
                    if not math.isfinite(new.depth) or not math.isfinite(new.speed):
                        return None
                    return old, new

                ap, bp = pair(ah), pair(bh)
                if ap is None or bp is None:
                    continue

                def copied(mark, history):
                    return any(abs(mark.start - other.start) <= 1000
                               and abs(mark.end - other.end) <= 1000
                               for other in history)

                if any(copied(m, bh) for m in ap) or any(copied(m, ah) for m in bp):
                    continue
                prior_buzzes = [m for m in bh if m.buzz and 0 <= onset - m.end <= 600000]
                if prior_buzzes and copied(prior_buzzes[-1], ah):
                    continue
                if buzz.key in result:
                    raise ValueError("Duplicate B buzz key")
                remaining = min(15.0, (buzz.end - onset - 1000) / 1000)
                result[buzz.key] = (ap[0].key, ap[1].key, bp[0].key, bp[1].key,
                                    math.log1p(remaining))
    return result
