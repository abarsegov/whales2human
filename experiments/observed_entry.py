"""Coverage of T-3506 flank measurements on a second recorder. Python 3.10+."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from itertools import accumulate
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import runpy
import sys

LINKS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
SCORED = 'daf28808f05d133e1ae10d3ef29d87005a9e59dd778c12701b48cf797393dc63'
PARENT = "de63a915ffe15740d9e1ecbe9674d7e526c581ece05f6490a360eb11e25f5a7a"


def read_parent(filename):
    src = Path(filename).read_text(encoding="utf-8").strip().encode()
    if sha256(src).hexdigest() != PARENT:
        raise ValueError("expected the T-3506 revision named in observed-entry-plan.md")
    return runpy.run_path(filename)


def cases(api, csv_path):
    calls = api['tags'](csv_path)
    choices, quiet, _ = api['split'](calls)
    out = sorted((b.row, a.row, k) for b, k, a in choices
                 if api['change'](b, k, quiet) is not None)
    digest = sha256(''.join(f'{b},{a},{k}\n' for b, a, k in out).encode()).hexdigest()
    assert len(out) == len(set(out)) == 78 and digest == SCORED
    return out, calls


def links(csv_path, link_path):
    with open(csv_path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert sha256(Path(link_path).read_bytes().replace(b'\r\n', b'\n')).hexdigest() == LINKS
    graph = defaultdict(lambda: defaultdict(list))
    edges = set()
    with open(link_path, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['table'] != 'S19A':
                continue
            l, h = int(r['line'])-2, int(r['other_line'])-2
            assert 0 <= l < len(rows) and 0 <= h < len(rows)
            assert rows[l]['Tag'] == r['tag'] and rows[h]['Tag'] == r['other_tag']
            assert rows[l]['Tag'] != rows[h]['Tag']
            assert (l, h) not in edges and (h, l) not in edges
            edges.add((l, h))
            part = bool(int(r['part']))
            graph[l][r['other_tag']].append((h, part))
            graph[h][r['tag']].append((l, part))
    assert len(edges) == 461
    return graph


def candidates(keys, graph):
    coverage = Counter()
    paths = defaultdict(list)
    for key in keys:
        b, a, _ = key
        bg, ag = graph[b], graph[a]
        coverage['both' if bg and ag else 'B' if bg else 'A' if ag else 'neither'] += 1
        for tag in sorted(bg.keys() & ag.keys()):
            for c, cp in bg[tag]:
                for d, dp in ag[tag]:
                    if c != d:
                        paths[key].append((tag, c, d, cp or dp))
    print('OE-01 original', len(keys), 'links 461')
    print('B-only A-only neither both', *(coverage[k] for k in ('B', 'A', 'neither', 'both')))
    print('distinct same-recorder events', len(paths), 'routes', sum(map(len, paths.values())))
    return paths


def measurements(file):
    # Use decimal intervals as printed. Never transfer another tag's clock.
    out = {}
    with open(file, encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f)):
            n = int(float(r['nClicks']))
            if 2 <= n <= 41:
                gaps = [D(r[f'ICI{j}'] or '0') for j in range(1, n)]
                if min(gaps) > D('.001'):
                    times = tuple(accumulate(gaps, initial=D(r['TsTo'])))
                    out[i] = (gaps, times)
    return out


def agree(x, y, positions, tol):
    return len(x) == len(y) and all(j < len(x) and abs(x[j]-y[j]) <= tol for j in positions)


def centered(t, u, v, margin):
    return u < t < v and min(t-u, v-t) >= margin


def detail(call, graph, paths, measures, valid, tol, margin):
    hits = defaultdict(set)
    for key, routes in paths.items():
        b, a, k = key
        assert call[b].group == call[a].group
        src = call[b].group
        for tag, c, d, part in routes:
            if part or c not in call or d not in call:
                continue
            if any(len(graph[i][j]) != 1 for i, j in ((b, tag), (a, tag), (c, src), (d, src))):
                continue
            assert call[c].group == call[d].group == tag != src
            hits['full'].add(key)
            x, y = measures[b][0], measures[c][0]
            if len(x) != len(y):
                continue
            hits['equal-B'].add(key)
            flank = agree(x, y, [k-1, k+1], tol)
            if flank:
                hits['flanks'].add(key)
            if not flank or not agree(x, y, [k], tol):
                continue
            hits['three-B'].add(key)
            if not agree(measures[a][0], measures[d][0], [0, 1], tol):
                continue
            hits['both-patterns'].add(key)
            t, clock = measures[d][1][0], measures[c][1]
            if centered(t, clock[k], clock[k+1], D(0)):
                hits['inside'].add(key)
            if not centered(t, clock[k], clock[k+1], margin):
                continue
            hits['position'].add(key)
            if (c, d, k) in valid:
                hits['parent'].add(key)
    steps = 'full equal-B flanks three-B both-patterns inside position parent'.split()
    prev = set(paths)
    for s in steps:
        assert hits[s] <= prev
        prev = hits[s]
    print(' '.join(f'{s}={len(hits[s])}' for s in steps))
    return hits


def components(graph):
    root, mixed = {}, set()
    for i in sorted(graph):
        if i in root:
            continue
        todo = [i]
        while todo:
            j = todo.pop()
            if j in root:
                assert root[j] == i
                continue
            root[j] = i
            for peers in graph[j].values():
                for endpoint, part in peers:
                    todo.append(endpoint)
                    if part:
                        mixed.add(i)
    return root, mixed


def describe(label, cases, calls, root, mixed):
    units = {(root[b], root[a]) for b, a, k in cases}
    dates = Counter(calls[b].day for b, a, k in cases)
    flag = sum(x in mixed or y in mixed for x, y in units)
    print(label, 'events', len(cases), 'ordered-pairs', len(units), 'part-components', flag,
          'dates', len(dates), *[f'{d}={v}' for d, v in sorted(dates.items())])


def test():
    x = [D('.1')]*3
    for e in (D('.002'), D('.005')):
        assert agree(x, [x[0]+e, *x[1:]], range(3), e)
        assert not agree(x, [x[0]+e+D('.000001'), *x[1:]], range(3), e)
        assert not agree(x, x[:2], range(2), e)
    assert not agree(x[:1], x[:1], [0, 1], D('.002'))
    assert centered(D('.02'), D('0'), D('.1'), D('.02'))
    assert not centered(D('.019999'), D('0'), D('.1'), D('.02'))
    assert not centered(D('0'), D('0'), D('.1'), D('0'))
    assert centered(D('.000001'), D('0'), D('.1'), D('0'))
    print('synthetic cutoffs pass')


if __name__ == '__main__':
    api = read_parent(sys.argv[1])
    keys, calls = cases(api, sys.argv[2])
    graph = links(sys.argv[2], sys.argv[3])
    paths = candidates(keys, graph)
    stage = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    if stage >= 2:
        call = {c.row: c for c in calls}
        measured = measurements(sys.argv[2])
        assert set(call) == set(measured)
        # Lift only B's focal status. A, B, the other labels and all
        # arrival times remain the original ones on the second recorder.
        pool = [replace(c, focal=True) for c in calls]
        valid = {(b.row, a.row, k) for b, k, a in api['split'](pool)[0]}
        root, mixed = components(graph)
        print('OE-02 2 ms, edge >=20 ms')
        nominal = detail(call, graph, paths, measured, valid, D('.002'), D('.020'))
        describe('position', nominal['position'], call, root, mixed)
        describe('parent', nominal['parent'], call, root, mixed)
    if stage >= 3:
        print('OE-03 5 ms, strictly inside, parent column still uses original guards')
        relaxed = detail(call, graph, paths, measured, valid, D('.005'), D(0))
        assert all(nominal[s] <= relaxed[s] for s in nominal)
        describe('relaxed', relaxed['position'], call, root, mixed)
        describe('ceiling', set(paths), call, root, mixed)
        test()
