#!/usr/bin/env python3
"""Independently audit S52 frame masks, hybrid hashes, and support counts."""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np


RATE = 88200
SCALE = 16000
STATES = ("Local", "Early", "Late")


def centers(receiver, n):
    return (16000 - 7000 * receiver) * RATE + (2 * np.arange(n, dtype=np.int64) + 1) * 768 * SCALE


def window(ticks, targets, low_ms, high_ms):
    # Targets are native 16 kHz samples. Each contains RATE ticks. Multiplying
    # both sides by 1000 keeps inclusive boundaries exact, without float clocks.
    delta = 1000 * (ticks[:, None] - targets[None, :] * RATE)
    return np.any((delta >= low_ms * RATE * SCALE) &
                  (delta <= high_ms * RATE * SCALE), axis=1)


def movement(up, draw, policy, state, receiver):
    context0, context1 = up[draw, policy, 2 * state:2 * state + 2, receiver]
    solo0, solo1 = up[draw, policy, 6:8, receiver]
    moved = np.any(context0 != context1, axis=-1) | np.any(solo0 != solo1, axis=-1)
    context = np.any(context0 != solo0, axis=-1) | np.any(context1 != solo1, axis=-1)
    return moved, context


def expected_masks(up, targets, draw, policy, receiver):
    ticks = centers(receiver, up.shape[-2])
    moved, _ = movement(up, draw, policy, 0, receiver)
    return np.stack((window(ticks, targets[draw], -190, -50) | moved,
                     window(ticks, targets[draw], -320, 300) | moved))


def digest(up, draw, policy, receiver, mask, arm, edit):
    local = up[draw, policy, edit, receiver]
    solo = up[draw, policy, 6 + edit, receiver]
    hybrid = np.where((mask if arm == 0 else ~mask)[:, None], local, solo)
    return np.frombuffer(hashlib.sha256(hybrid.tobytes(order="C")).digest(), dtype=np.uint8)


def verify(up, masks, patches, targets, ticks, rows):
    assert up.shape == (24, 2, 8, 2, 575, 32) and up.dtype == np.uint8
    assert masks.shape == (24, 2, 2, 2, 575) and masks.dtype == np.bool_
    assert patches.shape == (24, 2, 2, 2, 2, 2, 32) and patches.dtype == np.uint8
    assert targets.shape == (24, 5) and targets.dtype == np.int64
    assert ticks.shape == (2, 459) and np.issubdtype(ticks.dtype, np.integer)
    for receiver in range(2):
        all_ticks = centers(receiver, 575)
        selected = all_ticks[(all_ticks >= 32000 * RATE) & (all_ticks < 160000 * RATE)]
        assert len(selected) == (460 if receiver == 0 else 459), ("clock length", receiver)
        assert np.array_equal(ticks[receiver], selected[-459:]), ("S51 clock", receiver)
    expected_rows = {}
    for d in range(24):
        for p, policy in enumerate(("Matched", "Raw")):
            for r, view in enumerate(("B", "E")):
                tick = centers(r, 575)
                fixed = window(tick, targets[d], -320, 300)
                expected = expected_masks(up, targets, d, p, r)
                assert np.array_equal(masks[d, p, :, r], expected), ("mask", d, p, r)
                for m in range(2):
                    for arm in range(2):
                        for edit in range(2):
                            assert np.array_equal(patches[d, p, m, arm, edit, r],
                                                  digest(up, d, p, r, expected[m], arm, edit)), (
                                                      "patch", d, p, m, arm, edit, r)
                for state, name in enumerate(STATES):
                    moved, context = movement(up, d, p, state, r)
                    expected_rows[(d, policy, view, name)] = (
                        int(moved.sum()), int(context.sum()), int((moved & context).sum()),
                        int((context & fixed).sum()), int((moved & ~fixed).sum()))
    seen = set()
    for row in rows:
        key = (int(row["draw"]), row["policy"], row["view"], row["state"])
        assert key in expected_rows and key not in seen, ("support key", key)
        values = tuple(int(row[k]) for k in ("moved", "context", "overlap", "inside", "outside"))
        assert values == expected_rows[key], ("support", key, values, expected_rows[key])
        seen.add(key)
    assert len(seen) == 288 and seen == set(expected_rows), ("support row count", len(seen))


def toy():
    # Explicit inclusive boundaries and one tick beyond each endpoint.
    target = np.array([100000], dtype=np.int64)
    origin = 100000 * 88200
    unit = RATE * SCALE // 1000
    ticks = origin + np.array([-190 * unit - 1, -190 * unit, -50 * unit,
                               -50 * unit + 1], dtype=np.int64)
    assert window(ticks, target, -190, -50).tolist() == [False, True, True, False]
    assert centers(0, 2).tolist() == [16000 * RATE + 768 * SCALE,
                                    16000 * RATE + 3 * 768 * SCALE]
    assert centers(1, 1)[0] == 9000 * RATE + 768 * SCALE
    for v in range(2):
        assert 7 <= window(centers(v, 575), target, -190, -50).sum() <= 9
    up = np.zeros((1, 1, 8, 2, 4, 32), dtype=np.uint8)
    up[0, 0, 0, 0, :, :] = 1
    up[0, 0, 1, 0, :, :] = 1
    up[0, 0, 1, 0, 2, :] = 3
    targets = np.zeros((1, 5), dtype=np.int64)
    masks = expected_masks(up, targets, 0, 0, 0)
    assert masks[0].tolist() == [False, False, True, False]
    assert masks[1].tolist() == [False, False, True, False]
    inside = bytes([0] * 64 + [1] * 32 + [0] * 32)
    outside = bytes([1] * 64 + [0] * 32 + [1] * 32)
    assert digest(up, 0, 0, 0, masks[0], 0, 0).tobytes() == hashlib.sha256(inside).digest()
    assert digest(up, 0, 0, 0, masks[0], 1, 0).tobytes() == hashlib.sha256(outside).digest()
    moved, context = movement(up, 0, 0, 0, 0)
    assert moved.tolist() == [False, False, True, False] and context.all()
    print("PASS toy")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--toy", action="store_true")
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    base = Path(__file__).resolve().parent
    with np.load(base / "s52-tracks.npz", allow_pickle=False) as data:
        up, masks, patches, targets, ticks = (data[k] for k in
                                               ("upstream", "masks", "patch_ids", "targets", "ticks"))
    with (base / "s52-support.csv").open(newline="", encoding="utf-8-sig") as f:
        verify(up, masks, patches, targets, ticks, list(csv.DictReader(f)))
    print("PASS S52 masks, hashes, and support")


if __name__ == "__main__":
    main()
