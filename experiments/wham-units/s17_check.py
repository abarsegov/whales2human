"""Independently replay S17 features and verify its table and ledger."""

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("H", "D")
GEOMETRIES = ("grid", "free")
CARRIERS = ("old", "new")
VIEWS = ("pos", "neg", "difference")


def correlation(a, b):
    a = np.asarray(a, dtype=np.float64).reshape(-1)
    b = np.asarray(b, dtype=np.float64).reshape(-1)
    a = a - a.mean()
    b = b - b.mean()
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na <= 1e-12 or nb <= 1e-12:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def flag(value):
    value = value.strip().lower()
    require(value in ("true", "false", "1", "0"), f"invalid flag: {value}")
    return value in ("true", "1")


def main():
    with (ROOT / "s17-table.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    expected = {
        (draw, arm, geometry, carrier, view)
        for draw in range(24)
        for arm in ARMS
        for geometry in GEOMETRIES
        for carrier, view in [(c, v) for c in CARRIERS for v in VIEWS] + [("noise", "noise")]
    }
    indexed = {}
    for row in rows:
        key = (int(row["draw"]), row["arm"], row["geometry"], row["carrier"], row["view"])
        require(key in expected and key not in indexed, f"unexpected or duplicate row: {key}")
        indexed[key] = row
    require(set(indexed) == expected, f"missing rows: {len(expected - set(indexed))}")

    hits = {}
    with np.load(ROOT / "s13-maps.npz", allow_pickle=False) as maps:
        for draw in range(24):
            fold = draw % 4
            for geometry in GEOMETRIES:
                tracks = {}
                for carrier, view in [(c, v) for c in CARRIERS for v in ("pos", "neg")] + [("noise", "noise")]:
                    tag = f"{geometry}_{carrier}" if carrier == "noise" else f"{geometry}_{carrier}_{view}"
                    with np.load(ROOT / "s17_cache" / f"{draw:02d}-{tag}.npz", allow_pickle=False) as data:
                        p = np.asarray(data["P"], dtype=np.float64)
                        require(p.shape == (40, 1) and np.isfinite(p).all(), f"bad P: {draw} {tag}")
                        for arm in ARMS:
                            raw = np.asarray(data[arm], dtype=np.float64)
                            d = 1280 if arm == "H" else 32
                            b = np.asarray(maps[f"{arm}{fold}_b"], dtype=np.float64)
                            x = np.asarray(maps[f"{arm}{fold}_x"], dtype=np.float64)
                            y = np.asarray(maps[f"{arm}{fold}_y"], dtype=np.float64)
                            require(raw.shape == (40, d) and b.shape == (d, 8) and x.shape == (d,) and y.shape == (4,), f"bad shape: {draw} {tag} {arm}")
                            projected = (raw - x) @ b + np.tile(y, 2)
                            require(np.isfinite(projected).all(), f"nonfinite projection: {draw} {tag} {arm}")
                            tracks[(arm, carrier, view)] = (projected[:, 0] - projected[:, 3], projected[:, 4] - projected[:, 7], p[:, 0].copy())
                for arm in ARMS:
                    for carrier in CARRIERS:
                        pos = tracks[(arm, carrier, "pos")]
                        neg = tracks[(arm, carrier, "neg")]
                        tracks[(arm, carrier, "difference")] = tuple(a - b for a, b in zip(pos, neg))
                    for carrier, view in [(c, v) for c in CARRIERS for v in VIEWS] + [("noise", "noise")]:
                        key = (draw, arm, geometry, carrier, view)
                        aligned, lagged, reference = tracks[(arm, carrier, view)]
                        r = correlation(aligned, reference)
                        lag = correlation(lagged, reference)
                        gain = r - lag
                        hit = r >= 0.50 and gain >= 0.20
                        row = indexed[key]
                        for name, value in (("r", r), ("lag", lag), ("gain", gain)):
                            observed = float(row[name])
                            require(np.isfinite(observed) and abs(observed - value) <= 1e-9, f"{key}: {name} mismatch")
                        require(flag(row["hit"]) == hit, f"{key}: hit mismatch")
                        hits[key] = hit

    with (ROOT / "s17-ledger.json").open(encoding="utf-8") as f:
        summary = json.load(f)["summary"]
    for arm in ARMS:
        record = summary[arm]
        joint_by_condition = {}
        for geometry in GEOMETRIES:
            for carrier in CARRIERS:
                condition = f"{geometry}_{carrier}"
                entry = record[condition]
                for view in VIEWS:
                    count = sum(hits[(d, arm, geometry, carrier, view)] for d in range(24))
                    require(type(entry[view]) is int and entry[view] == count, f"{arm} {condition} {view}: count mismatch")
                joint = [all(hits[(d, arm, geometry, carrier, v)] for v in VIEWS) for d in range(24)]
                joint_by_condition[condition] = joint
                require(type(entry["joint"]) is int and entry["joint"] == sum(joint), f"{arm} {condition}: joint mismatch")
            noise = sum(hits[(d, arm, geometry, "noise", "noise")] for d in range(24))
            require(type(record[f"{geometry}_noise"]) is int and record[f"{geometry}_noise"] == noise, f"{arm} {geometry}: noise mismatch")
        stable = sum(all(joint[d] for joint in joint_by_condition.values()) for d in range(24))
        require(type(record["stable"]) is int and record["stable"] == stable, f"{arm}: stable mismatch")
        passed = all(sum(joint) >= 20 for joint in joint_by_condition.values()) and stable >= 18
        require(type(record["pass"]) is bool and record["pass"] == passed, f"{arm}: pass mismatch")
    print("S17 table and ledger verified: 672 rows.")


if __name__ == "__main__":
    main()
