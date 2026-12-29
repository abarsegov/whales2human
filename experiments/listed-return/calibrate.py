"""Conditional calibration of the full score rule on fixed issue inputs."""
from collections import Counter
from math import sqrt
import sys

import numpy as np
from conditional import predict, sample
from listed import decision


def interval(k, n):
    # 95% Wilson interval for Monte Carlo noise.
    q = 1.959963984540054
    p = k/n
    d = 1 + q*q/n
    middle = (p + q*q/(2*n))/d
    half = q*sqrt(p*(1-p)/n + q*q/(4*n*n))/d
    return f"{k}/{n} [{max(0,middle-half):.4f},{min(1,middle+half):.4f}]"


def main(paths):
    rows, day, x, c, z = sample(paths)
    group = np.array([r["group"] for r in rows])
    all_rows = np.ones(len(rows), bool)
    q = predict(x[:,:22], c.astype(int), day, all_rows, all_rows)
    p = predict(x[:,:22], z, day, c, all_rows)
    base = np.column_stack([q, p])
    logits = np.log(base) - np.log1p(-base)
    seeds = np.random.default_rng(6901)
    episode = [r["episode"] for r in rows]
    episodes = {e: j for j, e in enumerate(sorted(set(episode)))}
    ei = np.array([episodes[e] for e in episode])
    dates, di = np.unique(day, return_inverse=True)
    added = {"null": np.zeros(len(rows)),
             "additive": 1.5*(x[:,-2] + x[:,-1] - 1),
             "interaction": np.where(x[:,-2] != x[:,-1], 1.5, -1.5)}
    counts = {k: Counter() for k in added}
    for _ in range(100):
        panel = (logits + .5*seeds.standard_normal((len(dates), 2))[di]
                 + .5*seeds.standard_normal((len(episodes), 2))[ei])
        u = seeds.random(panel.shape)
        yes = u[:,0] < 1/(1 + np.exp(-panel[:,0]))
        for name, delta in added.items():
            identity = u[:,1] < 1/(1 + np.exp(-panel[:,1] - delta))
            event = (yes & identity).astype(int)
            counts[name][decision(day, group, x, yes, event)] += 1
    print("fixed rows dates episodes", len(rows), len(dates), len(episodes))
    print("100 triplets with common shifts and uniforms. Pass fail inconclusive with 95% Wilson intervals")
    for name, result in counts.items():
        assert sum(result.values()) == 100
        print(name, *(interval(result[k], 100) for k in ("pass", "fail", "inconclusive")))


if __name__ == "__main__":
    main(sys.argv[1:])
