"""Independently reconstruct the S01 opposed-median cases."""

import csv
import hashlib
import math
from collections import defaultdict
from statistics import median


_DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
_NS = 1_000_000_000


def _ns(value):
    x = float(value)
    if not math.isfinite(x):
        raise ValueError("nonfinite time")
    return round(x * _NS)


def cases(path, trim=False):
    """Return S01 scored cases and leave-one-date-out p, q, and r."""
    with open(path, "rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != _DIGEST:
            raise ValueError("S01 digest does not match the pinned file")

    records = defaultdict(list)
    duplicates = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), start=2):
            rec = row["REC"]
            item = {"rec": rec, "day": rec[:5], "id": line,
                    "role": row["Whale"].strip(), "valid": False}
            try:
                item["start"] = _ns(row["TsTo"])
            except (ValueError, TypeError, OverflowError):
                # No meaningful time ordering exists for an unplaced row.
                raise ValueError(f"invalid TsTo on CSV line {line}") from None
            try:
                count = int(row["nClicks"])
                if count < 2:
                    raise ValueError("too few clicks")
                gaps = tuple(_ns(row[f"ICI{i}"]) for i in range(1, count))
                if any(gap <= 0 for gap in gaps):
                    raise ValueError("invalid gap")
                item.update(gaps=gaps, end=item["start"] + sum(gaps),
                            med=median(gaps), valid=bool(item["role"]))
                duplicates[(rec[:5], count)].append(item)
            except (ValueError, TypeError, KeyError, OverflowError):
                pass
            records[rec].append(item)

    # Compare every eligible pair across tags on the same date, globally.
    for group in duplicates.values():
        for i, left in enumerate(group):
            for right in group[i + 1:]:
                if left["rec"][:6] != right["rec"][:6] and all(
                    abs(x - y) <= 2_000_000
                    for x, y in zip(left["gaps"], right["gaps"])
                ):
                    left["valid"] = right["valid"] = False

    out = []
    for rec, rows in records.items():
        rows.sort(key=lambda row: row["start"])
        history = {}
        record_cases = []
        for i, current in enumerate(rows):
            if not current["valid"]:
                history.clear()
                continue
            if i and rows[i - 1]["valid"]:
                previous = rows[i - 1]
                a_role, b_role = current["role"], previous["role"]
                prior_a, prior_b = history.get(a_role), previous["prior"]
                if (a_role != b_role and previous["end"] < current["start"]
                    and prior_a is not None and prior_b is not None
                    and prior_a["end"] < current["start"]
                    and prior_b["end"] < previous["start"]
                    and current["start"] - prior_a["start"] <= 30 * _NS
                    and current["start"] - prior_b["start"] <= 30 * _NS
                    and current["med"] != prior_a["med"]
                    and previous["med"] != prior_b["med"]
                    and i + 1 < len(rows)):
                    follow = rows[i + 1]
                    if (follow["valid"] and follow["role"] == b_role
                        and current["end"] < follow["start"] <= current["end"] + 4 * _NS):
                        first, last = previous["gaps"][0], follow["gaps"][0]
                        case = {
                            "day": current["day"], "rec": rec,
                            "ids": (prior_a["id"], prior_b["id"], previous["id"],
                                    current["id"], follow["id"]),
                            "cell": (int(previous["med"] > prior_b["med"]),
                                     int(first > 200_000_000),
                                     int((current["med"] + previous["med"]) / 2 > 200_000_000),
                                     int(current["start"] - prior_b["start"] > 5 * _NS)),
                            "a": int(current["med"] > prior_a["med"]),
                            "y": int(last > first), "tie": int(last == first),
                        }
                        record_cases.append(case)
            current["prior"] = history.get(current["role"])
            history[current["role"]] = current
        if trim:
            firsts = {x["id"]: x["gaps"][0] for x in rows if x["valid"]}
            record_cases = [c for c in record_cases
                            if 100_000_000 <= firsts[c["ids"][2]] <= 500_000_000]
        for i, case in enumerate(record_cases):
            case["rot"] = record_cases[(i + 1) % len(record_cases)]["a"]
        out.extend(record_cases)

    for case in out:
        training = [other for other in out
                    if other["day"] != case["day"] and other["cell"] == case["cell"]]
        p = (sum(other["y"] for other in training) + 1) / (len(training) + 2)
        a_training = [other for other in training if other["a"] == case["a"]]
        rot_training = [other for other in training if other["rot"] == case["rot"]]
        case["p"] = p
        case["q"] = (sum(other["y"] for other in a_training) + 4 * p) / (len(a_training) + 4)
        case["r"] = (sum(other["y"] for other in rot_training) + 4 * p) / (len(rot_training) + 4)
    return out
