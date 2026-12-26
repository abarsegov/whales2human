def token(x, y):
    """Quantized cross-stream clock ratio and elapsed partner-clock phase."""
    if not y:
        return 0

    def period(s, fallback):
        gaps = [s[i] - s[i - 1]
                for i in range(max(1, len(s) - 7), len(s))
                if s[i] > s[i - 1]]
        if not gaps:
            return fallback
        gaps.sort()
        return gaps[len(gaps) // 2]

    a = period(x, 1)
    b = period(y, a)
    ratio = 0
    for p, q in ((1, 4), (1, 2), (4, 5), (5, 4), (2, 1), (4, 1)):
        ratio += a * q >= b * p
    age = -y[-1]
    phase = 0
    for p, q in ((1, 8), (1, 4), (1, 2), (3, 4), (1, 1),
                 (3, 2), (2, 1), (4, 1)):
        phase += age * q >= b * p
    return 1 + 9 * ratio + phase
