"""Exact nearest-opposite anchor optimization with a mixed-integer program."""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


def solve(t, d, labels, objective='anchors', max_edits=None, require_order=False, min_anchors=0):
    n = len(t)
    if len(d) != n or len(labels) != n or any(t[i] >= t[i + 1] for i in range(n - 1)):
        raise ValueError('inputs must have equal length and strictly increasing times')
    if objective not in ('anchors', 'disjoint', 'edits') or any(x not in ('A', 'B', 'conflict', 'third', 'unknown') for x in labels):
        raise ValueError('invalid objective or label')
    lo, hi, cost = [], [], []
    rows, lower, upper = [], [], []
    def var(l=0, h=1, c=0):
        k = len(lo); lo.append(l); hi.append(h); cost.append(c); return k
    def constraint(terms, l=-np.inf, h=np.inf):
        rows.append(terms); lower.append(l); upper.append(h)
    a, b = [], []
    for label in labels:
        a.append(var(int(label == 'A'), int(label in ('A', 'conflict'))))
        b.append(var(int(label == 'B'), int(label in ('B', 'conflict'))))
    for i in range(n):
        constraint({a[i]: 1, b[i]: 1}, h=1)
    edits = {v: 1 for i in range(n) if labels[i] == 'conflict' for v in (a[i], b[i])}
    if max_edits is not None:
        constraint(edits, h=max_edits)
    if objective == 'edits':
        for v in edits: cost[v] = 1
    # Every directed nearest-opposite choice is forced; ties go to the earlier time.
    directed = {}
    for source, targets in ((a, b), (b, a)):
        for i in range(n):
            candidates = sorted((j for j in range(n) if j != i and abs(t[i]-t[j]) <= 10), key=lambda j: (abs(t[i]-t[j]), t[j]))
            closer = []
            for j in candidates:
                y = var(); directed[(source[i], targets[j])] = y
                constraint({y: 1, source[i]: -1}, h=0)
                constraint({y: 1, targets[j]: -1}, h=0)
                terms = {y: 1, source[i]: -1, targets[j]: -1}
                for k in closer:
                    terms[targets[k]] = 1
                    constraint({y: 1, targets[k]: 1}, h=1)
                constraint(terms, l=-1)
                closer.append(j)
    pairs = {}
    for i in range(n):
        for j in range(n):
            if i == j or abs(t[i]-t[j]) > 10: continue
            y1, y2 = directed[(a[i], b[j])], directed[(b[j], a[i])]
            z = var(c=-1 if objective == 'anchors' else 0); pairs[(i, j)] = z
            constraint({z: 1, y1: -1}, l=0)
            constraint({z: 1, y2: -1}, l=0)
            constraint({z: 1, y1: -1, y2: -1}, h=0)
    constraint({z: 1 for z in pairs.values()}, l=min_anchors)
    if require_order:
        constraint({z: (1 if (d[i]-d[j])/2 > -0.0005 else -9) for (i,j), z in pairs.items()}, l=0)
    matching = []
    if objective == 'disjoint':
        incident = [[] for _ in range(n)]
        for (i, j), z in pairs.items():
            m = var(c=-1); matching.append(m)
            constraint({m: 1, z: -1}, h=0)
            incident[i].append(m); incident[j].append(m)
        for group in incident: constraint({v: 1 for v in group}, h=1)
    # scipy rejects a zero-variable problem; an inert fixed variable handles empty inputs.
    if not lo: var(0, 0)
    rr, cc, vv = [], [], []
    for r, terms in enumerate(rows):
        for col, val in terms.items(): rr.append(r); cc.append(col); vv.append(val)
    matrix = coo_matrix((np.asarray(vv, dtype=float), (np.asarray(rr, dtype=np.int32), np.asarray(cc, dtype=np.int32))), shape=(len(rows), len(lo))).tocsc()
    result = milp(np.array(cost, dtype=float), integrality=np.ones(len(lo)), bounds=Bounds(lo, hi), constraints=LinearConstraint(matrix, lower, upper), options={'time_limit': 45, 'mip_rel_gap': 0})
    if result.status == 2: return None
    if result.status != 0 or result.x is None or getattr(result, 'mip_gap', 0) not in (0, None):
        raise RuntimeError(f'MILP failed to prove optimality: {result.message}')
    x = result.x
    assignment = ''.join('A' if x[a[i]] > .5 else 'B' if x[b[i]] > .5 else 'X' for i in range(n) if labels[i] == 'conflict')
    active = sorted(pair for pair, z in pairs.items() if x[z] > .5)
    value = len(active) if objective == 'anchors' else (sum(x[v] > .5 for v in matching) if objective == 'disjoint' else sum(x[v] > .5 for v in edits))
    return int(value), assignment, active
