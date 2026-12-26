from collections import Counter
from functools import lru_cache
from itertools import product


def tables(max_len):
    if not isinstance(max_len, int) or max_len < 1:
        raise ValueError('max_len must be positive')

    @lru_cache(maxsize=384)
    def build(L, k, a):
        base = L + 1
        width = L + 1
        unit_m = width
        unit_t = width * base
        unit_b = width * base * base
        # First sign is fixed positive. For a=0 it belongs to the first block.
        states = [1, 0]
        remaining_prefix = max(a - 1, 0)
        for _ in range(remaining_prefix):
            states = [states[0] + (states[1] << unit_t),
                      (states[0] << (unit_m + unit_t)) + (states[1] << unit_m)]
        n = (L - a) // k
        tail = (L - a) % k
        for block in range(n):
            next_states = [0, 0]
            if a == 0 and block == 0:
                # Fixed first positive sign, with no preceding transition.
                for rest in product((0, 1), repeat=k - 1):
                    seq = (0,) + rest
                    m = sum(seq)
                    t = sum(x != y for x, y in zip(seq, seq[1:]))
                    shift = m * unit_m + t * unit_t + (m % 2) * unit_b
                    next_states[seq[-1]] += 1 << shift
            else:
                for start in (0, 1):
                    shifts = Counter()
                    for seq in product((0, 1), repeat=k):
                        m = sum(seq)
                        t = (start != seq[0]) + sum(x != y for x, y in zip(seq, seq[1:]))
                        shifts[(seq[-1], m * unit_m + t * unit_t + (m % 2) * unit_b)] += 1
                    for (end, shift), multiplicity in shifts.items():
                        next_states[end] += (states[start] << shift) * multiplicity
            states = next_states
        for _ in range(tail):
            states = [states[0] + (states[1] << unit_t),
                      (states[0] << (unit_m + unit_t)) + (states[1] << unit_m)]
        return states[0] + states[1], base, width, n

    def counter(L, M, T, k, a, e):
        if not (1 <= L <= max_len and k in (2, 3, 4) and 0 <= a < k
                and 0 <= M <= L and 0 <= T < L):
            raise ValueError('invalid parameters')
        n = (L - a) // k
        if n < 6 or not 0 <= e <= n // 2:
            raise ValueError('invalid block count or threshold')
        poly, base, width, n = build(L, k, a)
        mask = (1 << width) - 1
        pos = width * (M + base * T)
        stride = width * base * base
        counts = [(poly >> (pos + b * stride)) & mask for b in range(n + 1)]
        return sum(c for b, c in enumerate(counts) if min(b, n - b) <= e), sum(counts)

    return counter

