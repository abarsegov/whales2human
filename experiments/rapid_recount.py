"""Independent microsecond recount of rapid_control.py with the standard library."""
import bisect, math, hashlib, sys
from decimal import Decimal
from collections import defaultdict
from pathlib import Path
p = Path(sys.argv[1])
with p.open('rb') as stream:
    assert hashlib.file_digest(stream, 'sha256').hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
raw = defaultdict(dict)
for line in p.open():
    s = line.split()
    if len(s) != 4 or s[2].strip('"') not in ('sw19_248a', 'sw19_248b'):
        continue
    try:
        t = int(Decimal(s[1]) * 1000000)
        z = float(s[3])
        raw[s[2].strip('"')][t] = raw[s[2].strip('"')].get(t, False) or math.isfinite(z)
    except (ValueError, ArithmeticError):
        pass

def calc(depth):
    a = sorted((t for t, z in raw['sw19_248a'].items() if z or not depth))
    b = sorted((t + 6586000000 for t, z in raw['sw19_248b'].items() if z or not depth))
    lo = max(a[0], b[0]) + 60000000
    hi = min(a[-1], b[-1]) - 60000000
    n = max(0, (hi - lo) // 60000000)
    end = lo + n * 60000000

    def windows(ts, k, ordinary):
        out = []
        for i in range(len(ts) - k + 1):
            start = ts[i]
            gaps = tuple((ts[j + 1] - ts[j] for j in range(i, i + k - 1)))
            if all((200000 < g <= 2000000 if ordinary else 0 < g <= 100000 for g in gaps)):
                out.append((start, gaps))
        return out

    def compare(src, rec, ordinary, shift=0, rev=False):
        starts = [x[0] for x in rec]
        cells = set()
        candidates = set()
        for t, g in src:
            if not lo <= t < end:
                continue
            cell = (t - lo) // 60000000
            l = bisect.bisect_left(starts, t + shift - 5002001)
            r = bisect.bisect_right(starts, t + shift + 5002001)
            if l < r:
                candidates.add(cell)
            for u, h in rec[l:r]:
                if rev:
                    h = h[::-1]
                if any((abs(x - y) > (2000 if ordinary else 2001) for x, y in zip(g, h))):
                    continue
                offsets = [u - t - shift]
                d = offsets[0]
                for x, y in zip(g, h):
                    d += y - x
                    offsets.append(d)
                if ordinary:
                    ok = max(map(abs, offsets)) <= 5000000
                else:
                    ok = max(offsets) - min(offsets) <= 4001 and max(map(abs, offsets)) <= 5002001
                if ok:
                    cells.add(cell)
                    break
        return (cells, candidates)
    print('depth', depth, 'cells', n)
    for x, y in ((a, b), (b, a)):
        o = windows(x, 9, True)
        q = windows(y, 9, True)
        hit, _ = compare(o, q, True)
        naive, _ = compare(o, q, True, shift=-3646000000 if x is a else 3646000000)
        s = windows(x, 20, False)
        r = windows(y, 20, False)
        support = {(t - lo) // 60000000 for t, g in s if lo <= t < end}
        h, c = compare(s, r, False)
        controls = [len(compare(s, r, False, shift=d * 1000000)[0]) for d in (-50, -40, -30, -20, -10, 10, 20, 30, 40, 50)]
        rev = len(compare(s, r, False, rev=True)[0])
        print('direction', 'a->b' if x is a else 'b->a', 'ordinary', len(hit), len(naive), 'ordinary_hours', len({v // 60 for v in hit}), 'support', len(support), 'hours', len({v // 60 for v in support}), 'hit', len(h), 'candidate', len(c), 'reverse', rev, 'displaced', controls)
calc(True)
calc(False)
