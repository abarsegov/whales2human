"""Audit the same Jordan worlds using a pair-weighted rather than block-summed calculation."""
import contextlib
import io
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jordan_current as demo

original = demo.summarize
worst, count = 0., 0


def check(p, scores, boot, omit):
    global worst, count
    answer = original(p, scores, boot, omit)
    assert (boot.sum(1) == len(p.b)).all()
    assert (omit.sum(1) == len(p.b)-1).all()
    assert (omit[:, p.b.argmax()] == 0).all()

    def direct(weight):
        y = scores * weight
        return y.sum(1) / np.abs(y).sum(1)

    reference = np.column_stack((direct(1), direct(boot[:, p.run]), direct(omit[:, p.run])))
    worst = max(worst, float(abs(reference - answer).max()))
    count += answer.size
    return answer


def check_projection():
    # Calculate angular change from two points instead of using transverse projection.
    angles = np.arange(-12, 13) * np.pi / 12
    for u, v in [(0, 1), (1, 0), (-.13, .27)]:
        pos = 4000 * np.exp(1j * angles)
        vel = u + 1j*v
        numerical = np.rad2deg(np.angle((pos+.01*vel)/(pos-.01*vel))) * 60 / .02
        predicted = demo.DEG * demo.project(u, v, angles)/4000
        np.testing.assert_allclose(numerical, predicted, atol=1e-9, rtol=0)


if __name__ == "__main__":
    check_projection()
    root, current, receipt = map(Path, sys.argv[1:])
    demo.summarize = check
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        p = demo.make(demo.pairs(root), True)
        demo.simulate(p, current)
    assert count == 3*22*demo.N and worst < 1e-12
    assert output.getvalue().splitlines() == receipt.read_text(encoding="utf-8").splitlines()
    print("75 projections, full receipt and", count, "ratios verified, max difference", f"{worst:.3g}")
