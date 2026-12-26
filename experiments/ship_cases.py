"""Independent reader for the seven bearing-table newcomer cohorts."""
from collections import defaultdict
import csv
from datetime import datetime
import gzip
from pathlib import Path

import numpy as np

_FILES = (
    "aeon/inner-tracks", "aeon/course-tracks", "aeon/again-tracks",
    "aeon/third-tracks", "adeon/far-development", "adeon/far-test",
    "adeon/far-first-test",
)


def _angle(x):
    return (np.asarray(x) + 180) % 360 - 180


def _fit(w):
    t = w[:, 0] - w[:, 0].mean()
    b = np.degrees(np.unwrap(np.radians(w[:, 1])))
    denom = (t * t).sum()
    slope = (t * b).sum() / denom
    residual = b - b.mean() - slope * t
    error = np.sqrt(2 * max((residual * residual).sum() / max(len(t) - 2, 1), 0.05 ** 2) / denom)
    return slope, error


def cases(root: Path):
    """Return (newcomer cases, encounter IDs, hunter/newcomer lags in seconds)."""
    tracks = defaultdict(lambda: defaultdict(list))
    places = {}
    for name in _FILES:
        with gzip.open(Path(root) / (name + ".csv.gz"), "rt", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["tilt"] == "0":
                    key = row["recording"]
                    tracks[key][row["whale"]].append((float(row["second"]), float(row["bearing"])))
                    places[key] = row["station_day"][:-8]
    epoch = datetime(2018, 1, 1)
    recordings = []
    for key, whales in tracks.items():
        hour = (datetime.strptime(key.split(".")[1][:15], "%Y%m%dT%H%M%S") - epoch).total_seconds() / 3600
        recordings.append((places[key], hour, [np.array(sorted(w)) for w in whales.values()]))
    recordings.sort(key=lambda r: r[:2])

    result, lags = [], []
    for site, hour, whales in recordings:
        for i, whale in enumerate(whales):
            start, bearing = whale[0]
            new = whale[whale[:, 0] <= start + 600]
            if start < 150 or len(new) < 4:
                continue
            hunters, offsets, lost = [], [], False
            for j, other in enumerate(whales):
                if i == j or other[0, 0] >= start:
                    continue
                if other[-1, 0] < start + 30:
                    lost |= abs(_angle(other[-1, 1] - bearing)) < 30
                    continue
                old = other[(other[:, 0] >= start - 270) & (other[:, 0] <= start - 60)]
                if len(old) >= 4 and abs(_angle(other[np.argmin(abs(other[:, 0] - start)), 1] - bearing)) >= 12:
                    angle = _angle(old[-1, 1] - bearing)
                    hunters.append((np.cos(np.radians(angle)), *_fit(old), float(angle)))
                    offsets.append(np.median(new[:, 0]) - np.median(old[:, 0]))
            if hunters and not lost:
                result.append((site, hour, _fit(new), hunters))
                lags.extend(offsets)

    encounter_by_recording, last, number = {}, None, -1
    for site, hour, _ in recordings:
        number += last is None or last[0] != site or hour - last[1] > 24
        encounter_by_recording[site, hour] = number
        last = (site, hour)
    units = np.array([encounter_by_recording[c[0], c[1]] for c in result], dtype=int)
    return result, units, np.asarray(lags, dtype=float)
