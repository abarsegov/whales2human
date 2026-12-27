"""Independent synthetic-only reference for the S78 empty-interval bridge."""
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s78_geometry_check import reference,gram


def bridge(g, candidate, call):
    """Return axis empty-interval fraction and geometry-gated labels."""
    if g is None or len(candidate) == 0:
        return -3., []
    g = np.asarray(g, dtype=float)
    # SVD of the positive Gram recovers the same leading axis up to sign.
    u, _, _ = np.linalg.svd((g + g.T) / 2)
    axis = u[:, 0]
    assert np.where(axis * np.sign(axis[0]) > 0, 1, -1).tolist() == list(candidate)
    assert np.any(axis < 0) and np.any(axis > 0)
    gap = float((np.min(axis[axis > 0]) - np.max(axis[axis < 0])) / np.ptp(axis))
    return gap, list(call) if len(call) and gap >= .40 else []


def check(x):
    g = gram(np.asarray(x)[:, None])
    _, _, candidate, call = reference(g)
    return g, candidate, call, bridge(g, candidate, call)


def main():
    n = 30
    midpoints = (2 * np.arange(n) + 1) / n - 1
    signs = np.r_[np.ones(n // 2), -np.ones(n // 2)]
    g, candidate, call, (gap, final) = check(signs)
    assert gap > .999999 and final == call == candidate
    for x in (midpoints, np.tanh(np.pi * midpoints)):
        _, candidate, call, (gap, final) = check(x)
        assert candidate and gap < .40 and not final
    _, candidate, call, (gap, final) = check(np.tanh(8 * np.pi * midpoints))
    assert candidate and gap >= .40 and final==candidate
    theta = 2 * np.pi * np.arange(n) / n
    circle = gram(np.column_stack((np.cos(theta), np.sin(theta))))
    _, _, candidate, call = reference(circle)
    assert not candidate and bridge(circle, candidate, call) == (-3., [])
    assert bridge(None, [], []) == (-3., [])
    # Positive and negative coordinate scales represent the same Gram matrix.
    for scale in (2., -2.):
        _, c, a, result = check(scale * signs)
        assert c == candidate_signs and a == candidate_signs and result[1] == candidate_signs
        np.testing.assert_allclose(result[0], 1.)
    rng = np.random.default_rng(78)
    perm = rng.permutation(n)
    gp = g[np.ix_(perm, perm)]
    _, _, cp, ap = reference(gp)
    expected = np.asarray(candidate_signs)[perm]
    expected *= expected[0]
    assert cp == ap == expected.tolist()
    gap, final = bridge(gp, cp, ap)
    np.testing.assert_allclose(gap, 1.)
    assert final == cp
    # The gap is reported even if the geometry gate does not call.
    assert bridge(gp, cp, [])[0] == gap and bridge(gp, cp, [])[1] == []
    print('PASS central interval check and steep saturation counterexample')


candidate_signs = np.r_[np.ones(15, dtype=int), -np.ones(15, dtype=int)].tolist()
if __name__ == '__main__':
    main()


