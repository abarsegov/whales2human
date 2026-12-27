"""Independent S66 edge-event Gram audit.

The implementation deliberately has no project or data dependencies.  Its CLI
also checks the groupwise null matrix against exhaustive permutations on n=10.
"""

from __future__ import annotations

import itertools
import math
import sys
from typing import Iterable

import numpy as np


def _validate_inputs(G: np.ndarray, labels: np.ndarray) -> bool:
    if G.ndim != 2 or G.shape[0] != G.shape[1]:
        return False
    n = G.shape[0]
    if labels.ndim != 1 or labels.size != n or n < 10:
        return False
    if not np.all(np.isfinite(G)) or not np.all(np.isfinite(labels)):
        return False
    if not np.allclose(G, G.T, rtol=0.0, atol=1e-10):
        return False
    if not np.all(np.isin(labels, (-1, 1))):
        return False
    return True


def _centering_matrix(labels: np.ndarray) -> np.ndarray:
    """Block centering matrix, one mean removed independently per sign."""
    n = labels.size
    M = np.zeros((n, n), dtype=float)
    for sign in (-1, 1):
        idx = np.flatnonzero(labels == sign)
        M[np.ix_(idx, idx)] = np.eye(idx.size) - np.ones((idx.size, idx.size)) / idx.size
    return M


def _edge_events(labels: np.ndarray) -> np.ndarray:
    """Mark an index when an existing (non-wrapping) neighbor differs."""
    n = labels.size
    edge = np.zeros(n, dtype=bool)
    if n > 1:
        change = labels[1:] != labels[:-1]
        edge[:-1] |= change
        edge[1:] |= change
    return edge.astype(float)


def _null_matrix(q: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """E[qq'] under independent uniform permutations within each sign group."""
    E = np.zeros((q.size, q.size), dtype=float)
    for sign in (-1, 1):
        idx = np.flatnonzero(labels == sign)
        if idx.size < 2:
            continue
        energy = float(np.dot(q[idx], q[idx]))
        # A uniformly permuted vector has equal diagonal second moments and,
        # because it is centered, equal negative off-diagonal second moments.
        diag = energy / idx.size
        off = -energy / (idx.size * (idx.size - 1))
        block = np.full((idx.size, idx.size), off, dtype=float)
        np.fill_diagonal(block, diag)
        E[np.ix_(idx, idx)] = block
    return E


def check_edge(G: np.ndarray, labels: np.ndarray) -> tuple[bool, float]:
    """Return (valid, normalized excess edge energy) for one Gram matrix."""
    G = np.asarray(G, dtype=float)
    labels = np.asarray(labels)
    if not _validate_inputs(G, labels):
        return False, 0.0

    edge = _edge_events(labels)
    n = labels.size
    for sign in (-1, 1):
        idx = np.flatnonzero(labels == sign)
        if idx.size < 2 or int(edge[idx].sum()) < 2:
            return False, 0.0
        if int((1 - edge[idx]).sum()) < 2:
            return False, 0.0
        if 4 * idx.size < n:
            return False, 0.0

    M = _centering_matrix(labels)
    A = M @ G @ M
    q = M @ (labels.astype(float) * edge)
    qnorm = float(np.linalg.norm(q))
    fnorm = float(np.linalg.norm(A, ord="fro"))
    if fnorm <= 1e-10 or qnorm <= 1e-15:
        return False, 0.0
    q /= qnorm
    E = _null_matrix(q, labels)
    expected = float(np.sum(A * E))
    observed = float(q @ A @ q)
    return True, (observed - expected) / fnorm


def _exhaustive_expected(q: np.ndarray, labels: np.ndarray, A: np.ndarray) -> float:
    """Exhaustively average p'Ap over all within-group permutations (n=10)."""
    groups = [np.flatnonzero(labels == sign) for sign in (-1, 1)]
    total = 0.0
    count = 0
    for p0 in itertools.permutations(groups[0]):
        for p1 in itertools.permutations(groups[1]):
            qp = np.empty_like(q)
            # Each output position receives one of the group's q entries.
            for idx, perm in zip(groups, (p0, p1)):
                qp[idx] = q[np.asarray(perm)]
            total += float(qp @ A @ qp)
            count += 1
    return total / count


def _run_tests() -> None:
    rng = np.random.default_rng(6606)
    n = 10
    labels = np.array([-1, -1, -1, 1, 1, 1, -1, -1, 1, 1])
    X = rng.normal(size=(n, 4))
    G = X @ X.T
    M = _centering_matrix(labels)
    A = M @ G @ M
    edge = _edge_events(labels)
    q = M @ (labels.astype(float) * edge)
    q /= np.linalg.norm(q)
    E = _null_matrix(q, labels)
    exact_matrix = float(np.sum(A * E))
    exhaustive = _exhaustive_expected(q, labels, A)
    assert math.isclose(exact_matrix, exhaustive, rel_tol=1e-11, abs_tol=1e-11)

    valid, score = check_edge(G, labels)
    assert valid and np.isfinite(score)
    swapped, swapped_score = check_edge(G, -labels)
    assert swapped and math.isclose(score, swapped_score, rel_tol=1e-11, abs_tol=1e-11)

    # A wrap-only change must not create events at the two ends.
    no_wrap = _edge_events(np.array([1, 1, 1, 1, 1, 1, 1, 1, 1, -1]))
    assert not no_wrap[0] and no_wrap[-1]

    neutral_valid, neutral_score = check_edge(np.eye(n), labels)
    assert neutral_valid and abs(neutral_score) < 1e-12
    bad = labels.copy()
    bad[1] = 0
    assert check_edge(G, bad) == (False, 0.0)
    short = np.ones(9, dtype=int)
    assert check_edge(np.eye(9), short) == (False, 0.0)
    print("S66 checks passed: exhaustive null, sign exchange, nonwrapping, invalid, neutral geometry")


if __name__ == "__main__":
    _run_tests()
