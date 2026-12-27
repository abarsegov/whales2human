"""Independent half-open interval audit for slow-readout controls."""

import numpy as np


def _overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]


def controls(t, ahead, length, bouts, counts):
    """Return retained anchors, pre-isolation count, and their residual sums."""
    j = t // 500
    offset = t % 500

    def span(h):
        return ((h - 8) * 500, (h + ahead + 4) * 500)

    forbidden = [span(j)] + [(start, end + 3000) for start, end in bouts]
    candidates = []
    h = 12
    while h * 500 + offset <= length - 6000 and h + ahead + 4 <= len(counts):
        window = span(h)
        if all(not _overlap(window, item) for item in forbidden):
            candidates.append(h)
        h += 1

    def sums(index):
        return np.array([np.sum(counts[index - 4:index]),
                         np.sum(counts[index - 8:index - 4]),
                         np.sum(counts[index + ahead:index + ahead + 4])], dtype=float)

    values = {index: sums(index) for index in candidates}
    rows = []
    retained = []
    for anchor in candidates:
        peers = [other for other in candidates if not _overlap(span(anchor), span(other))]
        if not peers:
            continue

        retained.append(anchor)
        rows.append(values[anchor] - np.mean([values[other] for other in peers], axis=0))
    return retained, len(candidates), np.asarray(rows, dtype=float).reshape(-1, 3)


def fit(residuals):
    """Fit post on latest and early sums, and on latest alone, by case weight."""
    weighted = np.concatenate([np.asarray(case, dtype=float) / np.sqrt(len(case))
                               for case in residuals if len(case)], axis=0)
    x, y = weighted[:, :2], weighted[:, 2]
    both = np.linalg.lstsq(x, y, rcond=None)[0]
    latest = np.linalg.lstsq(x[:, :1], y, rcond=None)[0]
    return float(both[0]), float(both[1]), float(latest[0])


if __name__ == '__main__':
    assert not _overlap((0, 10), (10, 20))
    assert _overlap((0, 11), (10, 20))
    counts = np.arange(80, dtype=int)
    anchors, n, rows = controls(10000, 0, 40000, [(10000, 10500)], counts)
    assert n == 34 and anchors == list(range(35, 69))
    assert rows.shape == (34, 3)
    for i, h in enumerate(anchors):
        peers = [p for p in anchors if abs(p - h) >= 12]
        expected = 4 * (h - np.mean(peers))
        assert np.allclose(rows[i], [expected] * 3)
    empty, n, rows = controls(10000, 0, 19000, [(10000, 10500)], counts)
    assert empty == [] and n == 0 and rows.shape == (0, 3)
    cases = [np.array([[1., 0., 2.], [0., 1., 3.]]),
             np.array([[1., 1., 5.]])]
    a, b, c = fit(cases)
    assert np.allclose([a, b, c], [2., 3., 4.])
    print('sro_controls: smoke fixtures passed')
