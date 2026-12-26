from collections import Counter, OrderedDict
from itertools import product


def tables(max_len):
    if not isinstance(max_len, int) or max_len < 1:
        raise ValueError('max_len must be positive')
    cache = OrderedDict()
    cache_bytes = 0
    limit = 384 * 1024 * 1024
    kernels = {}

    def build(L, k, a):
        nonlocal cache_bytes
        key = (L, k, a)
        if key in cache:
            cache.move_to_end(key)
            return cache[key]
        base = L + 1
        size = (L + 8) // 8
        width = size * 8
        um, ut, ub = width, width * base, width * base * base
        states = [1, 0]
        for _ in range(max(a - 1, 0)):
            states = [states[0] + (states[1] << ut),
                      (states[0] << (um + ut)) + (states[1] << um)]
        n, tail = divmod(L - a, k)
        if k not in kernels:
            kk = []
            for start in (0, 1):
                counts = Counter()
                for seq in product((0, 1), repeat=k):
                    m = sum(seq)
                    t = (start != seq[0]) + sum(x != y for x, y in zip(seq, seq[1:]))
                    counts[(seq[-1], m, t)] += 1
                kk.append(counts)
            kernels[k] = kk
        for block in range(n):
            nxt = [0, 0]
            if a == 0 and block == 0:
                for rest in product((0, 1), repeat=k-1):
                    seq = (0,) + rest
                    m = sum(seq)
                    t = sum(x != y for x, y in zip(seq, seq[1:]))
                    nxt[seq[-1]] += 1 << (m*um + t*ut + (m%2)*ub)
            else:
                for start in (0, 1):
                    for (end, m, t), multiplicity in kernels[k][start].items():
                        nxt[end] += (states[start] << (m*um + t*ut + (m%2)*ub)) * multiplicity
            states = nxt
        for _ in range(tail):
            states = [states[0] + (states[1] << ut),
                      (states[0] << (um + ut)) + (states[1] << um)]
        poly = states[0] + states[1]
        raw = poly.to_bytes((poly.bit_length()+7)//8, 'little')
        result = (raw, base, size, n)
        while cache and cache_bytes + len(raw) > limit:
            _, old = cache.popitem(last=False)
            cache_bytes -= len(old[0])
        if len(raw) <= limit:
            cache[key] = result
            cache_bytes += len(raw)
        return result

    def counter(L, M, T, k, a, e):
        if not (1 <= L <= max_len and k in (2, 3, 4) and 0 <= a < k
                and 0 <= M <= L and 0 <= T < L):
            raise ValueError('invalid parameters')
        n = (L-a)//k
        if n < 6 or not 0 <= e <= n//2:
            raise ValueError('invalid block count or threshold')
        raw, base, size, n = build(L, k, a)
        pos = size * (M + base*T)
        stride = size * base * base
        counts = [int.from_bytes(raw[pos+b*stride:pos+b*stride+size], 'little')
                  for b in range(n+1)]
        return sum(c for b,c in enumerate(counts) if min(b,n-b) <= e), sum(counts)
    return counter
