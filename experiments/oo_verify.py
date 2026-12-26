"""Independent recount of retained overlap indicators after role offsets."""


def recount(codas, offsets, screen=True):
    shifted = []
    for original, c in enumerate(codas):
        delta = offsets[c['voice']]
        shifted.append((float(c['s']) + delta, float(c['e']) + delta,
                        original, c['voice'], [float(t) + delta for t in c['clicks']]))
    shifted.sort(key=lambda c: (c[0], c[1]))  # Python's stable sort matches parent
    if not shifted:
        return []

    # Connected exchange components use the running maximum end, not just
    # the immediately preceding end.
    exchange = []
    group = -1
    furthest = float('-inf')
    for start, end, *_ in shifted:
        if start > furthest + 10.0:
            group += 1
        exchange.append(group)
        furthest = max(furthest, end)

    eligible = []
    for k in range(1, len(shifted)):
        a, b = shifted[k - 1], shifted[k]
        if exchange[k] != exchange[k - 1] or a[3] == b[3]:
            continue
        if not (a[0] < b[0] and b[0] - a[1] <= 3.0):
            continue
        if screen and min(abs(x - y) for x in a[4] for y in b[4]) < 0.001:
            continue
        eligible.append(k)

    out = []
    for position, k in enumerate(eligible):
        candidates = [j for j in eligible[:position]
                      if j <= k - 1 and exchange[j] == exchange[k]]
        if not candidates:
            continue
        j = candidates[-1]
        a, b = shifted[k - 1], shifted[k]
        history = [shifted[i] for i in range(k - 1)
                   if exchange[i] == exchange[k] and shifted[i][0] < a[0]]
        if sum(c[3] == b[3] for c in history) < 2 or not any(c[3] == a[3] for c in history):
            continue
        out.append((b[2], shifted[j][2], int(shifted[j][0] < shifted[j - 1][1]),
                    int(b[0] < a[1]), int(j == k - 1),
                    int(shifted[j - 1][3] == b[3])))
    return out
