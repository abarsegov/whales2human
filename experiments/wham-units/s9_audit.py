"""Independent S9 table audit. Default: sibling artifacts; --self-test: toys only."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np


SHAPES = {
    "phase": (16, 3, 2, 3, 4, 3, 33),
    "copy": (16, 3, 2, 3, 3, 3, 33),
    "same": (16, 3, 2, 2, 3, 3, 33),
    "moved": (16, 3, 2, 2, 3, 3, 33),
}
BITS = {"phase": 10, "copy": 3, "same": 2, "moved": 2}
COLUMNS = ["draw", "arm", "mode", "view", "family", "rank", "hit",
           "chance", "copy", "same", "moved"]
ARMS = ("H", "D", "P")
MODES = ("shape", "level")
VIEWS = ("clean", "earlier", "receiver", "added")
QUERIES = np.array([2, 12, 22], dtype=np.int64)
CANDIDATES = np.array([5, 6, 7, 8, 9, 15, 16, 17, 18, 19], dtype=np.int64)
ATOL = 1e-12


def require(condition, message):
    if not condition:
        raise ValueError(message)


def weights(masks, candidates):
    require(masks.dtype == np.dtype("uint16"), "Masks must have uint16 dtype")
    require(bool(np.all((masks > 0) & (masks < (1 << candidates)))),
            "Empty mask or candidate bit outside allowed range")
    selected = ((masks[..., None] >> np.arange(candidates)) & 1).astype(np.float64)
    return selected / selected.sum(axis=-1, keepdims=True)


def phase_scores(period):
    # Integer distances preserve exact equal-error ties and the 0.05 boundary.
    remainder = (64000 * (QUERIES[:, None] - CANDIDATES[None, :])) % period
    distance = np.minimum(remainder, period - remainder)
    ranks = np.empty((3, 10), dtype=np.float64)
    for query in range(3):
        for candidate in range(10):
            other = np.delete(distance[query], candidate)
            ranks[query, candidate] = (
                np.count_nonzero(other > distance[query, candidate])
                + .5 * np.count_nonzero(other == distance[query, candidate])
            ) / 9.0
    hits = (20 * distance <= period).astype(np.float64)
    return ranks, hits


def expected_row(arrays, period, draw, arm, mode, view, family):
    ranks, hits = phase_scores(period)
    phase = weights(arrays["phase"][draw, arm, mode, family, view], 10)
    result = {
        "rank": float(np.mean(np.sum(phase * ranks[:, None, :], axis=-1))),
        "hit": float(np.mean(np.sum(phase * hits[:, None, :], axis=-1))),
        "chance": float(hits.mean()),
        "copy": None, "same": None, "moved": None,
    }
    if view:
        copies = weights(arrays["copy"][draw, arm, mode, family, view - 1], 3)
        result["copy"] = float(np.mean(np.stack([
            copies[query, :, query] for query in range(3)
        ])))
        if family < 2:
            for task in ("same", "moved"):
                choice = weights(arrays[task][draw, arm, mode, family, view - 1], 2)
                result[task] = float(choice[..., family].mean())
    return result


def audit(directory):
    raw = (directory / "s9-choices.npz").read_bytes()
    ledger = json.loads((directory / "s9-ledger.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(raw).hexdigest()
    require(ledger.get("choices_sha256") == digest, "Choices SHA256 mismatch")
    periods = ledger.get("periods")
    require(isinstance(periods, list) and len(periods) == 16, "Expected 16 periods")
    for draw, period in enumerate(periods):
        require(type(period) is int, "Period must be an integer")
        expected = int(np.random.default_rng(np.random.SeedSequence([26122661, draw]))
                       .integers(48000, 60801))
        require(period == expected, f"Draw {draw}: period replay mismatch")
    with np.load(io.BytesIO(raw), allow_pickle=False) as archive:
        require(set(archive.files) == set(SHAPES) and len(archive.files) == 4,
                "Unexpected NPZ keys")
        arrays = {key: archive[key] for key in SHAPES}
    for key, shape in SHAPES.items():
        require(arrays[key].shape == shape, f"{key}: unexpected shape")
        weights(arrays[key], BITS[key])
    seen = set()
    with (directory / "s9-table.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == COLUMNS, "Unexpected CSV columns/order")
        for line, row in enumerate(reader, start=2):
            require(None not in row and all(value is not None for value in row.values()),
                    f"Line {line}: malformed row")
            draw, family = int(row["draw"]), int(row["family"])
            require(row["draw"] == str(draw) and row["family"] == str(family),
                    f"Line {line}: noncanonical integer")
            require(0 <= draw < 16 and 0 <= family < 3, f"Line {line}: invalid index")
            arm, mode, view = (ARMS.index(row["arm"]), MODES.index(row["mode"]),
                               VIEWS.index(row["view"]))
            key = (draw, arm, mode, view, family)
            require(key not in seen, f"Line {line}: duplicate row {key}")
            seen.add(key)
            values = expected_row(arrays, periods[draw], *key)
            for column, expected in values.items():
                if expected is None:
                    require(row[column] == "", f"Line {line}: {column} must be blank")
                else:
                    actual = float(row[column])
                    require(math.isfinite(actual) and abs(actual - expected) <= ATOL,
                            f"Line {line}: {column} mismatch: {actual!r} vs {expected!r}")
    require(len(seen) == 16 * 3 * 2 * 4 * 3, "Incomplete CSV row grid")
    print(f"PASS: {len(seen)} rows, all mask scores, periods and SHA256; atol={ATOL:g}")


def self_test():
    w = weights(np.array([1, 2, 3, 7], dtype=np.uint16), 3)
    np.testing.assert_array_equal(w[:3], [[1, 0, 0], [0, 1, 0], [.5, .5, 0]])
    np.testing.assert_allclose(w[3], [1 / 3] * 3)
    for bad in (0, 8):
        try:
            weights(np.array([bad], dtype=np.uint16), 3)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid mask accepted")
    for period in (48000, 51200, 60800):
        rank, hit = phase_scores(period)
        np.testing.assert_allclose(rank.mean(axis=1), .5, atol=1e-15)
        require(bool(np.all((hit == 0) | (hit == 1))), "Nonbinary hit")
    # Uniform ties yield opportunity rate, chance rank and classification chance.
    arrays = {key: np.full(shape, (1 << BITS[key]) - 1, dtype=np.uint16)
              for key, shape in SHAPES.items()}
    for family in range(3):
        row = expected_row(arrays, 51200, 0, 0, 0, 1, family)
        require(abs(row["rank"] - .5) < ATOL, "Uniform rank failed")
        require(abs(row["hit"] - row["chance"]) < ATOL, "Uniform hit failed")
        require(abs(row["copy"] - 1 / 3) < ATOL, "Uniform copy failed")
        require(row["same"] == (None if family == 2 else .5), "Uniform same failed")
        require(row["moved"] == (None if family == 2 else .5), "Uniform moved failed")
    for query in range(3):
        arrays["copy"][..., query, :] = 1 << query
    for family in range(2):
        arrays["same"][:, :, :, family] = 1 << family
        arrays["moved"][:, :, :, family] = 1 << family
        row = expected_row(arrays, 51200, 0, 0, 0, 1, family)
        require(all(row[key] == 1 for key in ("copy", "same", "moved")),
                "Target-index scoring failed")
    require(expected_row(arrays, 51200, 0, 0, 0, 0, 0)["copy"] is None,
            "Clean blank failed")
    print("PASS: in-memory toys only; no audit artifacts read")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        self_test() if args.self_test else audit(Path(__file__).resolve().parent)
    except (ValueError, KeyError, OSError, TypeError, AssertionError) as error:
        raise SystemExit(f"FAIL: {error}") from None
