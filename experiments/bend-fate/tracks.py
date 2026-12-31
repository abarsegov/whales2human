"""Reconstruct the #5403 forecasts, including withheld unscored rows.

Adapted from the published plan of @SeiOkami at f9a3b630b. Uses the
#2986 tables of @lemonleks and @abarsegov on UNH/JASCO/NOAA NCEI data.
"""

import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from gzip import decompress
from hashlib import sha256
from io import StringIO
from math import acos, cos, degrees, dist, hypot, isfinite, radians, sin
from pathlib import Path
import subprocess

BASE = "78a081996c67239df27178f3bed317eab64bed8d"
STATIONS = ("BLE2018-508", "BLE2019-705")


def inputs():
    rows = {}
    for line in Path(__file__).with_name("plan.md").read_text(encoding="utf8").splitlines():
        if " | experiments/" not in line:
            continue
        _, digest, path, _ = (s.strip() for s in line.split("|"))
        data = subprocess.check_output(["git", "cat-file", "blob", BASE+":"+path])
        assert sha256(data).hexdigest() == digest
        if path.endswith(".gz"):
            data = decompress(data)
        key = path.removeprefix("experiments/").removeprefix("whale-minutes/")
        rows[key] = list(csv.DictReader(StringIO(data.decode("utf8"))))
    assert len(rows) == 10
    return rows


def indexed(rows, key):
    out = {key(r): r for r in rows}
    assert len(out) == len(rows)
    return out


def instant(s):
    return datetime.strptime(s, "%Y%m%dT%H%M%SZ")


def panel(data):
    held = {instant(r["path"].split("/")[-1].split(".")[1]).date()+timedelta(days=d)
            for r in data["adeon-coupling-files.csv"] if r["site"] == "BLE"
            and r["split"] == "held" for d in (-1, 0, 1)}
    power = indexed(data["beats.csv.gz"],
                    lambda r: (r["recorder"], r["recording"], int(r["whale"])))
    kinds = indexed(data["days.csv"], lambda r: (r["recorder"], r["day"]))
    panel = {}
    for rec in STATIONS:
        recordings = indexed(data["recordings/"+rec+".csv.gz"], lambda r: r["recording"])
        names = indexed(data["whales/"+rec+".csv.gz"],
                        lambda r: (r["recording"], int(r["whale"])))
        measured = indexed(data["minutes/"+rec+".csv.gz"],
                           lambda r: (r["recording"], int(r["whale"]), int(r["minute"])))
        valid = {}
        for (name, j), r in names.items():
            assert name in recordings
            u = float(r["uneven"] or "nan")
            p = float(power[rec, name, j]["power"])
            valid[name, j] = (0.5 <= u < 10 and float(r["steady"] or "nan") >= 60
                              and not (u >= 8 and p >= 6))
        table = defaultdict(lambda: defaultdict(dict))
        for (name, j, i), r in measured.items():
            assert (name, j) in valid
            seconds = float(recordings[name]["seconds"])
            if (i >= 0 and 60*(i+1) <= seconds and int(r["clicks"]) >= 10
                    and r["range"].strip() and r["bearing"].strip()):
                table[name][j][i] = r
        for name, tracks in table.items():
            recrow = recordings[name]
            start = instant(name)
            seconds = float(recrow["seconds"])
            last = (start+timedelta(seconds=seconds, microseconds=-1)).date()
            dates = {start.date()+timedelta(days=i) for i in range((last-start.date()).days+1)}
            if (dates & held or kinds[rec, name[:8]]["kind"] == "other"
                    or not float(recrow["fit"] or "nan") >= 70):
                continue
            anchors = Counter(i for v in tracks.values() for i in v
                              if all(i-d in v for d in (1, 2, 3)))
            if max(anchors.values(), default=0) < 2:
                continue
            positions = defaultdict(dict)
            for j, track in tracks.items():
                if not valid[name, j]:
                    continue
                for i, r in track.items():
                    radius, angle = float(r["range"]), float(r["bearing"])
                    if 200 <= radius <= 4000 and isfinite(angle):
                        positions[j][i] = ((radius*cos(radians(angle)), radius*sin(radians(angle))),
                                           angle)
            panel[rec, name] = dates, seconds, positions
    block = {}
    prev = None
    for d in sorted(set.union(*(v[0] for v in panel.values()))):
        if prev is None or (d-prev).days > 2:
            label = d.isoformat()
        block[d] = label
        prev = d
    return [(key, block[min(ds)], length, views) for key, (ds, length, views) in sorted(panel.items())]


def minus(v, u):
    return v[0]-u[0], v[1]-u[1]


def dot(v, u):
    return v[0]*u[0]+v[1]*u[1]


def unit(d):
    return tuple(x/hypot(*d) for x in d)


def segment(pos, j):
    if not (j in pos and j+1 in pos):
        return None, None
    d = minus(pos[j+1][0], pos[j][0])
    speed = hypot(*d)/60
    return (unit(d) if 0.4 <= speed <= 3 else None), speed


def issue(key, block, length, tracks, focal):
    b = tracks[focal]
    for k in sorted(b):
        if 60*(k+3) > length:
            continue
        u, s = segment(b, k-3)
        v, t = segment(b, k-1)
        if u is None or v is None:
            continue
        bend = degrees(acos(max(-1, min(1, dot(u, v)))))
        if not 25 <= bend <= 120:
            continue
        diff = minus(v, u)
        axis = unit(diff)
        for j, a in sorted(tracks.items()):
            if j == focal:
                continue
            x, _ = segment(a, k-3)
            z, _ = segment(a, k-1)
            if x is None or z is None:
                continue
            if min(abs((a[h][1]-b[h][1]+180) % 360-180) for h in (k-1, k)) < 15:
                continue
            if not 300 <= dist(a[k][0], b[k][0]) <= 4000:
                continue
            w, speed = segment(b, k+1)
            y, reason = None, "missing" if speed is None else "speed"
            if w is not None:
                value = dot(w, diff)
                y = 0.5 if abs(value) <= 1e-12 else float(value > 0)
                reason = "measured"
            return dict(key=key, b=focal, a=j, k=k, block=block, stratum=(bend >= 60, t >= s),
                        recent=dot(z, axis), stale=dot(x, axis), y=y, reason=reason)


def weights(rows):
    tracks = Counter(r["key"] for r in rows)
    blocks = defaultdict(set)
    for r in rows:
        blocks[r["block"]].add(r["key"])
    return [len(blocks)*len(blocks[r["block"]])*tracks[r["key"]] for r in rows]


def fit(rows):
    def rate(train):
        if not train:
            return 0.5, 0
        value = sum(r["y"]/d for r, d in zip(train, weights(train)))
        return value, len({r["block"] for r in train})

    def clip(v):
        return max(0.05, min(0.95, v))

    for r in rows:
        train = [s for s in rows if s["y"] is not None and s["block"] != r["block"]]
        local, n = rate([s for s in train if s["stratum"] == r["stratum"]])
        p = clip((local*n+2*rate(train)[0])/(n+2))
        r["p"] = (p, clip(p+0.2*r["recent"]), clip(p+0.2*r["stale"]))


def rebuild(verbose=True):
    panels = panel(inputs())
    rows = [r for key, block, length, positions in panels for b in sorted(positions)
            if (r := issue(key, block, length, positions, b))]
    assert Counter(r["reason"] for r in rows) == {"measured": 54, "missing": 32, "speed": 7}
    fit(rows)
    seen = [r for r in rows if r["y"] is not None]
    assert len({r["block"] for r in seen}) == 6
    assert len({r["key"] for r in seen}) == 30
    losses = [sum((r["p"][i]-r["y"])**2/d for r, d in zip(seen, weights(seen)))
              for i in range(3)]
    assert max(abs(a-b) for a, b in zip(losses, (0.287263, 0.370781, 0.319190))) < 1e-6
    if verbose:
        print("issues, measured, missing, speed", len(rows), len(seen), 32, 7)
        print("loss own recent stale", *(f"{z:.8f}" for z in losses))
        records = ["|".join([*r["key"], str(r["b"]), str(r["a"]), str(r["k"]), r["block"],
                             "NA" if r["y"] is None else str(r["y"]),
                             *(f"{x:.9f}" for x in r["p"])]) for r in rows]
        print("panel digest", sha256("\n".join(sorted(records)).encode()).hexdigest())
    return rows
