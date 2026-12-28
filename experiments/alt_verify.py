"""Small independent verifier for paired all/half/other detections."""
from itertools import product
from math import isclose


def paired(blocks):
    if not isinstance(blocks, list) or not blocks or any(not isinstance(b, list) or not b for b in blocks):
        raise ValueError("blocks must be nonempty lists of nonempty source blocks")
    n = len(blocks[0])
    if any(len(b) != n for b in blocks):
        raise ValueError("source blocks must have equal lengths")
    counts = []
    for block in blocks:
        d0 = d1 = diff = 0
        for row in block:
            if not isinstance(row, tuple) or len(row) != 3 or any(type(x) is not int or x not in (0, 1) for x in row):
                raise ValueError("cells must be plain int triples of binary detections")
            a, h, o = row
            d0 += a - h
            d1 += a - o
            diff += h != o
        counts.append((d0, d1, diff))
    total = len(blocks) * n
    mean = sum(x + y for x, y, _ in counts) / (2 * total)
    # Fixed chooses one half per source; oracle chooses per cell.
    fixed = sum(min(x, y) for x, y, _ in counts) / total
    oracle = sum((x + y - z) // 2 for x, y, z in counts) / total
    differing = sum(z for _, _, z in counts) / total
    if not (isclose(oracle, mean - .5 * differing, abs_tol=1.e-12) and oracle <= fixed <= mean):
        raise AssertionError("paired metric identities failed")
    return mean, fixed, oracle, differing


def _audit():
    cells = list(product((0, 1), repeat=3))
    # All two-source, two-level inputs, with independent binary choices.
    for rows in product(cells, repeat=4):
        got = paired([list(rows[:2]), list(rows[2:])])
        baseline = sum(r[0] for r in rows)
        fixed = (baseline-max(sum(r[p[j//2]] for j,r in enumerate(rows))
                              for p in product((1,2),repeat=2)))/4
        oracle = (baseline-max(sum(r[m] for r,m in zip(rows,mask))
                               for mask in product((1,2),repeat=4)))/4
        assert isclose(got[1], fixed) and isclose(got[2], oracle)
    crossed = paired([[(0, 0, 1), (1, 0, 1)]])
    aligned = paired([[(0, 0, 1), (1, 1, 0)]])
    assert aligned[1] > crossed[1] and aligned[2] < aligned[1]
    assert paired([[(0, 0, 1)]])[2] == -1 and paired([[(0, 0, 1)]])[3] == 1
    try:
        paired([[(1, 2, 0)]])
    except ValueError:
        pass
    else:
        raise AssertionError("invalid binary input accepted")
    print("alt_verify: exhaustive 8^4 audit and negative-oracle checks passed")


if __name__ == "__main__":
    _audit()
