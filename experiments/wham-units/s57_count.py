#!/usr/bin/env python3
"""Independent S57 CSV recount and exact-tail verifier (stdlib only)."""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REC_HEADER = ["panel", "draw", "clock", "case", "period", "call", "flat", "score", "ok"]
SCN_HEADER = ["panel", "draw", "arm", "binary", "phasebits", "uniform", "oscillator", "ongrid", "shuffle", "noise", "strict", "safe", "paired"]
CASES = ("Binary", "PhaseBits", "Uniform", "Oscillator", "Permuted", "OnGrid", "Ambiguous", "Shuffle", "Noise")
NAMED = ("binary", "phasebits", "uniform", "oscillator", "ongrid", "shuffle", "noise")
CASE_FOR = {x.lower(): x for x in CASES}


def fail(msg: str) -> None:
    raise ValueError(msg)


def read_csv(path: Path, header: list[str]) -> list[dict[str, object]]:
    with path.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        if r.fieldnames != header:
            fail(f"{path.name}: schema {r.fieldnames!r} != {header!r}")
        out = []
        for no, row in enumerate(r, 2):
            try:
                row["draw"] = int(row["draw"])
                for k in ("period", "call", "flat", "ok"):
                    if k in row:
                        row[k] = int(row[k])
                if "score" in row:
                    row["score"] = float(row["score"])
            except (TypeError, ValueError) as e:
                fail(f"{path.name}:{no}: bad numeric field ({e})")
            out.append(row)
    return out


def panel_kind(panel: str, clocks: set[str]) -> str:
    if {"F0", "F1"} & clocks or "fresh" in panel.lower():
        return "fresh"
    if {"H0", "H1", "H2", "H3", "A0", "A1", "A2", "A3"} & clocks or "prior" in panel.lower():
        return "prior"
    fail(f"cannot classify panel {panel!r}")


def expected_clocks(kind: str) -> tuple[str, ...]:
    return ("Exact", "G0", "G1", "F0", "F1") if kind == "fresh" else ("Exact", "G0", "G1", "H0", "H1", "H2", "H3", "A0", "A1", "A2", "A3")


def arms(kind: str) -> dict[str, tuple[str, ...]]:
    base = {c: (c,) for c in expected_clocks(kind)}
    base["G"] = ("G0", "G1")
    if kind == "fresh":
        base["F"] = ("F0", "F1")
    else:
        base["H"] = ("H0", "H1", "H2", "H3")
        base["A"] = ("A0", "A1", "A2", "A3")
    return base


def validate_records(rows: list[dict[str, object]]) -> dict[tuple[str, int, str], list[dict[str, object]]]:
    groups: dict[tuple[str, int, str], list[dict[str, object]]] = defaultdict(list)
    panel_clocks: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        panel, draw, clock, case = str(row["panel"]), int(row["draw"]), str(row["clock"]), str(row["case"])
        if case not in CASES: fail(f"unknown case {case!r}")
        if not isinstance(row["score"], float) or not math.isfinite(float(row["score"])): fail("non-finite score")
        period, call, flat, ok = int(row["period"]), int(row["call"]), int(row["flat"]), int(row["ok"])
        if period not in (0, 1) or call not in (0, 1) or flat not in (0, 1): fail("period/call/flat must be binary")
        if call and (period != 1 or flat != 0): fail("call implies period=1 and flat=0")
        if case == "Permuted":
            if ok != -1: fail("Permuted ok must be -1")
        elif case in ("Binary", "PhaseBits"):
            if ok not in (0, 1) or (ok == 1 and not (call == 1 and period == 1)):
                fail(f"invalid recovery flag for {case}")
        elif ok != 1 - call:
            fail(f"ok != 1-call for {case}")
        panel_clocks[panel].add(clock)
        groups[(panel, draw, clock)].append(row)
    for panel, clocks in panel_clocks.items():
        kind = panel_kind(panel, clocks)
        if set(expected_clocks(kind)) != clocks: fail(f"{panel}: clock grid mismatch")
    for key, rs in groups.items():
        if len(rs) != len(CASES) or {str(x["case"]) for x in rs} != set(CASES): fail(f"{key}: must contain exactly nine cases")
    return groups


def outcome(groups, panel: str, draw: int, arm: tuple[str, ...], case: str) -> bool:
    rs = [groups[(panel, draw, c)] for c in arm]
    return all(next(x for x in block if x["case"] == case)["ok"] == 1 for block in rs)


def recount(records: list[dict[str, object]], scenes: list[dict[str, object]]) -> dict[str, object]:
    groups = validate_records(records)
    keys = {(p, d) for p, d, _ in groups}
    scene_by_key = {}
    for s in scenes:
        key = (str(s["panel"]), int(s["draw"]), str(s["arm"]))
        if key in scene_by_key: fail(f"duplicate scene {key}")
        scene_by_key[key] = s
    expected_scene_keys = {(p, d, a) for p, d in keys for a in arms(panel_kind(p, {c for pp, dd, c in groups if pp == p}))}
    if set(scene_by_key) != expected_scene_keys: fail("scene group grid mismatch")
    strict_map = {}
    for (panel, draw) in keys:
        kind = panel_kind(panel, {c for pp, dd, c in groups if pp == panel})
        for arm, clocks in arms(kind).items():
            s = scene_by_key[(panel, draw, arm)]
            vals = {name: outcome(groups, panel, draw, clocks, CASE_FOR[name]) for name in NAMED}
            amb = outcome(groups, panel, draw, clocks, "Ambiguous")
            osc = [next(x for x in groups[(panel, draw, c)] if x["case"] == "Oscillator") for c in clocks]
            perm = [next(x for x in groups[(panel, draw, c)] if x["case"] == "Permuted") for c in clocks]
            paired = all(int(x["period"]) == 1 for x in osc + perm) and all(float(a["score"]) - float(b["score"]) >= .10 for a, b in zip(osc, perm))
            expected = {**vals, "strict": all(vals.values()), "safe": amb, "paired": paired}
            for name, val in expected.items():
                if int(s[name]) != int(val): fail(f"scene {panel}/{draw}/{arm}: {name} mismatch")
            strict_map[(panel, draw, arm)] = expected["strict"]
    def tail(a: str, b: str) -> dict[str, object]:
        pairs = [(strict_map[(p, d, a)], strict_map[(p, d, b)]) for p, d in keys if (p, d, a) in strict_map and (p, d, b) in strict_map]
        wins = sum(x and not y for x, y in pairs)
        n = sum(x != y for x, y in pairs)
        prob = sum(math.comb(n, k) for k in range(wins, n + 1)) / (2 ** n) if n else 1.0
        return {"discordances": n, "wins": wins, "p": prob}
    fresh = {(p, d) for p, d in keys if panel_kind(p, {c for pp, dd, c in groups if pp == p}) == "fresh"}
    # Restrict tails to fresh Exact/G/F triplets.
    old = strict_map
    strict_map = {k: v for k, v in old.items() if (k[0], k[1]) in fresh}
    return {"fresh_exact_gt_g": tail("Exact", "G"), "fresh_f_gt_g": tail("F", "G"), "scene_groups": len(scene_by_key), "record_groups": len(groups)}


def toy() -> None:
    rec = []
    for clock in ("Exact", "G0", "G1", "F0", "F1"):
        for case in CASES:
            call = 1 if case in ("Binary", "PhaseBits") else 0; period = 1; flat = 0; ok = 1
            if case == "Permuted": ok = -1
            if case in ("Binary", "PhaseBits"): ok = 1
            rec.append({"panel": "fresh", "draw": 0, "clock": clock, "case": case, "period": period, "call": call, "flat": flat, "score": .2 if case == "Oscillator" else 0., "ok": ok})
    scenes = []
    for arm, clocks in arms("fresh").items():
        d = {"panel": "fresh", "draw": 0, "arm": arm}
        for n in NAMED: d[n] = 1
        d.update(strict=1, safe=1, paired=1)
        scenes.append(d)
    out = recount(rec, scenes)
    assert out["scene_groups"] == 7 and out["fresh_exact_gt_g"]["discordances"] == 0


def main() -> int:
    try:
        if "--toy" in sys.argv[1:]:
            toy(); print(json.dumps({"toy": "ok"}, sort_keys=True)); return 0
        root = Path(__file__).resolve().parent
        out = recount(read_csv(root / "s57-records.csv", REC_HEADER), read_csv(root / "s57-scenes.csv", SCN_HEADER))
        print(json.dumps(out, sort_keys=True, separators=(",", ":")))
        return 0
    except (OSError, ValueError, AssertionError) as e:
        print(f"s57_count: {e}", file=sys.stderr); return 2


if __name__ == "__main__":
    raise SystemExit(main())
