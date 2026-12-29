"""SECT29-02. Predeclared conjunction at both peak centres, fixed windows."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from replay import fit, replay, rows


def evaluate(i, p, c, method, hit, absolute, at, peak, g, y, ref):
    # Pressure squared on each of three channels separately. No inter-channel delays.
    power = np.mean(np.square(y[at-244:at+244, :3]), axis=1)
    windows = np.lib.stride_tricks.sliding_window_view(power, 8)
    assert len(windows) == 481
    free = at - 240 + windows.mean(1).argmax()
    grid = [(center, shift) for center in (peak, free) for shift in (0, -8, 8)]
    fits = [fit(y, center + shift, g) for center, shift in grid]
    if method == "transfer":
        assert fits[0][1] == int(ref["stage"])
    case = int(c["case"])
    stages = [stage for vals, stage in fits]
    primary = stages[0] == 5
    close = abs(free-peak) <= 16
    all_first = min(stages[:3]) == 5
    all_second = min(stages[3:]) == 5
    survives = close and all_first and all_second
    # The two original marks must also be absent from both listing checks.
    candidate = (method == "transfer" and p["kind"] == "gap" and hit and primary
                 and p["listed"] == "0" and not ref["near_angle"])
    return dict(case=case, day=c["day"], key=(c["file705"], absolute), i=i,
                group=p["kind"] if method == "transfer" else method, candidate=candidate,
                hit=hit, primary=primary, close=close, a=all_first, b=all_second,
                both=survives, delta=int(free-peak), fits=fits)


def included(r):
    return r["hit"] and r["primary"]


def kept(r):
    return r["hit"] and r["both"]


def report(results):
    print("Counts refer to probes unless specified. Visible = earlier positive check.")
    for group in ("visible", "gap", "early", "late"):
        sub = [r for r in results if r["group"] == group]
        assert len(sub) == (307 if group == "visible" else 65)
        orig = [r for r in sub if included(r)]
        good = [r for r in sub if kept(r)]
        print(group, "searched / original hits / hits passing nominal fit",
              len(sub), sum(r["hit"] for r in sub), len(orig))
        print("  among nominal: close / all steered-centre windows / all free-centre windows / joint",
              *(sum(int(r[k]) for r in orig) for k in ("close", "a", "b", "both")))
        print("  joint without hit screen / with screen / unique original peaks / cases",
              sum(int(r["both"]) for r in sub), len(good),
              len({r["key"] for r in good}), len({r["case"] for r in good}))
        dates = sorted(set(r["day"] for r in sub))
        for d in dates:
            here = [r for r in orig if r["day"] == d]
            n = sum(kept(r) for r in here)
            rest = len(orig)-len(here)
            away = f"{(len(good)-n)/rest:.4f}" if rest else "NA"
            print(" ", d, f"{n}/{len(here)}", "retention without date", away)
        if group == "visible":
            assert len(orig) == 285
            visible_ok = 5 * len(good) >= 4 * len(orig)
            print("  visible retention", f"{len(good)/len(orig):.4f}", "passes 80%", visible_ok)
    strict = sorted((r for r in results if r["candidate"]), key=lambda r: r["case"])
    assert [(r["case"], r["i"]) for r in strict] == [(18,168),(26,220)]
    old = {int(r["case"]): r for r in rows("insert")}
    assert len(old) == 40
    assert {i for i, r in old.items() if int(r["strict"])} == {18,26}
    for r in strict:
        i = r["case"]
        assert int(old[i]["strict"]) == 1 and old[i]["gap_strict"] == "0"
        print("case", i, "prediction", r["i"], "free minus original samples", r["delta"],
              "joint", bool(kept(r)))
        for (v, level), (which, offset) in zip(r["fits"], ((a, b) for a in ("original","free") for b in (0,-8,8))):
            print(f"  {which:8s} shift {offset:+d}  rms corr norm kHz deg",
                  " ".join(f"{x:.6f}" for x in v), "stage", level)
    removed = [r["case"] for r in strict if kept(r)]
    print("Cases that would lose gap flag if only surviving strict peaks were inserted:", removed)
    print("Both candidates plus positive check pass:", visible_ok and len(removed) == 2)


if __name__ == "__main__":
    results = []
    replay(sys.argv[1:], lambda *args: results.append(evaluate(*args)))
    report(results)
