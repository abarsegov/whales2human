"""Availability of the T-2038 slow-bout label and the listener's counting clock."""
import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from math import ceil
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import sro_controls

DATA = ROOT / "slow-listeners"
PINS = {
    '2022-bouts.csv': '878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
    '2022-listeners.csv': '01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4',
    '2022-recordings.csv': '22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
    '2023-bouts.csv': '173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
    '2023-listeners.csv': '43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919',
    '2023-recordings.csv': 'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
    '2024-bouts.csv': '65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
    '2024-listeners.csv': '9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40',
    '2024-recordings.csv': '62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9',
}
PARQUET = {
    2022: "cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc",
    2024: "24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625",
}
YEARS = (2022, 2024)


def read(year, kind):
    path = DATA / f"{year}-{kind}.csv"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == PINS[path.name]
    return list(csv.DictReader(raw.decode().splitlines()))


@dataclass
class Case:
    year: int
    name: str
    index: int
    week: int
    t: int
    length: int
    bouts: list
    counts: np.ndarray
    row: dict
    nominal: int

    @property
    def key(self):
        return self.name, self.index


def cases(year):
    lengths = {r["recording"]: 100*int(r["seconds"]) for r in read(year, "recordings")}
    records, streams = defaultdict(list), defaultdict(list)
    for row in read(year, "bouts"):
        records[row["recording"]].append(row)
    for row in read(year, "listeners"):
        if row["who"] == "listener":
            streams[row["recording"]].append(np.array([int(c, 36) for c in row["clicks_in_5s"]]))
    for name, rows in records.items():
        rows.sort(key=lambda r: float(r["begin"]))
        when = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")
        week = int(when.replace(tzinfo=timezone.utc).timestamp()) // 604800
        bouts = [(round(100*float(r["begin"])), round(100*float(r["end"]))) for r in rows]
        for i, (t, end) in enumerate(bouts):
            if not (6000 <= t <= lengths[name]-6000 and (not i or t-bouts[i-1][0] > 9000)):
                continue
            after = (t + round(100*float(rows[i]["gap"])) + 270 + 499)//500
            for counts in streams[name]:
                assert after+4 <= len(counts)
                yield Case(year, name, i, week, t, lengths[name], bouts, counts, rows[i], after)


def control(c, start):
    j = c.t//500
    ahead = start-j
    last = min((c.length-6000-c.t%500)//500, len(c.counts)-4-ahead)
    h = np.arange(12, last+1, dtype=int)
    lo, hi = 500*(h-8), 500*(h+ahead+4)
    ok = (hi <= 500*(j-8)) | (lo >= 500*(start+4))
    for a, b in c.bouts:
        ok &= (hi <= a) | (lo >= b+3000)
    ids = h[ok]
    adjacent = np.abs(ids[:, None]-ids[None, :]) >= 12+ahead
    kept = adjacent.any(axis=1)
    anchors = ids[kept]
    adjacent = adjacent[kept][:, kept]
    check, available, other = sro_controls.controls(c.t, ahead, c.length, c.bouts, c.counts)
    assert available == len(ids) and list(anchors) == check
    if not len(anchors):
        return "unpaired" if len(ids) else "none"
    assert start+4 <= len(c.counts)
    sums = np.convolve(c.counts, np.ones(4, dtype=int), mode="valid")
    v = sums[anchors[:, None] + np.array([-4, -8, ahead])]
    residual = v - (adjacent @ v) / adjacent.sum(axis=1)[:, None]
    np.testing.assert_allclose(residual, other, rtol=0, atol=1e-12)
    return sums[[j-4, j-8, start]], v.mean(axis=0), residual


def train():
    results = [control(c, c.nominal) for c in cases(2023)]
    residuals = [item[2] for item in results if not isinstance(item, str)]
    assert (len(results), len(residuals)) == (559, 475)
    m = sum(v.T @ v / len(v) for v in residuals)
    b = np.linalg.solve(m[:2, :2], m[:2, 2])
    w = np.array([b, [m[0, 2]/m[0, 0], 0]])
    np.testing.assert_allclose(w.ravel()[:3], sro_controls.fit(residuals), atol=1e-11, rtol=0)
    np.testing.assert_allclose(w.ravel()[:3], [.242362, .094333, .285818], atol=1e-6, rtol=0)
    return w


def totals(item, w):
    observed, ref, _ = item
    return np.r_[observed[2], ref[2] + w @ (observed[:2]-ref[:2])]


def effect(x):
    assert np.all(x[..., 1:] > 0)
    return 100*(x[..., :1]/x[..., 1:] - 1)


def availability(rows):
    by_bout = {c.key: c for c in rows}
    def stats(unit):
        n = len(unit)
        margins = []
        for c in unit:
            final = c.bouts[c.index][1]/100 - .005
            close = min(c.length/100, final+20)
            margins.append((final-5*c.nominal, close-5*c.nominal-20))
        margins = np.asarray(margins)
        return f"n={n} starts_before_last={(margins[:, 0]>0).sum()} " + (
            f"ends_before_closure={(margins[:, 1]>0).sum()} min_lead_s={margins[:, 1].min():.3f}")
    print("  series", stats(list(by_bout.values())))
    print("  listeners", stats(rows))


def anchor(cache):
    w = train()
    print("2023 475/559 retained. joint %.9f %.9f recent %.9f" % tuple(w.ravel()[:3]))
    kept, values, lost = [], [], []
    for year, n in zip(YEARS, (591, 456)):
        panel = list(cases(year))
        assert len(panel) == n
        print("season", year)
        availability(panel)
        for c in panel:
            x = control(c, c.nominal)
            if isinstance(x, str):
                lost.append(x)
            else:
                kept.append(c)
                values.append(totals(x, w))
    assert (len(kept), lost.count("none"), lost.count("unpaired")) == (906, 48, 93)
    print("T-3946 kept (none 48, no disjoint controls 93)")
    availability(kept)
    net = effect(np.sum(values, axis=0))
    np.testing.assert_allclose(net, [-5.310189, -5.596751], atol=1e-5, rtol=0)
    print("weeks", len(set(c.week for c in kept)), "joint and recent percent %.8f %.8f" % tuple(net))
    print("Nine SHA-256 checks and independent control windows, residuals and fits agree.")


# The receiver axes from T-3151, supplied by @sergey-nechaev.
AXES = {2022: np.array([[.877, .433, -.208], [-.41, .9, .145]]),
        2024: np.array([[-.573, -.754, .32], [-.721, .65, .24]])}


def turn(x):
    return (x+180) % 360 - 180


def reconstruct(t, az, loud, low):
    """T-2038 event selection with the unfilled sequence retained."""
    candidates = []
    for g in range(-180, 180, 4):
        indices = np.flatnonzero(abs(turn(az-g)) < 6)
        if len(indices) < 5:
            continue
        time = t[indices]
        boundaries = np.r_[0, np.flatnonzero(np.diff(time) > .7)+1, len(time)]
        first, stop = boundaries[:-1], boundaries[1:]
        if len(first) < 5:
            continue
        starts, ends = time[first], time[stop-1]
        isolated = np.r_[True, starts[1:]-ends[:-1] > 2.5, True]
        event = np.flatnonzero(isolated[:-1] & isolated[1:] & (ends-starts < .6))
        if len(event) < 5:
            continue
        levels = loud[indices]
        top = indices[[first[k]+levels[first[k]:stop[k]].argmax() for k in event]]
        good = (low[top] > .55) & (abs(turn(az[top]-g)) < 4)
        hits, who = starts[event][good], top[good]
        cuts = np.r_[0, np.flatnonzero(np.diff(hits) > 20)+1, len(hits)]
        for left, right in zip(cuts, cuts[1:]):
            if right-left < 5:
                continue
            times = hits[left:right]
            sel = who[left:right]
            gaps = np.diff(times)
            log = np.log(gaps[(gaps > 3.5) & (gaps < 9)])
            if len(log) < 4 or len(log)*2 < len(gaps):
                continue
            local = [np.median(log[max(0, i-2):i+3]) for i in range(len(log))]
            scatter = np.minimum(np.abs(log-local), .4)
            candidates.append((times[0], times[-1], len(times), np.exp(np.median(log)),
                               np.sqrt(np.mean(scatter**2)), turn(g+np.median(turn(az[sel]-g))),
                               np.median(loud[sel]), np.median(low[sel]), tuple(times)))
    result = []
    for v in sorted(candidates, key=lambda x: (x[4] > .12, -x[2])):
        if all(abs(turn(v[5]-u[5])) >= 10 or v[0] >= u[1]+20 or u[0] >= v[1]+20
               for u in result):
            result.append(v)
    return [v for v in result if v[4] < .12 and 4.3 < v[3] < 8]


def streams(cache, year, names, calibrated=False):
    import duckdb
    path = cache / f"{year}.parquet"
    if sha256(path.read_bytes()).hexdigest() != PARQUET[year]:
        raise ValueError(f"Wrong release for {year}")
    with duckdb.connect(config={"threads": 1, "memory_limit": "450MB"}) as db:
        db.execute("create table needed(rec varchar)")
        db.executemany("insert into needed values (?)", [(name.split(".")[1],) for name in names])
        # Recover the decimal precision of the public fields before thresholding.
        q = db.execute("""
            select recording, second, x, y, up, loud, low from read_parquet(?)
            semi join needed on recording=rec
            where round(loud::double,1)>11.8 and round(alike::double,2)>0.4
            order by recording, second
        """, [str(path)]).fetchnumpy()
    rec = q["recording"]
    xyz = np.column_stack([q[k] for k in ("x", "y", "up")]).astype(float)
    if calibrated:
        import sro_frame
        norm, angles = sro_frame.project(year, xyz)
    else:
        norm = np.linalg.norm(xyz, axis=1)
        local = xyz @ AXES[year].T
        angles = np.degrees(np.arctan2(local[:, 1], local[:, 0]))
    ok = abs(norm-1) < .12
    lookup = {name.split(".")[1]: name for name in names}
    assert len(lookup) == len(names)
    cut = np.r_[0, np.flatnonzero(rec[1:] != rec[:-1])+1, len(rec)]
    for lo, hi in zip(cut, cut[1:]):
        ix = np.flatnonzero(ok[lo:hi])+lo
        yield lookup[rec[lo]], (q["second"][ix].astype(float), angles[ix],
                                np.round(q["loud"][ix].astype(float), 1),
                                np.round(q["low"][ix].astype(float), 2))


def timing_fields(v, row):
    return (all(f"{v[k]:.{digits}f}" == row[col] for k, col, digits in
                [(0, "begin", 2), (1, "end", 2), (3, "gap", 2), (4, "scatter", 3)])
            and v[2] == int(row["clicks"]))


def recovered(cache, rows, year, show=False, calibrated=False):
    import sro_verify
    names = sorted({c.name for c in rows})
    series = {c.key: c for c in rows}
    by_name = defaultdict(list)
    for c in series.values():
        by_name[c.name].append(c)
    found = {}
    ambiguous = 0
    before_bearing = []
    n_records = 0
    for name, args in streams(cache, year, names, calibrated):
        measured, independent = reconstruct(*args), sro_verify.bouts(*args)
        assert len(measured) == len(independent)
        for v, u in zip(measured, independent):
            np.testing.assert_allclose(v[:8], u[:8], atol=1e-10, rtol=0)
            assert v[8] == u[8]
        n_records += 1
        for c in by_name[name]:
            same = [v for v in measured if timing_fields(v, c.row)]
            error = lambda v: abs(turn(v[5]-float(c.row["bearing"])))
            if len(same) == 1:
                before_bearing.append(error(same[0]))
            valid = [v for v in same if error(v) <= .15]
            if len(valid) != 1:
                ambiguous += len(valid) > 1
                continue
            v = valid[0]
            t2, t5 = v[8][1], v[8][4]
            post = ceil((t2+2.7)/5)
            assert post == sro_verify.bin_of(t2)
            strong = (abs(v[6]-float(c.row["snr"])) <= .11 and
                      abs(v[7]-float(c.row["low"])) <= .011)
            found[c.key] = (t2, t5, post, strong)
    if show:
        print(year, f"files with marks={n_records}/{len(names)} ambiguous={ambiguous}")
        # Post hoc input diagnostic only. Never score by timing alone.
        print("  unique on timing and count before bearing", len(before_bearing),
              "median absolute angle error (deg) %.4f" % np.median(before_bearing))
        for label, panel in [("series", list(series.values())), ("listeners", rows)]:
            stats = []
            for c in panel:
                if c.key not in found:
                    continue
                t2, t5, post, strong = found[c.key]
                lag = t2 - c.t/100 - float(c.row["gap"])
                stats.append([post-c.nominal, lag, t2 > 5*c.nominal, t5 <= 5*c.nominal,
                              t5 <= 5*post, strong])
            print(f"  {label} matched={len(stats)}/{len(panel)}")
            if stats:
                shift, error, late, old5, new5, strength = np.asarray(stats).T
                print("    earlier/equal/later", *(int(v.sum()) for v in (shift<0, shift==0, shift>0)),
                      "also loudness/low", int(strength.sum()))
                print("    t2 minus estimate (s) median=%+.4f median_abs=%.4f max_abs=%.4f"
                      % (np.median(error), np.median(abs(error)), abs(error).max()))
                print("    t2 later than nominal start", int(sum(late)),
                      "five present by nominal/reconstructed start", int(sum(old5)), int(sum(new5)))
    return found


def timing(cache, calibrated=False):
    for yr in YEARS:
        recovered(cache, list(cases(yr)), yr, True, calibrated)
    print("Both files verified. Two detectors agree on all recovered sequences and bins.")


def paired(cache, calibrated=False):
    from collections import Counter
    w = train()
    arr, effects, counts = [], [], []
    for year in YEARS:
        panel = list(cases(year))
        found = recovered(cache, panel, year, calibrated=calibrated)
        reasons = Counter()
        weekly = defaultdict(list)
        unique = set()
        for c in panel:
            old = control(c, c.nominal)
            if isinstance(old, str):
                reasons["old_" + old] += 1
                continue
            if c.key not in found:
                reasons["unmatched"] += 1
                continue
            _, _, post, strong = found[c.key]
            new = old if post == c.nominal else control(c, post)
            if isinstance(new, str):
                reasons["new_" + new] += 1
                continue
            unique.add(c.key)
            reasons["paired"] += 1
            reasons["loud_low"] += int(strong)
            reasons["earlier"] += int(post < c.nominal)
            reasons["later"] += int(post > c.nominal)
            reasons["changed_y"] += int(old[0][2] != new[0][2])
            assert np.array_equal(old[0][:2], new[0][:2])
            for a, b in [(old, c.nominal), (new, post)]:
                assert sum(c.counts[b:b+4]) == a[0][2]
            weekly[c.week].append(np.r_[totals(old, w), totals(new, w)])
        keys = ["old_none", "old_unpaired", "unmatched", "new_none", "new_unpaired", "paired"]
        assert sum(reasons[k] for k in keys) == len(panel)
        print(year, *(f"{k}={reasons[k]}" for k in keys))
        print(f"  paired series={len(unique)} weeks={len(weekly)}",
              *(f"{k}={reasons[k]}" for k in ("earlier", "later", "changed_y", "loud_low")))
        counts.append(reasons)
        weeks = np.array([np.sum(weekly[k], axis=0) for k in sorted(weekly)]).reshape(-1, 6)
        arr.append(weeks)

    def change(x):
        return effect(x[..., 3:])-effect(x[..., :3])

    def summary(name, block):
        total = block.sum(axis=0)
        if len(block) == 0:
            print(name, "no matched weeks")
            return
        print(name, "observed, joint expected, recent expected")
        for label, x in [("estimated", total[:3]), ("second", total[3:])]:
            print(" ", label, "%d %.6f %.6f" % tuple(x), "percent %.6f %.6f" % tuple(effect(x)))
        diff = change(total)
        print("  change (pp) joint %+.6f recent %+.6f" % tuple(diff))
        effects.append(diff)

    pooled = np.vstack(arr)
    n = sum(c["paired"] for c in counts)
    assert sum(c["paired"]+c["unmatched"]+c["new_none"]+c["new_unpaired"] for c in counts) == 906
    print(f"Paired coverage {n}/906, {len(pooled)} weeks.")
    for name, block in zip((*YEARS, "pooled"), (*arr, pooled)):
        summary(name, block)
    if n < 453 or min(map(len, arr)) < 12:
        print("Coverage gate failed. Descriptive only. No small/material decision or interval.")
        return
    rng = np.random.default_rng(39463274)
    boot = sum(a[rng.integers(0, len(a), size=(9999, len(a)))].sum(axis=1) for a in arr)
    lower, upper = np.percentile(change(boot), [2.5, 97.5], axis=0)
    dropped = change(pooled.sum(axis=0)-pooled)
    print("paired week interval", lower, upper, "deletions", dropped.min(axis=0), dropped.max(axis=0))
    bounds = np.vstack([effects, lower, upper, dropped])[:, 0]
    print("joint", "small" if np.max(abs(bounds)) < 3 else
          "material" if bounds.min() > 3 or bounds.max() < -3 else "unresolved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("anchor", "timing", "paired", "frame-timing", "frame-paired"))
    parser.add_argument("--cache", type=Path, default=Path("clicks"))
    args = parser.parse_args()
    if args.mode.startswith("frame-"):
        print("SRO-04. T-2986 arm lengths to T-2038 matrix and vertical, dual projection checks.")
        globals()[args.mode[6:]](args.cache, calibrated=True)
    else:
        globals()[args.mode](args.cache)
