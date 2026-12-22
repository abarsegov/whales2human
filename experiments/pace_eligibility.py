"""HE-01. python -I pace_eligibility.py PATH_TO_1415_EXPERIMENTS"""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
PINS = """e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f array_codas.py
363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2 beat_pace.py
510cb7377ce43ceadfee81bb80c924fb5dbc74242a19b6847897bbb8d63ecc03 hawaii_coda_effect.py
3851cb7e8315a95fc26818d81e75218a1eb765d272f47a72d2602bb289952b93 hawaii-coda-effect-clicks.txt
9dc6517761a4db08372f0b6de3082185ef711713cefe63536deb538f8f849dde hawaii-coda-effect-detections.csv"""
for line in PINS.splitlines():
    digest, file = line.split()
    if sha256((ROOT/file).read_bytes()).hexdigest() != digest:
        raise SystemExit("wrong input " + file)
sys.path.insert(0, str(ROOT))
import hawaii_coda_effect as he
from hawaii_coda_effect import bp


def unpack():
    with (ROOT/"hawaii-coda-effect-detections.csv").open(newline="") as fp:
        meta = {int(r["detection"]): r for r in csv.DictReader(fp) if not r["left_out"]}
    tables = {}
    for line in (ROOT/"hawaii-coda-effect-clicks.txt").read_text().splitlines():
        name, digest, *rows = line.split()
        x = np.array([r.split("/") for r in rows], int).reshape(-1, 2)
        x[:, 0] = np.cumsum(x[:, 0])
        assert sha256(x.astype("<i4").tobytes()).hexdigest() == digest
        det = int(name.split("-")[-1])
        r = meta[det]
        assert name[:10] == r["date"] and name not in tables
        tables[name] = (r, *(x / (1e5, 1e4)).T)
    assert len(tables) == len(meta) == 42
    print(len(tables), "tables,", len({n[:10] for n in tables}), "calendar dates,",
          sum(len(t) for r, t, d in tables.values()), "clicks, all hashes match")
    return tables


def follow_all(t, d):
    # Only used to keep shorter tracks. Min length does not affect assignment.
    floor = bp.LEAST
    bp.LEAST = 1
    try:
        return bp.follow(t, d)
    finally:
        bp.LEAST = floor


def train(t, d, indices):
    B = bp.Train(int(indices[0]), t[indices], d[indices])
    B.z = d[indices][np.r_[True, np.diff(t[indices]) > bp.REPEAT]]
    return B


def count(B, a):
    return int(np.count_nonzero((B.t[:-1] >= a) & (B.t[1:] <= a+he.WIDE) & B.ok))


def location(B, t0, way):
    mask = (t0-he.WIDE <= B.t) & (B.t < t0)
    if not mask.any():
        return None
    return abs(np.median(B.z[mask])-way), t0-B.t[mask][-1]


def through(tracks, starts):
    stages = [set() for _ in range(6)]
    changes = {}
    for i, (t0, t1, way) in enumerate(starts):
        b = t1+he.WAIT
        for B in tracks:
            if B.t[-1] < t0-he.WIDE or B.t[0] >= t0:
                continue
            key = i, B.name
            near = location(B, t0, way)
            if near is None:
                continue
            stages[0].add(key)
            if near[0] < he.APART:
                continue
            stages[1].add(key)
            before = he.pace(B, t0-he.WIDE, t0)
            if not np.isfinite(before):
                continue
            stages[2].add(key)
            if not (B.t[0] < t0-he.WAIT and B.t[-1] > b):
                continue
            stages[3].add(key)
            after = he.pace(B, b, b+he.WIDE)
            if not np.isfinite(after):
                continue
            stages[4].add(key)
            if abs(after-before) <= he.JUMP:
                stages[5].add(key)
                changes[key] = after-before
    assert sorted((k[0], value) for k, value in changes.items()) == sorted(he.changes(tracks, starts))
    return stages, changes


def cases(tables):
    src, calls_total = {}, 0
    for name, (row, t, d) in tables.items():
        calls = he.codas(he.runs(t, d), d)
        starts = he.first(calls)
        all_ids = follow_all(t, d)
        long_ids = [idx for idx in all_ids if len(idx) >= bp.LEAST]
        full = [train(t, d, idx) for idx in long_ids]
        assert [len(calls), len(starts), len(full)] == [int(row[k]) for k in ("codas", "bouts", "tracks")]
        stages, effects = through(full, starts)
        original = he.changes(he.tracks(t, d), starts)
        assert sorted(original) == sorted((key[0], v) for key, v in effects.items())
        src[name] = (starts, {idx[0]: idx for idx in all_ids}, stages, effects)
        calls_total += len(calls)
    events = {(name, k) for name, (starts, *_) in src.items() for k in range(len(starts))}
    scored = {(name, k, first) for name, (*_, effects) in src.items() for k, first in effects}
    assert (calls_total, len({x[:2] for x in scored}), len(scored)) == (266, 2, 2)
    print(calls_total, "codas", len(events), "bouts in", len({n[:10] for n, k in events}), "dates")
    print("stage | bouts pairs dates")
    for i, stage in enumerate(["prior click", "other direction", "regular before", "track extends",
                               "regular after", "within cap"]):
        summary(stage, {(n, k, first) for n, (_, _, levels, _) in src.items() for k, first in levels[i]})
    return src, scored


def summary(label, pairs):
    print(label, "|", len({x[:2] for x in pairs}), len(pairs), len({x[0][:10] for x in pairs}))


def prefix(tables, src, scored):
    relaxed, eligible, any_after, regular, cap, recent, apart = (set() for _ in range(7))
    print("case recording bout_s first_raw_index pre_raw_n regular_pre(prefix/full) age_s "
          "sep_ms post_clicks regular_post full_score log_change_with_prefix edge")
    for name, (starts, all_ids, stages, effects) in src.items():
        r, t, d = tables[name]
        for k, (t0, t1, way) in enumerate(starts):
            cut = np.searchsorted(t, t0)
            a, b = t0-he.WIDE, t1+he.WAIT
            edge = a < 0 or b+he.WIDE > 60*int(r["minutes"])
            for idx in follow_all(t[:cut], d[:cut]):
                first = int(idx[0])
                full = all_ids[first]
                assert np.array_equal(idx, full[full < cut])
                key = name, k, first
                if (len(idx) < 9 or t[idx[-1]] < a) and key not in scored:
                    continue
                B = train(t, d, idx)
                near = location(B, t0, way)
                if near is None or near[0] < he.APART:
                    assert key not in scored
                    continue
                before = he.pace(B, a, t0)
                if not np.isfinite(before) and key not in scored:
                    continue
                C = train(t, d, full)
                n = np.count_nonzero((C.t >= b) & (C.t <= b+he.WIDE))
                post = he.pace(C, b, b+he.WIDE)
                if np.isfinite(before):
                    relaxed.add(key)
                    if len(idx) >= bp.LEAST:
                        eligible.add(key)
                        if n:
                            any_after.add(key)
                        if np.isfinite(post):
                            regular.add(key)
                        if abs(post-before) <= he.JUMP:
                            cap.add(key)
                        if near[1] <= 2:
                            recent.add(key)
                        if near[0] >= 2:
                            apart.add(key)
                status = "eligible" if key in eligible else "short" if key in relaxed else "score-only"
                print(status, name, "%.5f" % t0, first, len(idx), f"{count(B,a)}/{count(C,a)}",
                      "%.3f %.3f" % (near[1], near[0]), n, count(C,b),
                      f"{effects.get((k, first), np.nan):+.5f}", f"{post-before:+.5f}", edge)
    print("prefix stage | bouts pairs dates")
    for label, group in [("eligible", eligible), ("any post", any_after), ("regular post", regular),
                         ("within cap", cap), ("also scored", eligible & scored),
                         ("prefix only", eligible-scored), ("scored only", scored-eligible),
                         ("no floor", relaxed), ("age <=2s", recent), ("gap >=2ms", apart)]:
        summary(label, group)
    prev = {p[:2] for p in scored}
    extra = {p[:2] for p in eligible} - prev
    print("additional bouts", len(extra), "shortfall", 60-len(prev), "at least half",
          2*len(extra) >= 60-len(prev))
    print("additional without floor", len({p[:2] for p in relaxed} - prev))
    assert regular <= any_after <= eligible <= relaxed and cap <= regular


if __name__ == "__main__":
    data = unpack()
    prefix(data, *cases(data))
