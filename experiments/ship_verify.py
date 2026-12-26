"""Deterministic consistency checks for the weights in SP-02 and SP-03."""
from pathlib import Path
import sys

import numpy as np

from ship_check import Model, Sampling, cases, ships


def check(root, path):
    c, u, _ = cases(root)
    m = Model(c, u)
    for lag in (180, 360):
        rows = ships(path, lag)
        keys = sorted({r[0] for r in rows})
        counts = {s: sum(k[0][:3] == s for k in keys)
                  for s in sorted({k[0][:3] for k in keys})}
        print(lag, 'passages', counts)
        for method in ('pairs', 'passage', 'site', 'local', 'balanced'):
            sampler = Sampling(m, rows, lag, method)
            for seed in (None, 41, 42, 43):
                rng = np.random.default_rng(seed) if seed is not None else None
                distributions = sampler.weights(rng)
                assert np.all(np.sum([mask for mask, _ in distributions], axis=0) == 1)
                covered = 0
                for mask, weights in distributions:
                    assert np.all(weights >= 0) and weights.sum() > 0
                    w = weights / weights.sum()
                    sites = set(m.sites[mask])
                    available = sites.intersection(counts)
                    if method in ('local', 'balanced') and available:
                        assert len(available) == len(sites) == 1
                        assert np.isclose(w[sampler.site == next(iter(available))].sum(), 1)
                        covered += mask[m.rec].sum()
                    elif method in ('site', 'balanced'):
                        assert all(np.isclose(w[sampler.site == s].sum(), 1 / len(counts))
                                   for s in counts)
                    if seed is None:
                        for i, k in enumerate(keys):
                            s = k[0][:3]
                            if method == 'passage':
                                assert np.isclose(w[sampler.p == i].sum(), 1 / len(keys))
                            if method in ('site', 'balanced') and w[sampler.p == i].sum():
                                n = 1 if method == 'balanced' and available else len(counts)
                                assert np.isclose(w[sampler.p == i].sum(), 1 / (n * counts[s]))
                            if method in ('pairs', 'local'):
                                assert np.allclose(w[w > 0], 1 / (w > 0).sum())
                if method in ('local', 'balanced'):
                    assert covered == 71
        print(lag, 'weights and allocations verified')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
