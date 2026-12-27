"""Independent verification of a template decoder's score and six metrics."""
import numpy as np


def audit(truth, obs, answer, templates):
    truth = np.asarray(truth, dtype=float)
    obs = np.asarray(obs, dtype=float)
    value, remove, supplied, key, kept_indices, d = answer
    supplied = np.asarray(supplied, dtype=float)
    kept = np.asarray(kept_indices, dtype=int)
    p = np.asarray(templates[(len(kept) + d, key)], dtype=float)
    assert len(obs) >= 2 and obs[-1] > obs[0]
    assert len(kept) >= 2 and len(p) == len(kept) + d
    assert np.all(np.diff(kept) > 0) and kept[0] >= 0 and kept[-1] < len(p)
    assert np.all(np.diff(p) > 0)
    assert remove == -1 or 0 < remove < len(obs) - 1
    retained = obs if remove == -1 else np.delete(obs, remove)
    assert len(retained) == len(kept)
    z = (retained - obs[0]) / (obs[-1] - obs[0])
    x = p[kept]
    # Segment selection and affine interpolation/extrapolation are independent
    # of the upstream interpolation implementation.
    segment = np.clip(np.searchsorted(x, p, side='right') - 1, 0, len(x) - 2)
    frac = (p - x[segment]) / (x[segment + 1] - x[segment])
    rebuilt = (1 - frac) * z[segment] + frac * z[segment + 1]
    assert supplied.shape == rebuilt.shape
    assert np.allclose(rebuilt, supplied, rtol=0, atol=1e-8)
    template_z = (x - x[0]) / (x[-1] - x[0])
    observed_z = (retained - retained[0]) / (retained[-1] - retained[0])
    score = np.sum((observed_z[1:-1] - template_z[1:-1]) ** 2) / (2 * .02 ** 2)
    score += 2 * (d + int(remove >= 0))
    assert abs(float(score) - value) <= 1e-8
    pred = rebuilt * (obs[-1] - obs[0]) + obs[0]
    original_pred = supplied * (obs[-1] - obs[0]) + obs[0]
    # Ordered maximum-cardinality bipartite matching via dynamic programming.
    dp = np.zeros((len(truth) + 1, len(pred) + 1), dtype=int)
    for i in range(1, len(truth) + 1):
        for j in range(1, len(pred) + 1):
            dist = abs(truth[i - 1] - pred[j - 1])
            if abs(dist - .025) <= 1e-12:
                dist = abs(truth[i - 1] - original_pred[j - 1])
            dp[i, j] = max(dp[i - 1, j], dp[i, j - 1],
                           dp[i - 1, j - 1] + int(dist <= .025))
    hit = int(dp[-1, -1])
    fp, fn = len(pred) - hit, len(truth) - hit
    if len(pred) != len(obs):
        modified = 1
    else:
        diffs = np.abs(pred - obs)
        close = diffs <= 1e-10
        boundary = np.abs(diffs - 1e-10) <= 1e-12
        close[boundary] = np.abs(original_pred - obs)[boundary] <= 1e-10
        modified = int(not np.all(close))
    return [(fp + fn) / len(truth), int(fp + fn == 0),
            int(len(pred) == len(truth)), modified, fp, fn]


if __name__ == '__main__':
    t = np.array([0., .3, .7, 1.])
    bank = {(4, 7): t}
    assert audit(t, t, (0., -1, t, 7, [0, 1, 2, 3], 0), bank) == [0., 1, 1, 0, 0, 0]
    obs = t[[1, 2, 3]]
    supplied = (t - obs[0]) / (obs[-1] - obs[0])
    assert audit(t, obs, (2., -1, supplied, 7, [1, 2, 3], 1), bank) == [0., 1, 1, 1, 0, 0]
    obs = np.array([0., .3, .5, .7, 1.])
    assert audit(t, obs, (2., 2, t, 7, [0, 1, 2, 3], 0), bank) == [0., 1, 1, 1, 0, 0]
    try:
        audit(t, t, (1., -1, t, 7, [0, 1, 2, 3], 0), bank)
    except AssertionError:
        pass
    else:
        raise AssertionError('incorrect score accepted')
    print('pc_verify: fixtures passed')
