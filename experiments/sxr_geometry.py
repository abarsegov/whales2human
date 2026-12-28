"""SXR. Apply the frozen same-delay check to the retained 16 kHz arrays."""
import json
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxq_geometry import ALT, check, fixture, compare, maps
from sxr_inventory import candidates


def inspect(cal, verbose=False):
    fixture()
    files = candidates(cal)
    configs = {r["dep"]: r["cal"] for r in files.values()}
    second = json.loads(check(ALT/"arrays.json", "dee96b8e57b484e8bf9decc7d768ab4da1534653"))
    audit = check(ALT/"two-verticals/leans.txt", "93b4ca151c8c22c67a22d445777fd9580f26265d").decode()
    if verbose:
        print("Common-delay and frame fixtures passed")
        print("Array periods min-days min-pairs vertical-deg abs-elevation-deg(p50 p95 max) singular-values eligible")
    keep = set()
    for k, cfg in sorted(configs.items()):
        counts = re.findall(r"^"+k+r" .*?100 clicks, (\d+) days, (\d+) pairs", audit, re.M)
        assert len(counts) == 1
        days, pairs = np.array(counts, dtype=int).min(axis=0)
        alt = second[k]
        gap, err, scales = compare(*maps(cfg, alt), np.array(cfg["up"]), np.array(alt["up"]))
        passed = days >= 2 and pairs >= 100 and gap < 5 and err[1] < 5
        if passed:
            keep.add(k)
        if verbose:
            print(k, len(counts), days, pairs, *(f"{v:.5f}" for v in (gap, *err, *scales)), int(passed))
    return keep


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    inspect(sys.argv[1], True)
