"""Independent NumPy audit implementation for synthetic study S68."""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np


def search_check(P: np.ndarray) -> Tuple[List[int], float, int, int]:
    """Search deterministic centered indicator candidates in a projection P."""
    P = np.asarray(P, dtype=float)
    if P.ndim != 2 or P.shape[0] != P.shape[1] or P.shape[0] < 10:
        raise ValueError("P must be a square matrix with n >= 10")
    n = P.shape[0]
    if not np.allclose(P, P.T) or not np.allclose(P @ P, P):
        raise ValueError("P must be a symmetric orthogonal projection")

    edge = math.ceil(n / 4)
    ks = np.arange(edge, n - edge + 1, dtype=int)
    directions = P.copy()  # columns are the n simultaneous step-1 directions
    best_key = None
    best_raw = None
    best_labels = None
    best_step = None
    best_anchor = None

    for step in range(1, 13):
        order = np.argsort(-directions, axis=0, kind="stable")
        candidates = []
        for k in ks:
            # Explicit normalized indicators, one row per anchor.
            ranks = np.empty_like(order)
            np.put_along_axis(ranks, order, np.arange(n)[:, None], axis=0)
            indicators = (ranks < k).T.astype(float)
            q = (indicators - (k / n)) / math.sqrt(k * (n - k) / n)
            candidates.append(q)
        q_by_k = np.stack(candidates, axis=0)
        dots = np.einsum("kad,da->ka", q_by_k, directions)
        rounded_dots = np.round(dots, 10)
        chosen_k_index = np.argmax(rounded_dots, axis=0)
        anchors = np.arange(n)
        q_selected = q_by_k[chosen_k_index, anchors, :]
        scores = np.einsum("ai,ij,aj->a", q_selected, P, q_selected)

        for anchor in anchors:
            raw = float(scores[anchor])
            key = (float(np.round(raw, 10)), -step, -int(anchor))
            if best_key is None or key > best_key:
                chosen_k = int(ks[chosen_k_index[anchor]])
                labels = np.full(n, -1, dtype=int)
                labels[order[:chosen_k, anchor]] = 1
                best_key = key
                best_raw = raw
                best_labels = labels.tolist()
                best_step = step
                best_anchor = int(anchor)

        directions = P @ q_selected.T

    return best_labels, best_raw, best_step, best_anchor


def _reference(P: np.ndarray) -> Tuple[List[int], float, int, int]:
    """Scalar exhaustive reference used only by the local self-test."""
    n = P.shape[0]
    edge = math.ceil(n / 4)
    ks = range(edge, n - edge + 1)
    directions = P.copy()
    winner = None
    for step in range(1, 13):
        next_directions = np.empty_like(directions)
        for anchor in range(n):
            direction = directions[:, anchor]
            order = sorted(range(n), key=lambda i: -direction[i])
            selected = None
            for k in ks:
                q = np.full(n, -k / n, dtype=float)
                q[order[:k]] += 1.0
                q /= math.sqrt(k * (n - k) / n)
                dot = float(np.round(np.dot(q, direction), 10))
                key = (dot, -k)
                if selected is None or key > selected[0]:
                    selected = (key, k, q)
            _, k, q = selected
            score = float(q @ P @ q)
            candidate_key = (float(np.round(score, 10)), -step, -anchor)
            if winner is None or candidate_key > winner[0]:
                labels = [-1] * n
                for i in order[:k]:
                    labels[i] = 1
                winner = (candidate_key, labels, score, step, anchor)
            next_directions[:, anchor] = P @ q
        directions = next_directions
    _, labels, score, step, anchor = winner
    return labels, score, step, anchor


def _random_projection(rng: np.random.Generator, n: int, rank: int) -> np.ndarray:
    basis = rng.normal(size=(n, rank))
    basis -= basis.mean(axis=0, keepdims=True)
    basis, _ = np.linalg.qr(basis)
    return basis @ basis.T


if __name__ == "__main__":
    rng = np.random.default_rng(6801)
    for n, rank in ((10, 1), (11, 3), (12, 5)):
        P = _random_projection(rng, n, rank)
        got = search_check(P)
        want = _reference(P)
        assert got[0] == want[0]
        assert got[2:] == want[2:]
        assert np.isclose(got[1], want[1], rtol=0.0, atol=1e-14)

    # A centered binary rank-one projection exercises ties and the label path.
    x = np.r_[np.ones(5), -np.ones(5)]
    P = np.outer(x, x) / np.dot(x, x)
    got = search_check(P)
    want = _reference(P)
    assert got[0] == want[0] and got[2:] == want[2:]
    assert np.isclose(got[1], want[1], rtol=0.0, atol=1e-14)
    assert set(got[0]) == {-1, 1}
    print("s68 search_check self-test: OK")
