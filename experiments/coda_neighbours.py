"""CMV. Compare detected near and far listeners in the very same coda window.

Run only with the pinned T-3198 second.py available. This reuses its detector.
No click records are emitted. See coda-neighbours.md for provenance.
"""
from collections import defaultdict
import csv
from datetime import date
import hashlib
import importlib.util
import math
from pathlib import Path
import sys

import duckdb
import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cmv_verify import evaluate

MANIFEST = "e0d4e89a3c0abd16d5a9a09c493a046eb482b3ae"
FILES = {
    "second.py": "second/second.py",
    "inputs.csv": "trees/coda-answer/experiments/coda-answer/inputs.csv",
    "near.csv": "trees/caller-place/experiments/caller-place/near.csv",
    "rows.csv": "trees/coda-answer/experiments/coda-answer/rows.csv",
    "split.txt": "split.txt",
}


def read(path):
    return list(csv.DictReader(path.read_text(encoding="utf8").splitlines()))


def load_source(folder, raw):
    src = (folder / "SHA256").read_bytes()
    if hashlib.sha1(b"blob %d\0" % len(src) + src).hexdigest() != MANIFEST:
        raise ValueError("Unexpected manifest")
    pins = {line[66:]: line[:64] for line in src.decode().splitlines() if line}
    for name, path in FILES.items():
        if hashlib.sha256((folder/name).read_bytes()).hexdigest() != pins[path]:
            raise ValueError(f"Digest mismatch: {name}")
    assets = []
    for row in read(folder/"inputs.csv"):
        name = row["file"]
        if not name.endswith(".parquet"):
            continue
        path = raw/name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != row["sha256"]:
                raise ValueError(f"Bad data: {name}")
        assets.append(path)
    assert len(assets) == 4
    # Only this verified source detector is imported. No top-level study is run.
    spec = importlib.util.spec_from_file_location("second", folder/"second.py")
    second = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(second)
    return second, assets


def calls(folder):
    by_recording, candidates = defaultdict(list), defaultdict(list)
    for r in read(folder/"rows.csv"):
        if not r["out"]:
            by_recording[r["recording"]].append(r)
    for r in read(folder/"near.csv"):
        b, h = map(math.radians, (float(r["bearing"]), float(r["height"])))
        group = 3 if not r["apart"] else int(float(r["apart"]) >= 2000)
        candidates[r["recorder"], r["recording"], float(r["first"])].append(
            (int(r["whale"]), (math.cos(b)*math.cos(h), math.sin(b)*math.cos(h), math.sin(h)), group))
    for values in candidates.values():
        values.sort()
    encounter, block, prior = {}, 0, None
    for rec in sorted(by_recording):
        now = date.fromisoformat(rec[:8])
        if prior and (now-prior).days > 2:
            block += 1
        encounter[rec] = block
        prior = now
        assert len({r["recorder"] for r in by_recording[rec]}) == 1
    return by_recording, candidates, encounter


def clicks(by_recording, assets):
    # Same source priority and filter as answer.py. Each recording comes from one file.
    found = {}
    with duckdb.connect(config={"threads": "2", "memory_limit": "600MB"}) as db:
        for file in assets:
            for device in sorted({rs[0]["recorder"] for rs in by_recording.values()}):
                extra = file.stem == "blake-codas-clicks"
                todo = [stamp for stamp, rs in by_recording.items()
                        if stamp not in found and rs[0]["recorder"] == device]
                if not todo or not (extra or device == file.stem):
                    continue
                sql = ("select recording, second::DOUBLE as tm, bearing::DOUBLE as az, "
                       "height::DOUBLE as el, loud::DOUBLE as lvl from read_parquet(?) "
                       "where khz < 4.6 and not echo and recording in (select unnest(?)) "
                       + ("and recorder = ? " if extra else "") + "order by recording, second")
                d = db.execute(sql, [str(file), todo] + ([device] if extra else [])).fetchnumpy()
                keys, pos = np.unique(d["recording"], return_index=True)
                for key, i, j in zip(keys, pos, list(pos[1:])+[len(d["tm"])]):
                    tick, az, el, power = [np.array(d[col][i:j]) for col in ("tm","az","el","lvl")]
                    assert np.all(np.diff(tick) >= 0)
                    x, y = az*(math.pi/180), el*(math.pi/180)
                    unit = np.column_stack((np.cos(x)*np.cos(y), np.sin(x)*np.cos(y), np.sin(y)))
                    found[key] = (tick, el, power, unit)
    if set(found) != set(by_recording):
        raise ValueError("Incomplete recording list")
    return found


def which(b, h, candidates):
    x, y = math.radians(b), math.radians(h)
    u = math.cos(x)*math.cos(y), math.sin(x)*math.cos(y), math.sin(y)
    best = math.cos(math.radians(6))
    label = 2
    for _, v, group in candidates:
        dot = u[0]*v[0] + u[1]*v[1] + u[2]*v[2]
        if dot > best + 1e-15:
            label, best = group, dot
    return label


def collect(folder, raw, draws):
    detector, assets = load_source(folder, raw)
    records, candidates, encounter = calls(folder)
    tracks = clicks(records, assets)
    rng = np.random.default_rng(20261226)
    # Draw, encounter, group (incl. 4 = within-coda), sum and denominator.
    totals = np.zeros((draws, 1+max(encounter.values()), 5, 2))
    for rec, rows in sorted(records.items()):
        duration = float(rows[0]["seconds"])
        shifts = np.r_[0., rng.uniform(0, duration, draws-1)]
        enc = encounter[rec]
        for row in rows:
            first = float(row["first"])
            directions = candidates[row["recorder"], rec, first]
            starts = (first + shifts) % duration
            stops = starts + (float(row["last"]) - first)
            cb, ch = float(row["bearing"]), float(row["height"])
            for i in np.flatnonzero((starts >= 15) & (stops+16 <= duration)):
                obs = detector.listeners(*tracks[rec], starts[i], stops[i], cb, ch, False)
                if not len(obs):
                    continue
                count = [0]*4
                hit = [0]*4
                for b, h, _, gap, *_ in obs:
                    j = which(b, h, directions)
                    count[j] += 1
                    hit[j] += int(gap > 0)
                totals[i, enc, :4, 0] += hit
                totals[i, enc, :4, 1] += count
                if count[0] and count[1]:
                    totals[i, enc, 4, 0] += hit[0]/count[0] - hit[1]/count[1]
                    totals[i, enc, 4, 1] += 1
    support = totals[0, :, :4, 1].sum(axis=0).astype(int)
    if support.tolist() != [100, 126, 166, 10]:
        raise ValueError(f"Unexpected group counts {support}")
    if draws == 1:
        print("Verified manifest, five files and four parquet releases")
        print(f"recordings {len(records)} calls {sum(map(len,records.values()))} "
              f"clicks {sum(len(a[0]) for a in tracks.values())}")
        print("counts near far unmatched unknown", support, "total", support.sum())
        print("mixed codas", int(totals[0, :, 4, 1].sum()),
              "active encounters", int((totals[0, :, 4, 1] > 0).sum()))
    return totals


def stats(cube):
    a, n = cube.transpose((2, 0, 1))
    volume = n.sum(axis=1)
    active = n[0] > 0
    trials = n[1:].sum(axis=0)
    fallback = a[1:].sum() / trials.sum()
    mu = np.where(trials > 0, a[1:].sum(axis=0)/np.maximum(1,trials), fallback)
    residual = a - n*mu
    rate = residual.sum(axis=1)/np.maximum(volume, 1)
    theta = rate[0]
    leave = (residual[0].sum()-residual[0, active])/(volume[0]-n[0, active])
    pooled = a.sum(axis=0)/np.maximum(n.sum(axis=0), 1)
    metric = np.abs((a - n*pooled).sum(axis=1))/np.maximum(volume, 1)
    rank = np.mean(metric >= metric[0] - 1.e-12)
    e = len(leave)
    jack = np.std(leave) * np.sqrt(e-1)
    sd = np.std(rate[1:])
    width = t.ppf(.975, e-1)*max(sd, jack)
    check, order, omissions = evaluate(cube.tolist())
    np.testing.assert_allclose([theta, rank, *leave], [check, order, *omissions],
                               rtol=1e-11, atol=1e-12)
    return theta, width, rank, leave, jack, sd, mu, int(np.sum(active & (trials == 0)))


def gate(cube, folder):
    lines = (folder/"split.txt").read_text().splitlines()
    for i, name in enumerate(("near", "far")):
        theta, width, _, leave, *_ = stats(cube[:, :, i])
        count = int(cube[0, :, i, 1].sum())
        line = (f"silent {name}: {count} cases, {len(leave)} encounters, "
                f"{theta:+.4f} [{theta-width:+.4f}, {theta+width:+.4f}]")
        print(line)
        if line != lines[i]:
            raise ValueError("Published split not recovered")
    digest = hashlib.sha256(np.ascontiguousarray(cube, dtype="<f8").tobytes()).hexdigest()
    print("1000 draws, full aggregate SHA256", digest)
    return digest


def contrast(cube):
    theta, width, rank, leave, jack, sd, mu, absent = stats(cube)
    obs = cube[0, :, 0].sum()/cube[0, :, 1].sum()
    num = cube[:, :, 1].sum(axis=1)
    print(f"mixed calls actual {int(num[0])} in {len(leave)} encounters, "
          f"unsupported {absent}, control counts min/median/max "
          f"{min(num[1:]):.0f}/{np.median(num[1:]):.0f}/{max(num[1:]):.0f}")
    print(f"near minus far: observed {obs:+.4%} expected {obs-theta:+.4%}")
    print(f"excess {theta:+.4%} [{theta-width:+.4%}, {theta+width:+.4%}] "
          f"two-sided rank {rank:.3f}")
    print(f"omit one {min(leave):+.4%} to {max(leave):+.4%} "
          f"jackknife SE {jack:.4%} move SD {sd:.4%}")
    shifted = cube.copy()
    shifted[0, :, 0] += 0.1*shifted[0, :, 1]
    assert abs(stats(shifted)[0]-theta-.10) < 1e-12
    print("scalar check and 10 pp arithmetic offset check passed")
    if absent or len(leave) < 5 or num[0] < 10:
        print("insufficient support")
    else:
        print("positive gate", bool(theta-width > 0 and min(leave) > 0 and rank <= .05),
              "upper limit under +10 pp", bool(theta+width < .10))


def main(mode, folder, raw, cache):
    if mode == "support":
        collect(folder, raw, 1)
    elif mode == "anchor":
        data = collect(folder, raw, 1000)
        digest = gate(data, folder)
        with cache.open("xb") as f:
            np.savez(f, totals=data, digest=digest)
    elif mode == "paired":
        with np.load(cache, allow_pickle=False) as saved:
            data = saved["totals"]
            assert gate(data, folder) == str(saved["digest"])
        contrast(data[:, :, 4])
    else:
        raise ValueError("Choose support, anchor or paired")


if __name__ == "__main__":
    main(sys.argv[1], *map(Path, sys.argv[2:]))
