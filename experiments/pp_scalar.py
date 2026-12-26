"""Scalar reference for the frozen partner-placebo neighbour forecasts."""

import math


def reference(train, tests, perm, width):
    """Return stable neighbour indices and own-phase-tilted probabilities."""
    if width not in (6, 8, 11):
        raise ValueError("width must be 6, 8, or 11")
    columns = list(range(6))
    if width == 8:
        columns += [9, 10]
    elif width == 11:
        columns += list(range(6, 11))

    vectors = []
    for i, row in enumerate(train):
        original = row.c.x
        donor = train[int(perm[i])].c.x if width == 11 else original
        vectors.append([donor[j] if 6 <= j < 9 else original[j] for j in columns])

    sd = []
    for j in range(width):
        vals = [v[j] for v in vectors]
        mean = sum(vals) / len(vals)
        sd.append(math.sqrt(sum((v - mean) ** 2 for v in vals) / len(vals))
                  if max(vals) != min(vals) else 1.0)

    kernels = []
    for source in range(32):
        values = [math.exp(-0.5 * (target - source) ** 2) for target in range(32)]
        total = sum(values)
        kernels.append([v / total for v in values])

    indices, probabilities = [], []
    for row in tests:
        query = [row.c.x[j] for j in columns]
        distances = [sum(((v[j] - query[j]) / sd[j]) ** 2 for j in range(width))
                     for v in vectors]
        nearest = sorted(range(len(train)), key=distances.__getitem__)[:40]
        density = [0.1 + sum(kernels[train[i].bin][j] for i in nearest)
                   for j in range(32)]
        weighted = [density[j] * 2 ** (0.5 * math.cos(
            2 * math.pi * ((j * 250000 + 375000 + row.c.b) / row.c.pb)))
                    for j in range(32)]
        total = sum(weighted)
        indices.append(nearest)
        probabilities.append([value / total for value in weighted])
    return indices, probabilities
