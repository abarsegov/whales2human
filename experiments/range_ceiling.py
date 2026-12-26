"""Finite-panel bounds for T-3669. Input directory contains the two parent CSVs."""
import csv
import hashlib
import itertools
import sys
from decimal import Decimal as D
from pathlib import Path

DIGEST = {
    'candidates': '1af70489d7c16de43f01f6680d107c6cf67675bab6742fbf19e999e0dccab145',
    'decisions': '4e649631a3caef2bd6d98ceb7bd94eb01ce9c0456c3acf902e10d3b59ad9c5ea',
}


def read(folder, which):
    path = folder / ('id-range' + which + '.csv')
    text = path.read_text(encoding='utf-8-sig').strip()
    assert hashlib.sha256(text.encode()).hexdigest() == DIGEST[which]
    return list(csv.DictReader(text.splitlines()))


def panel(folder):
    rows = read(folder, 'candidates')
    data = []
    for d in read(folder, 'decisions'):
        if d['method'] != 'both' or d['reference'] == '':
            continue
        mic, seq, ref = d['mic'], d['sequence'], d['reference']
        assert int(d['eligible']) == 1
        choices = {}
        for r in rows:
            if (r['mic'], r['sequence']) != (mic, seq) or int(r['support']) < 2:
                continue
            assert r['track'] not in choices
            point = D(r['both']), -int(r['support']), D(r['surface'])
            assert all(v.is_finite() and v >= 0 for v in point[::2])
            choices[r['track']] = point
        assert len(choices) == int(d['candidates']) and len(choices) > 1
        for removed, key in [(False, 'pick'), (True, 'absent_pick')]:
            passed = [k for k, p in choices.items()
                      if p[0] <= D('.20') and (not removed or k != ref)]
            assert (passed[0] if len(passed) == 1 else '') == d[key]
        reference = choices.pop(ref)
        data.append((mic, ref, [reference, *choices.values()]))
    assert len(data) == 10 and len({(m, r) for m, r, _ in data}) == 6
    print('sequences / pairs / supported candidates', len(data), 6, sum(len(c) for _, _, c in data))
    return data


def counts(groups, accepted):
    correct = wrong = substitutes = vulnerable = 0
    for ids in groups:
        hit = ids[0] in accepted
        rivals = sum(i in accepted for i in ids[1:])
        correct += hit and not rivals
        wrong += not hit and rivals == 1
        substitutes += rivals == 1
        vulnerable += rivals > 0
    return correct, wrong, substitutes, vulnerable


def catalogue(data):
    points, groups = [], []
    for _, _, values in data:
        groups.append(list(range(len(points), len(points) + len(values))))
        points.extend(values)
    return points, groups


def scalar(data):
    points, groups = catalogue(data)

    def evaluate(t):
        return counts(groups, {i for i, p in enumerate(points) if p[0] <= t})

    original = evaluate(D('.2'))
    print('20% correct / wrong / unique substitutes / vulnerable', *original)
    assert original == (5, 0, 3, 5)
    tests = [evaluate(t) for t in sorted({p[0] for p in points} | {D(0)})]
    assert all(p[0] > 0 for p in points)
    print('nonnegative threshold regimes', len(tests))
    print('max correct with no wrong or unique substitute', max(c for c, w, s, v in tests if not w+s))
    print('max correct with no surviving rival', max(c for c, w, s, v in tests if not v))
    print('min unique substitutes with >=half correct and no wrong',
          min(s for c, w, s, v in tests if 2*c >= len(data) and not w))


def monotone(data, dims):
    """Enumerate minimal sets for all reference subsets, then repair any wrong singleton."""
    points, groups = catalogue(data)
    refs = [g[0] for g in groups]
    rivals = [i for g in groups for i in g[1:]]
    half = (len(data)+1)//2
    # If i passes, all candidates with equally good or better coordinates pass.
    forced = [frozenset(j for j, q in enumerate(points)
                        if all(q[k] <= p[k] for k in range(dims))) for p in points]
    closures = {frozenset()}
    for i in refs:
        closures |= {s | forced[i] for s in closures}
    safe = max(c for c, w, s, v in (counts(groups, a) for a in closures) if not v)
    # Separate check by scanning each reference for a dominating rival.
    free = [k for k, i in enumerate(refs)
            if all(any(points[i][d] < points[j][d] for d in range(dims)) for j in rivals)]
    assert safe == len(free)
    pairs = len({data[k][:2] for k in free})
    best = len(data)+1
    visited = set()

    def visit(accepted):
        nonlocal best
        if accepted in visited:
            return
        visited.add(accepted)
        c, w, s, v = counts(groups, accepted)
        if v >= best or len(groups)-v < half:
            return
        if w == 0 and c >= half:
            best = v
            return
        if w:
            # A superset cannot revoke a wrong singleton. Every valid superset
            # must add at least one other candidate in the affected sequence.
            for g in groups:
                if g[0] not in accepted and len(accepted.intersection(g)) == 1:
                    for j in g:
                        if j not in accepted:
                            visit(accepted | forced[j])
                    return
            raise AssertionError('missing wrong decision')

    # The closure of the correct references of any feasible rule already
    # retains all its correct choices. It may create wrong singletons elsewhere.
    for a in closures:
        if counts(groups, a)[0] >= half:
            visit(a)
    return safe, pairs, best if best <= len(groups) else 'infeasible'


def report(data, dims, omit):
    print('dimensions', dims, 'max safe / pairs / min vulnerable for >=half and no wrong',
          *monotone(data, dims))
    if omit:
        for col, name in enumerate(('microphone', 'track')):
            out = []
            for key in sorted({r[col] for r in data}):
                rest = [r for r in data if r[col] != key]
                safe, _, risk = monotone(rest, dims)
                out.append((len(rest), safe, risk))
            print('drop one', name, 'remaining / max safe / min vulnerable',
                  sorted(out, key=str))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    data = panel(Path(sys.argv[1]))
    scalar(data)
    for dims in (2, 3):
        report(data, dims, True)
