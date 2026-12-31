"""Reflection sign and unit tests, no recordings."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reflect as r


def test():
    a = r.unit(np.array([1.,1.,1.]))
    u = np.array([r.unit(np.array([1.,y,z])) for y,z in [
        (-.3,0.),(-.2,0.),(-.1,0.),(0,0.),(.1,.05),(.2,.1)]])
    sep,scores = r.paired(a,u,2)
    np.testing.assert_allclose(scores[:4],0,atol=1e-9)
    assert sep>30 and scores[-1]>scores[-2]>0
    a[-1] *= -1
    neg = r.paired(a,u,2)[1]
    np.testing.assert_allclose(neg,-scores,atol=1e-9)
    rng = np.random.default_rng(218)
    x = rng.normal(size=(4,15*r.RATE)).astype("float32")
    q = r.lander.usable(r.lander.detect(x)[0])
    print("planar tie, toward and away, channel detector smoke check passed")


if __name__=="__main__":
    test()
