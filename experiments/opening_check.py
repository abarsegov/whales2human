"""Selection of overlapping coda pairs and a simple slip regression."""
from collections import defaultdict
from math import fsum, isfinite, log, nan


def pairs(codas):
    """Return selected (A, B) indices, early-onset subset, and centered slips."""
    groups = defaultdict(list)
    for i, c in enumerate(codas):
        if len(c['t']) >= 2:
            groups[(c['tag'], c['side'], c['label'], len(c['t']))].append(i)
    slip = {}
    for indices in groups.values():
        if len(indices) < 5:
            continue
        values = {i: log(codas[i]['t'][1] - codas[i]['t'][0]) for i in indices}
        for i in indices:
            centered = values[i] - fsum(values[j] for j in indices if j != i) / (len(indices) - 1)
            slip[i] = max(-0.3, min(0.3, centered))
    recordings = defaultdict(list)
    for i in slip:
        c = codas[i]
        recordings[(c['tag'], c['rec'], c['label'], len(c['t']))].append(i)
    edges, early = set(), set()
    for indices in recordings.values():
        for b in indices:
            cb = codas[b]
            candidates = []
            for a in indices:
                ca = codas[a]
                if a == b or not (ca['t'][0] < cb['t'][0] < ca['t'][-1]):
                    continue
                if ca['side'] == cb['side'] and ca['side'] not in ('?', ''):
                    continue
                if any(abs(x - y) <= .003 for x in ca['t'] for y in cb['t']):
                    continue
                candidates.append(a)
            if not candidates:
                continue
            a = min(candidates, key=lambda i: (-codas[i]['t'][0], i))
            delays = [y - x for x, y in zip(codas[a]['t'], cb['t'])]
            if max(delays) - min(delays) < .002:
                continue
            if not any(c != a and c != b and codas[c]['side'] == codas[a]['side']
                       and abs(codas[c]['t'][0] - codas[a]['t'][0]) < 60 for c in indices):
                continue
            edges.add((a, b))
            if cb['t'][0] < codas[a]['t'][1]:
                early.add((a, b))
    return edges, early, slip


def slope(edges, slip):
    """OLS slope with intercept, predicting B's slip from A's slip."""
    points = [(slip[a], slip[b]) for a, b in edges]
    if len(points) < 2 or any(not isfinite(x) or not isfinite(y) for x, y in points):
        return nan
    mx = fsum(x for x, _ in points) / len(points)
    my = fsum(y for _, y in points) / len(points)
    denom = fsum((x - mx) ** 2 for x, _ in points)
    if denom == 0:
        return nan
    return fsum((x - mx) * (y - my) for x, y in points) / denom


def selfcheck():
    def c(side, t, rec='r'):
        return dict(tag='t', rec=rec, side=side, label='x', t=t)
    # Support codas are in other recordings except the required third A-side coda.
    data = [c('L', [0, 1, 2]), c('R', [.5, 1.52, 2.54]),
            c('L', [-2, -1, 0], 'r')]
    for side in ('L', 'R'):
        data += [c(side, [10 * k, 10 * k + 1, 10 * k + 2], 's' + str(k)) for k in range(4)]
    edges, early, slips = pairs(data)
    assert (0, 1) in edges and (0, 1) in early and len(slips) == len(data)
    echo = list(data)
    echo[1] = c('R', [.5, 1.5, 2.5])
    assert (0, 1) not in pairs(echo)[0]
    overlap = list(data)
    overlap[1] = c('R', [.5, 1.001, 2.54])
    assert (0, 1) not in pairs(overlap)[0]
    # Latest A is echo-like, so reject without falling back to earlier A.
    alternative = list(data)
    alternative.insert(1, c('L', [.2, 1.22, 2.24]))
    alternative[2] = c('R', [.5, 1.52, 2.54])
    assert not any(b == 2 for _, b in pairs(alternative)[0])
    # Latest R candidate has no same-side alternate in this recording; the
    # earlier L candidate does. Unknown B permits both, with no fallback.
    no_alt = [c('L', [0, 1, 2]), c('R', [.2, 1.2, 2.2]),
              c('?', [.5, 1.53, 2.56]), c('L', [-2, -1, 0])]
    for side in ('L', 'R', '?'):
        no_alt += [c(side, [10*k, 10*k+1, 10*k+2], 'support'+side+str(k)) for k in range(5)]
    assert not any(b == 2 for _, b in pairs(no_alt)[0])
    # Removing the latest candidate makes the earlier one selectable.
    without_latest = no_alt[:1] + no_alt[2:]
    assert (0, 1) in pairs(without_latest)[0]
    assert abs(slope({(0, 1), (2, 3)}, {0: 0., 1: 1., 2: 1., 3: 3.}) - 2.) < 1e-12
    assert slope({(0, 1)}, {0: 0., 1: 1.}) != slope({(0, 1)}, {0: 0., 1: 1.})


if __name__ == '__main__':
    selfcheck()
    print('selfcheck passed')
