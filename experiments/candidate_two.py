def context(history):
    if not history:
        return (0, 0, 0, 0, 0)
    a = history[-64:]
    gaps = [a[i][0] - a[i - 1][0] for i in range(1, len(a))]
    g = gaps[-1] if gaps else 0
    q = sorted(gaps[-31:])
    med = q[len(q) // 2] if q else 1
    med = max(1, med)
    if g * 4 < med:
        scale = 0
    elif g * 2 < med:
        scale = 1
    elif g <= med * 2:
        scale = 2
    elif g <= med * 4:
        scale = 3
    else:
        scale = 4
    h = gaps[-16:]
    if len(h) > 2:
        left = sorted(h[: len(h) // 2])[len(h[: len(h) // 2]) // 2]
        right = sorted(h[len(h) // 2 :])[len(h[len(h) // 2 :]) // 2]
        drift = 0 if right * 4 < left * 3 else 2 if right * 4 > left * 5 else 1
    else:
        drift = 1
    bit = int(a[-1][1]) & 1
    run = 1
    while run < len(a) and (int(a[-run - 1][1]) & 1) == bit:
        run += 1
    run = min(run, 4)
    ones = sum(int(x[1]) & 1 for x in a[-16:])
    balance = 0 if ones < 4 else 2 if ones > 12 else 1
    zero = sum(x == 0 for x in gaps[-16:])
    overlap = 0 if not zero else 1 if zero < 3 else 2
    return (scale, drift, bit * 4 + run - 1, balance, overlap)
