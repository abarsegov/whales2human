"""Direct steering from persistence, using the T-3943 main cases only."""
from contextlib import redirect_stdout
from datetime import datetime, timezone
import io
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / 'buzz-heading'))
from forecast import collect
from read_tags import archive

RAD = math.pi / 180
GROUPS = ('182', '186', '199', '244', '255', '259')


def read(path):
    # archive checks the published SHA-256 before extracting numeric vectors.
    with redirect_stdout(io.StringIO()):
        native, _, _ = archive(path)
    return native


def diff(x):
    return math.atan2(math.sin(x), math.cos(x))


def step_sign(c):
    arc = diff(c.h_a - c.h_b)
    return int(math.copysign(1, arc)) if 20*RAD <= abs(arc) <= 160*RAD else 0


def avg(seq):
    xs = list(seq)
    return math.fsum(xs) / len(xs) if xs else math.nan


def groups(rows):
    return {g: [(c, y) for c, y in rows if c.group == g] for g in GROUPS}


def equal(rows, fun):
    return avg(avg(fun(c, y) for c, y in block) for block in groups(rows).values() if block)


def graded(issued):
    return [(c, y) for c, status, y, _ in issued if status == 'graded']


def support(tracks, verbose=False):
    issued = collect(tracks)
    rows = graded(issued)
    nrecent = sum(c.recent for c, y in rows)
    assert (len(issued), len(rows), nrecent) == (205, 204, 116)
    assert all(groups(rows).values())
    persist = equal(rows, lambda c, y: 1-math.cos(y-c.h_b))
    assert round(persist, 6) == .327760, persist
    assert len({(c.a, c.b, c.t) for c, y in rows}) == len(rows)
    if verbose:
        uses = [int(i) for c, y in rows for i in c.events]
        print(f'issued {len(issued)} scored {len(rows)} recent {nrecent} '
              f'event uses {len(uses)} distinct {len(set(uses))} hold loss {persist:.9f}')
        print('group issue dates UTC, recent/older scored, recent/older eligible for step')
        for g, block in groups(rows).items():
            dates = {datetime.fromtimestamp(c.t/1000, timezone.utc).date() for c, y in block}
            def count(gate):
                return '/'.join(str(sum(c.recent == flag and (not gate or step_sign(c) != 0)
                                        for c, y in block)) for flag in (True, False))
            print(g, ','.join(map(str, sorted(dates))), count(False), count(True))
    return rows


def errors(c, y):
    residual = diff(y - c.h_b)
    step = 10*RAD*step_sign(c)
    return (residual, diff(residual - c.recent*step),
            diff(residual - (not c.recent)*step), diff(residual - step))


def means(rows, absolute=False):
    metric = (lambda v: abs(v)/RAD) if absolute else (lambda v: 1-math.cos(v))
    return [equal(rows, lambda c, y: metric(errors(c, y)[k])) for k in range(4)]


def pct(hold, recent, *_):
    return 100*(hold - recent)/hold


def summary(rows, label):
    losses = means(rows)
    print(label, 'n', len(rows), 'groups', len({c.group for c, y in rows}),
          *(f'{v:.8f}' for v in losses), f'{pct(*losses):+.6f}%')
    return losses


def ceiling(rows, hold):
    # Zero weight for ineligible cases, keeping denominators for the whole sample.
    C = equal(rows, lambda c, y: math.cos(y-c.h_b) if c.recent and step_sign(c) else 0.)
    S = equal(rows, lambda c, y: math.sin(y-c.h_b)*step_sign(c) if c.recent else 0.)
    def gain(d):
        return C*(math.cos(d)-1) + S*math.sin(d)
    candidates = [0., 20*RAD]
    angle = math.atan2(S, C)
    if 0 <= angle <= candidates[1]:
        candidates.append(angle)
    best = max(candidates, key=gain)
    # Independent direct loop over angles. Use vectorized wrapped losses and group means.
    theta = np.deg2rad(np.arange(2001) / 100.)
    losses = []
    for block in groups(rows).values():
        shifts = []
        for c, y in block:
            a = (c.h_a - c.h_b + np.pi) % (2*np.pi) - np.pi
            signed = np.sign(a) if c.recent and 20 <= abs(np.rad2deg(a)) <= 160 else 0.
            shifts.append(1 - np.cos(y - (c.h_b + signed*theta)))
        losses.append(np.mean(shifts, axis=0))
    grid = hold - np.mean(losses, axis=0)
    i = int(np.argmax(grid))
    assert max(abs(gain(d) - v) for d, v in zip(theta, grid)) < 1e-12
    assert -1e-12 <= gain(best) - grid[i] < 5e-9
    print(f'C={C:.9f} S={S:.9f} oracle deg {best/RAD:.6f} gain {100*gain(best)/hold:.6f}% '
          f'grid deg {theta[i]/RAD:.2f} gain {100*grid[i]/hold:.6f}%')


def direct(rows):
    print('group, n, groups, hold, recent, older, either, relative gain recent')
    wins, drops = 0, []
    for g, block in groups(rows).items():
        v = summary(block, g)
        wins += v[1] < v[0]
        drops.append(pct(*means([(c, y) for c, y in rows if c.group != g])))
    values = summary(rows, 'all')
    print('absolute miss in degrees', *(f'{v:.5f}' for v in means(rows, True)))
    print('groups helped', wins, 'omitting 182 186 199 244 255 259 pct',
          *(f'{v:+.5f}' for v in drops))
    ceiling(rows, values[0])
    passes = (pct(*values) >= 1 and values[1] < min(values[2:]) and wins >= 4 and min(drops) > 0)
    print('fixed primary requirements passed', passes)


def challenge(tracks, rows):
    print('hold recent older either relative gain recent')
    summary([(c, y) for c, y in rows if c.total <= 1], 'one_end')
    summary([(c, y) for c, y in rows if not c.overlap], 'no_B_overlap')
    for shift in (-15000, 15000):
        issued = collect(tracks, shift=shift)
        summary(graded(issued), f'A_ms={shift:+d} issued={len(issued)}')
    matched = [(c, y) for c, y in rows if c.recent and step_sign(c) and c.before is not None]
    print('signed sine of B turn along proposed step, prior vs subsequent')
    for name, block in [*groups(matched).items(), ('all', matched)]:
        pre = equal(block, lambda c, y: math.sin(c.before)*step_sign(c))
        post = equal(block, lambda c, y: math.sin(y-c.h_b)*step_sign(c))
        print(name, len(block), 'groups', len({c.group for c, y in block}),
              f'prior={pre:+.7f} subsequent={post:+.7f} difference={post-pre:+.7f}')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] not in ('support', 'direct', 'challenge'):
        sys.exit('give experiment_clean.RData followed by support, direct or challenge')
    tracks = read(Path(sys.argv[1]))
    rows = support(tracks, sys.argv[2] == 'support')
    if sys.argv[2] == 'direct':
        direct(rows)
    elif sys.argv[2] == 'challenge':
        challenge(tracks, rows)
