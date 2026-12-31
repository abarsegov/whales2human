"""FL80. Decode a direction from the baseline only, then check against raw gaps."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha1
from math import exp, inf, log
from pathlib import Path
from statistics import mean
import sys
import types


def reviewed(file):
    source = Path(file).read_bytes().replace(b'\r\n', b'\n')
    obj = b'blob ' + str(len(source)).encode() + b'\0' + source
    if sha1(obj).hexdigest() != '34d8fac711711f70bf966f247696e9112c65704d':
        raise ValueError('Wrong upstream scorer')
    mod = sys.modules['overlap_reference'] = types.ModuleType('overlap_reference')
    exec(compile(source, 'score.py', 'exec'), mod.__dict__)
    return mod


def load_inputs(args):
    scorer, dialogue, links = args
    s = reviewed(scorer)
    groups, linked, conflicts, _, _ = s.parse(Path(dialogue), Path(links))
    cases = s.opportunities(groups, linked, conflicts)
    panel = [c for c in cases if c.y is not None]
    check = s.analyze(panel)
    assert len(cases) == 128 and len(panel) == 111 and check['dates'] == 10
    assert sum(c.state == 'marked' for c in panel) == 61
    assert [round(1000 * check[k], 3) for k in ('base', 'added')] == [82.825, 83.742]
    return s, panel, (groups, linked, conflicts)


EPS = 1e-8


def before(rank):
    return (rank - 3) * .001, (rank - 3) * 3. if rank < 10 else inf


def bucket(code):
    return code * .1, (code + 1) * .1 if code < 20 else inf


def decode(features, level=2):
    """Return 0 for flat, None for unresolved, +/-1 for a certified sign."""
    b1, b2, prev, k, h, e, u, lead, activity, mag = features
    if mag < 1e-10:
        return 0
    p = exp(prev)
    alo, ahi = before(h)
    blo, bhi = before(k)
    elo, ehi = bucket(e)
    ulo, uhi = bucket(u)
    total = exp(b1) + exp(b2)
    signs = []
    for direction in (-1, 1):
        q = p * exp(direction * mag)
        if not .001 - EPS <= q <= 3 + EPS:
            continue
        fixed = lead + p + q
        lo = max(ulo, fixed + alo)
        hi = min(uhi, fixed + ahi)
        if level == 2:
            lo = max(lo, total + blo - ehi)
            hi = min(hi, total + bhi - elo)
        if level == 0 or lo <= hi + EPS:
            signs.append(direction)
    assert signs, 'no possible direction'
    return signs[0] if len(signs) == 1 else None

def reflected(case, calls, level):
    """Audit only. Test the alternative directly with the unlogged source gaps."""
    a, b = calls[case.a].times[:case.h], calls[case.b].times[:case.k]
    q, p = a[-1] - a[-2], a[-2] - a[-3]
    if p == q:
        return 0
    other = p * p / q
    actual = 1 if q > p else -1
    tol, ms, limit, large = D('1e-8'), D('.001'), D(3), D('Infinity')
    if not ms - tol <= other <= limit + tol:
        return actual
    if level == 0:
        return None

    def coded(delta):
        n = min(20, int(delta * 10))
        return D(n) / 10, D(n + 1) / 10 if n < 20 else large

    def rank(times, tail):
        n = min(len(times), 10)
        return tail + (n - 3) * ms, tail + (n - 3) * limit if n < 10 else large

    low, high = rank(a, b[-1] - a[-1] + p + other)
    left, right = coded(b[-1] - a[0])
    if low > right + tol or high + tol < left:
        return actual
    if level == 2:
        delay, last = coded(a[0] - b[0])
        early, late = rank(b, b[-1] - b[-3])
        # Does the possible B duration overlap the sum of A age and delay?
        if max(left, low) + delay > late + tol or min(high, right) + last + tol < early:
            return actual
    return None


def fixtures():
    for sign in (-1, 1):
        # p=.1, q=.05 or .2; lead .03. Ages .18 and .33 s.
        code = 1 if sign < 0 else 3
        row = (log(.4), log(.1), log(.1), 4, 3, 3, code, .03, 0, log(2))
        assert decode(row, 1) == sign and decode(row, 0) is None
    assert decode((*row[:-1], 0)) == 0
    # On the boundary, the alternative age is .2 s. Keep both choices.
    row = (log(.2), log(.2), log(.05), 4, 3, 2, 1, .05, 0, log(2))
    assert decode(row) is None
    clipped = (log(.25), log(.25), log(.2), 10, 10, 20, 20, .1, 0, log(2))
    assert decode(clipped) is None
    assert decode((*clipped[:2], log(.002), *clipped[3:-1], log(4))) == 1
    assert decode((*clipped[:2], log(2), *clipped[3:-1], log(2))) == -1
    # A ages .125 and .2 share a bin at relaxed endpoints. B duration .375
    # and delay .1-.2 rule out .125 once exactly two B gaps are known.
    assert decode((log(.2), log(.175), log(.05), 3, 3, 1, 1, .05, 0, log(2))) == 1
    print('both signs, flat, valid gaps, endpoints, clipped ranks/ages, entry bounds passed')


def tally(name, panel, calls):
    days = defaultdict(list)
    levels = [0, 0, 0]
    counted = Counter()
    for c in panel:
        f = c.features[:10]
        guesses = [decode(f, level) for level in range(3)]
        assert guesses == [reflected(c, calls, level) for level in range(3)]
        actual = (c.features[10] > 0) - (c.features[10] < 0)
        for stage, v in enumerate(guesses):
            assert v is None or v == actual
            levels[stage] += int(bool(v))
        assert all(v is None or v == guesses[2] for v in guesses)
        counted[guesses[2]] += 1
        days[c.date].append(int(bool(guesses[2])))
    rates = [mean(v) for v in days.values()]
    loo = [mean(rates[:j] + rates[j + 1:]) for j in range(len(rates))]
    dates = sum(r > 0 for r in rates)
    print(name, 'n', len(panel), 'dates', len(rates), 'gap, +age, +entry', *levels,
          'shorter, longer, flat, unresolved', *[counted[k] for k in (-1, 1, 0, None)])
    print('equal day %.6f deletion %.6f to %.6f' % (mean(rates), min(loo), max(loo)),
          'dates certified', dates, 'whole-day patterns at most',
          2 ** (len(rates) - dates), 'of', 2 ** len(rates))
    if name == 'original':
        for day, values in sorted(days.items()):
            print(day, sum(values), '/', len(values))


def main(args):
    fixtures()
    if args == ['--fixtures']:
        return
    s, panel, data = load_inputs(args)
    calls = {c.line: c for group in data[0] for c in group}
    print('input pins, 128 decisions, 111 rows, 61 marked and original errors passed')
    for name, cases in [
        ('original', panel),
        ('without March 2', [c for c in panel if c.date != s.DOMINANT]),
        ('continuations', [c for c in panel if c.state == 'marked']),
        ('without links', [c for c in panel if not c.linked]),
        ('lead 50 ms', [c for c in s.opportunities(*data, lead=D('.05')) if c.y is not None])
    ]:
        tally(name, cases, calls)
    print('All certificates agree with observed signs and decimal reflection.')


if __name__ == '__main__':
    main(sys.argv[1:])
