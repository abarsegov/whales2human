"""DQ-03 to DQ-05. Count actual reversible packets with cold restarts."""
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean
import sys
import zlib

from pulse_source import series
from pulse_encode import encode
from pulse_decode import decode

HERE = Path(__file__).resolve().parent
MODES = ('A', 'B', 'C1', 'C2')
PROPOSALS = [zlib.compress((HERE / f'candidate_{i}.py').read_bytes().replace(b'\r\n', b'\n'), 9)
             for i in ('one', 'two')]
CHARGE = 8 * sum(map(len, PROPOSALS))


def block_cost(streams, mode):
    # Each block has a count of packets. Each independent packet is length-prefixed.
    # The adaptive model contains no externally estimated table.
    payload = bytearray(len(streams).to_bytes(4, 'big'))
    for events in streams:
        packet = encode(events, mode)
        payload.extend(len(packet).to_bytes(4, 'big'))
        payload.extend(packet)
    pos = 4
    for i in range(int.from_bytes(payload[:4], 'big')):
        length = int.from_bytes(payload[pos:pos+4], 'big')
        pos += 4
        recovered = decode(payload[pos:pos+length], mode)
        assert recovered == streams[i]
        pos += length
    assert pos == len(payload)
    return 8 * len(payload)


def measure(groups):
    return {b: (sum(map(len, streams)), {m: block_cost(streams, m) for m in MODES})
            for b, streams in groups.items()}


def choose(costs, test):
    # Inner validation blocks start cold in every fold. Their bytes are reusable.
    valid = [b for b in sorted(costs) if b != test]
    assert valid and test not in valid
    return min(('C1', 'C2'), key=lambda m: mean(costs[b][1][m] / costs[b][0] for b in valid))


def results(costs, detail=False):
    n = sum(n for n, _ in costs.values())
    delta = []
    gross = 0
    picked = Counter()
    if detail:
        print('block pulses A-bits B-bits C1-bits C2-bits selected net-bits-per-pulse')
    for b, (size, losses) in sorted(costs.items()):
        selected = choose(costs, b)
        picked[selected] += 1
        gain = losses['B'] - losses[selected] - 8  # one-byte outer selector
        gross += gain
        delta.append(gain / size)
        if detail:
            print(b, size, *(losses[m] for m in MODES), selected, f'{delta[-1] - CHARGE/n:+.6f}')
    net = mean(delta) - CHARGE/n
    wins = sum(x > CHARGE/n for x in delta)
    if detail:
        print('proposal bytes', *(len(c) for c in PROPOSALS), 'all pulse count', n)
        print('mean bpp by fixed mode before proposal costs',
              *(f'{mean(m[k]/s for s,m in costs.values()):.6f}' for k in MODES))
        print('raw selected B minus C before selector', f'{mean(delta)+mean(8/s for s,_ in costs.values()):+.6f}')
        print('after selector', f'{mean(delta):+.6f}', 'net', f'{net:+.6f}',
              'net total bits', gross - CHARGE, 'blocks positive', wins, 'selected', dict(picked))
    return net, wins, gross - CHARGE


def leave_out(costs, omitted):
    return results({k: v for k, v in costs.items() if k not in omitted})


def checks(costs, repeated):
    for b in sorted(costs):
        net, wins, _ = leave_out(costs, {b})
        print('omit', b, f'{net:+.6f}', wins)
        changed = dict(costs)
        n, old = costs[b]
        changed[b] = (n, {m: 10**9 - old[m] for m in MODES})
        assert choose(costs, b) == choose(changed, b)
    print('outer selection unchanged after replacing each held score')
    net, wins, _ = leave_out(costs, repeated)
    print('remove repeated wearers', len(costs) - len(repeated), f'{net:+.6f}', wins)


def synthetic(n, seed, plant):
    # Independent renewal hazards conditional on a shared activity regime.
    regime, first, second, inject, offset = [Random(seed * 7 + i) for i in range(5)]
    clocks = [first, second]
    gap = [20, 20]
    tick, prev = 0, []
    events = []
    while len(events) < n:
        if tick % 128 == 0:
            mult = regime.choice((.45, 1., 1.8))
        hit = []
        for c in (0, 1):
            age = gap[c]
            hazard = .025 if age <= 2 else .34 if age <= 6 else .095
            if clocks[c].random() < mult * hazard:
                hit.append(c)
        if plant and len(prev) == 1 and inject.random() < .80:
            hit = [1 - prev[0]]
        for c in (0, 1):
            gap[c] = 1 if c in hit else gap[c] + 1
        for c in hit:
            events.append((tick * 32 + offset.randrange(32), c))
        prev = hit
        tick += 1
    ordered = sorted(events)[:n]
    return [(t - ordered[0][0], c) for t, c in ordered]


def trial(groups, seed, plant):
    rng = Random(seed)
    generated = {b: [synthetic(len(s), rng.randrange(2**48), plant) for s in streams]
                 for b, streams in sorted(groups.items())}
    costs = measure(generated)
    net, wins, bits = results(costs)
    omitted = min(leave_out(costs, {b})[0] for b in costs)
    print('planted' if plant else 'null', seed, f'{net:+.8f}', wins, bits, f'{omitted:+.8f}', flush=True)


if __name__ == '__main__':
    groups, repeat = series(Path(sys.argv[1]))
    mode = sys.argv[2]
    if mode == 'real':
        results(measure(groups), detail=True)
    elif mode == 'challenge':
        checks(measure(groups), repeat)
    elif mode == 'simulate':
        part, parts = map(int, sys.argv[3:5])
        for j in range(part, 30, parts):
            trial(groups, 205600 + j % 20, j >= 20)
    else:
        raise ValueError(mode)
