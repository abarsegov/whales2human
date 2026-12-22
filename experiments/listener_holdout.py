"""Synthetic method check of PR #1079 at 7b2d1651. No recording inputs."""
from contextlib import redirect_stdout
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import sys
from unittest.mock import patch
import warnings

import numpy as np

SHA = "16adcad4523341a1041c851c639765b6fdb331dceccde812cfe50377243b5817"
EPS = 1e-10
N = 8


def load(path):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected same_call.py from 7b2d1651")
    spec = spec_from_file_location("same_call", path)
    src = module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def generate(seed):
    rng = np.random.default_rng(seed)
    first, second = {}, {}
    for group, name in ((first, "A"), (second, "B")):
        for j in range(4):
            gaps = np.zeros((N, 40))
            gaps[:, :4] = rng.uniform(.08, .27, (N, 4))
            table = dict(whale=f"{name}{j}", start=2.*np.arange(N),
                         exchange=np.zeros(N, int), gaps=gaps, kind=np.full(N, "x"))
            block = dict(table=table, row=np.arange(N))
            for label in ("before", "after"):
                x = rng.normal(size=(N, 6))
                y = rng.uniform(-.3, .3, size=(N, 5))
                block[label] = (y, x)
            group[f"2015-03-{j+2:02}"] = block
    return first, second


def kernel(src, c, late):
    # Build cross-block weights independently by centering the two sides
    # of each 8 x 8 block. One distinct listener and exchange per block.
    assert np.array_equal(c.exchange, np.repeat(np.arange(8), N))
    transform = np.eye(N) - np.ones((N, N))/N
    k = np.zeros((late.sum(), (~late).sum()))
    for i in range(4):
        for j in range(4):
            if i == j:
                continue
            a, b = slice(i*N, (i+1)*N), slice(j*N, (j+1)*N)
            delta = c.gaps[late][a, None] - c.gaps[~late][None, b]
            raw = np.exp(-np.sum(delta**2, axis=2)/(2*src.SCALE**2))
            k[a, b] = transform @ raw @ transform / N
    return k


def upstream_statistic(src, first, second):
    # Exercise the original follow_up on synthetic inputs. Record its
    # unrotated scalar at the call to tail. Skip unrelated planted trials.
    captures = []
    status = {}
    tail = src.tail

    def gather(root, span, skip, second=False):
        status["record"] = (second and span == 10.)
        return inputs[int(second)]

    def record(real, null):
        if status["record"]:
            captures.append(real)
        return tail(real, null)

    inputs = first, second
    with patch.object(src, "gather", gather), patch.object(src, "tail", record), \
            redirect_stdout(StringIO()), warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Mean of empty slice", RuntimeWarning)
        warnings.filterwarnings("ignore", "invalid value encountered in scalar divide", RuntimeWarning)
        src.follow_up(None, draws=31, reps=0)
    assert len(captures) == 2
    return captures


def run(src, seed):
    first, second = generate(seed)
    union = {**first, **{day+" second": item for day, item in second.items()}}
    c = src.stack(union)
    early = src.stack(first)
    late = np.char.endswith(c.date, "second")
    k = kernel(src, c, late)

    def pattern():
        after, before = [src.steady(u[:, [2]], c).ravel() for u in src.both(union, c.whale)]
        only = src.steady(src.both(first, early.whale)[0][:, [2]], early).ravel()
        return k @ after[~late], k @ before[~late], k @ only, after[late], before[late]

    p, b, frozen, y, y0 = pattern()
    np.testing.assert_allclose(upstream_statistic(src, first, second), [y @ p, y0 @ b],
                               atol=1e-12, rtol=0)
    changes = []
    for j, example in enumerate(second.values()):
        a = slice(j*N, (j+1)*N)
        assert np.all(k[a, a] == 0)
        for i in range(N):
            z = example["after"][0]
            old = z[i, 2]
            z[i, 2] = old + .1
            q, before, clean, outcome, _ = pattern()
            if i == j == 0:
                np.testing.assert_allclose(upstream_statistic(src, first, second)[0],
                                           outcome @ q, atol=1e-12, rtol=0)
            z[i, 2] = old
            np.testing.assert_array_equal(b, before)
            np.testing.assert_array_equal(frozen, clean)
            delta = abs(p[a]-q[a])
            changes.append((delta.max(), delta[i]))
    np.testing.assert_array_equal(p, pattern()[0])
    # Power check in a block retained by the date and listener masks.
    first[next(iter(first))]["after"][0][0, 2] += .1
    check = pattern()
    assert np.max(abs(check[0][N:]-p[N:])) > EPS
    assert np.max(abs(check[2][N:]-frozen[N:])) > EPS
    return changes


if __name__ == "__main__":
    source = load(Path(sys.argv[1]))
    changes = np.array([d for seed in range(10) for d in run(source, seed)])
    print("trials", len(changes), "tolerance", EPS)
    for name, col in zip(("listener", "own-row"), changes.T):
        print(name, "changed", (col > EPS).sum(), "min median max", min(col), np.median(col), max(col))
    print("controls passed")
