"""Independent MP-05 catalogue-neighbour check.

This deliberately treats codas as rows in catalogue order only; it makes no
claim about acoustic time or about the meaning of a matched pair.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path


FIELDS = ("loc", "date", "file", "codanum")
KINDS = {"sure", "place"}


def read_catalogue(path: Path):
    rows = {}
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("raw catalogue missing required fields")
        for row in reader:
            try:
                ident = int(row["codanum"])
            except (TypeError, ValueError) as exc:
                raise ValueError("raw catalogue contains a non-integer ID") from exc
            if ident in rows:
                raise ValueError("duplicate ID in raw catalogue")
            key = (row["loc"], row["date"], row["file"])
            item = (ident, key)
            rows[ident] = item
            groups[key].append(item)
    for values in groups.values():
        values.sort(key=lambda item: item[0])
    return rows, groups


def read_matches(path: Path, catalogue):
    matches = []
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"first", "second", "kind"}
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError("repeats table missing required fields")
        for row in reader:
            try:
                first, second = int(row["first"]), int(row["second"])
            except (TypeError, ValueError) as exc:
                raise ValueError("repeats table contains a non-integer ID") from exc
            kind = row["kind"].strip()
            if kind not in KINDS or first == second:
                raise ValueError("invalid matched row")
            if first not in catalogue or second not in catalogue:
                raise ValueError("matched ID absent from raw catalogue")
            if first in seen or second in seen:
                raise ValueError("duplicate ID in matched rows")
            if catalogue[first][1] != catalogue[second][1]:
                raise ValueError("matched IDs belong to different catalogue files")
            seen.update((first, second))
            matches.append((first, second, kind))
    return matches


def windows(values):
    pairs = set(zip(values, values[1:]))
    triples = set(zip(values, values[1:], values[2:]))
    return pairs, triples


def counts(values):
    return max(0, len(values) - 1), max(0, len(values) - 2)


def variant_stats(values, removed):
    original = [ident for ident, _ in values]
    kept = [ident for ident in original if ident not in removed]
    before, _ = windows(original)
    after, _ = windows(kept)
    return len(before - after), len(after - before), kept


def canonicalize(values, representative):
    return [representative.get(ident, ident) for ident, _ in values]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_s28m", type=Path)
    parser.add_argument("repeats", type=Path)
    args = parser.parse_args(argv)

    catalogue, groups = read_catalogue(args.raw_s28m)
    matches = read_matches(args.repeats, catalogue)

    by_group = defaultdict(list)
    for first, second, kind in matches:
        by_group[catalogue[first][1]].append((first, second, kind))
    matched_keys = sorted(by_group)
    ordinal = {key: number for number, key in enumerate(matched_keys, 1)}

    representative = {}
    for first, second, _ in matches:
        canonical = min(first, second)
        representative[first] = canonical
        representative[second] = canonical

    print(f"VALIDATION raw_unique_ids={len(catalogue)} matched_rows_unique={2 * len(matches)}")
    print(f"BASE total_pairs={sum(counts(v)[0] for v in groups.values())} "
          f"total_triples={sum(counts(v)[1] for v in groups.values())}")

    conditions = {
        "drop_higher": lambda pair: {max(pair[0], pair[1])},
        "drop_lower": lambda pair: {min(pair[0], pair[1])},
        "drop_both": lambda pair: {pair[0], pair[1]},
        "drop_higher_sure": lambda pair: ({max(pair[0], pair[1])}
                                            if pair[2] == "sure" else set()),
    }
    totals = {name: [0, 0] for name in conditions}
    for key in matched_keys:
        values = groups[key]
        pair_list = by_group[key]
        print(f"FILE ordinal={ordinal[key]} pairs={counts(values)[0]} triples={counts(values)[1]}")
        for name, choose in conditions.items():
            removed = set()
            for first, second, kind in pair_list:
                removed.update(choose((first, second, kind)))
            lost, created, _ = variant_stats(values, removed)
            totals[name][0] += lost
            totals[name][1] += created
            print(f"ADJ condition={name} file={ordinal[key]} lost={lost} created={created}")

    for name, (lost, created) in totals.items():
        print(f"ADJ_TOTAL condition={name} lost={lost} created={created}")

    unique_totals = Counter()
    for key in matched_keys:
        values = groups[key]
        pair_rows = by_group[key]
        high_removed = {max(first, second) for first, second, _ in pair_rows}
        low_removed = {min(first, second) for first, second, _ in pair_rows}
        high_kept = variant_stats(values, high_removed)[2]
        low_kept = variant_stats(values, low_removed)[2]
        high_windows = windows(canonicalize([(x, key) for x in high_kept], representative))
        low_windows = windows(canonicalize([(x, key) for x in low_kept], representative))
        pair_only_high = len(high_windows[0] - low_windows[0])
        pair_only_low = len(low_windows[0] - high_windows[0])
        triple_only_high = len(high_windows[1] - low_windows[1])
        triple_only_low = len(low_windows[1] - high_windows[1])
        unique_totals.update({"pair_high": pair_only_high, "pair_low": pair_only_low,
                              "triple_high": triple_only_high, "triple_low": triple_only_low})
        print(f"UNIQUE file={ordinal[key]} pair_high={pair_only_high} pair_low={pair_only_low} "
              f"triple_high={triple_only_high} triple_low={triple_only_low}")
    print("UNIQUE_TOTAL " + " ".join(f"{name}={unique_totals[name]}" for name in
                                    ("pair_high", "pair_low", "triple_high", "triple_low")))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        raise SystemExit(2)
