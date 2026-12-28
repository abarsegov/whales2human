"""Exact forecast algebra independent of T-1789's neighbour function."""
from fractions import Fraction as Q
from pathlib import Path
from runpy import run_path


def calculate(now, old):
    v, u, d, a, w = (Q(now[f]) for f in ("last_rate", "rate_before", "depth_m",
                                         "neighbours_depth_m", "neighbours_rate"))
    before = Q(old["neighbours_depth_m"])
    speed = Q(old["neighbours_rate"])
    x = d/500
    baseline = (215 + 323*v + 187*u - 35*x - 69*min(d/300,1) - 83*x*x)/1000
    fresh = baseline + w/100 + Q(128,500000)*(a-d)
    projected = baseline + speed/100 + Q(128,500000)*(before+120*speed-d)
    return fresh, projected


if __name__ == "__main__":
    run_path(str(Path(__file__).with_name("dsc_verify.py")), run_name="__main__")
    sample = dict(last_rate="0", rate_before="0", depth_m="0", neighbours_depth_m="120", neighbours_rate="1")
    earlier = dict(neighbours_depth_m="0", neighbours_rate="1")
    assert calculate(sample, earlier)==(Q("0.25572"),)*2
    print("drc_verify: equal-forecast fixture passed")
