"""Independent arithmetic checks for the frozen JS-04 specification."""
import csv
import gzip
from datetime import date

import numpy as np


def audit(p, water_path, speeds_path):
    """Return primary water and selected donor transverse second moments (W, M)."""
    water = []
    with gzip.open(water_path, 'rt', encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            if row['place'] == 'jordan':
                d = date.fromisoformat(row['time'][:10])
                assert d.year == 2025 or row['time'] == '2024-12-31T21'
                water.append((d.timetuple().tm_yday,
                              float(row['top_east']), float(row['top_north'])))
    assert len(water) == 734
    first = {}
    for leg, track in enumerate(p.track):
        first.setdefault(int(track), leg)
    assert set(first) == set(range(len(first)))
    variances = []
    for leg in first.values():
        day = date.fromisoformat(p.rec_keys[int(p.rec[leg // 2])][1][-8:])
        doy = day.timetuple().tm_yday
        eligible = [2.25 * (e * e + n * n) / 2 for wd, e, n in water
                    if abs((wd - doy + 182) % 365 - 182) <= 45]
        assert eligible
        variances.append(sum(eligible) / len(eligible))
    selected = []
    with open(speeds_path, encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            if (int(row['minutes']) >= 5 and float(row['along_error']) <= .15
                    and float(row['across_error']) <= .15):
                selected.append(float(row['across']) ** 2)
    assert len(selected) == 368
    return sum(variances) / len(variances), sum(selected) / len(selected)


def check(p, raw, across, along, sign, ref, fraction, scaled, scores, boot, omit, ratios):
    """Check Cartesian rotations and pairwise direct block resampling for one batch."""
    track = np.asarray(p.track, dtype=int)
    raw, ref = np.asarray(raw), np.asarray(ref)
    across, along, sign = map(np.asarray, (across, along, sign))
    assert len(raw) == len(track) and len(ref) == len(set(track))
    assert across.shape == along.shape == sign.shape
    assert across.shape[1] == len(ref) and np.isin(sign, [-1, 1]).all()
    for t in range(len(ref)):
        first = np.flatnonzero(track == t)[0]
        assert np.isclose(np.sin(ref[t] - raw[first]), 0, atol=1e-12)
        assert np.isclose(np.cos(ref[t] - raw[first]), 1, atol=1e-12)
    # Construct east/north vectors at each reference bearing, then take the
    # Cartesian dot product with the normal to each observed bearing.
    east = along * np.cos(ref) - across * np.sin(ref)
    north = along * np.sin(ref) + across * np.cos(ref)
    projected = fraction * sign[:, track] * (
        north[:, track] * np.cos(raw) - east[:, track] * np.sin(raw))
    rotation_error = float(np.max(np.abs(projected - scaled)))
    np.testing.assert_allclose(projected, scaled, rtol=1e-11, atol=1e-11)
    scores = np.asarray(scores)
    calculated = []
    for multiplicity in (None, boot, omit):
        weight = 1 if multiplicity is None else np.asarray(multiplicity)[:, p.run]
        numerator = np.sum(scores * weight, axis=1)
        denominator = np.sum(np.abs(scores) * weight, axis=1)
        assert np.all(denominator > 0)
        calculated.append(numerator / denominator)
    calculated = np.column_stack(calculated)
    ratio_error = float(np.max(np.abs(calculated - ratios)))
    np.testing.assert_allclose(calculated, ratios, rtol=1e-11, atol=1e-11)
    return rotation_error, ratio_error
