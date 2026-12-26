"""DQ-06. Build complete in-memory archives and audit their lengths and content."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys
import zlib

from pulse_source import series
from pulse_decode import decode
from pulse_encode import encode


ROOT = Path(__file__).resolve().parent


def word(n):
    return n.to_bytes(4, 'big')


def unpack(blob, extended):
    if extended:
        for src in ('one', 'two'):
            reader = zlib.decompressobj()
            code = reader.decompress(blob)
            assert reader.eof and code == (ROOT / f'candidate_{src}.py').read_bytes().replace(b'\r\n', b'\n')
            blob = reader.unused_data
    pos = 0
    while pos < len(blob):
        mode = 'B'
        if extended:
            assert blob[pos] in (1, 2)
            mode = 'C' + str(blob[pos])
            pos += 1
        count = int.from_bytes(blob[pos:pos+4], 'big')
        pos += 4
        group = []
        for _ in range(count):
            length = int.from_bytes(blob[pos:pos+4], 'big')
            pos += 4
            group.append(decode(blob[pos:pos+length], mode))
            pos += length
        yield group
    assert pos == len(blob)


def audit(groups):
    known = {f[0]: f[1:] for f in (s.split() for s in (ROOT / 'dq04.txt').read_text().splitlines())
             if f and f[0].startswith('201')}
    assert set(known) == set(groups)
    common = bytearray()
    extended = bytearray()
    for src in ('one', 'two'):
        raw = (ROOT / f'candidate_{src}.py').read_bytes().replace(b'\r\n', b'\n')
        extended.extend(zlib.compress(raw, 9))
    code = len(extended)
    stats = defaultdict(list)
    raw_gains, net_gains = [], []
    n = sum(len(s) for g in groups.values() for s in g)
    biggest = max(groups, key=lambda d: sum(map(len, groups[d])))
    within = cross = 0
    for b in sorted(groups):
        info = known[b]
        k = int(info[5][-1])
        assert k == 1
        start_b, start_c = len(common), len(extended)
        common.extend(word(len(groups[b])))
        extended.append(k)
        extended.extend(word(len(groups[b])))
        for events in groups[b]:
            x, y = encode(events, 'B'), encode(events, 'C' + str(k))
            common.extend(word(len(x)) + x)
            extended.extend(word(len(y)) + y)
            gain = len(x) - len(y)
            stats['largest' if b == biggest else 'remaining'].append(gain)
            stats['single' if len({r for t, r in events}) == 1 else 'both'].append(gain)
            per = Counter(t for t, _ in set(events))
            collisions = sum(c == 2 for c in per.values())
            within += len(events) - len(set(events))
            cross += collisions
            stats['cross-tie' if collisions else 'no-cross-tie'].append(gain)
        nb, nc = len(common) - start_b, len(extended) - start_c - 1
        assert nb * 8 == int(info[2]) and nc * 8 == int(info[3])
        raw_gains.append(8 * (nb - nc) / int(info[0]))
        net_gains.append(8 * (nb - nc - 1) / int(info[0]) - 8 * code / n)
    expected = [groups[k] for k in sorted(groups)]
    for packet, extended_flag in [(common, False), (extended, True)]:
        assert list(unpack(bytes(packet), extended_flag)) == expected
    print('exact paired archive bytes B C difference', len(common), len(extended), len(extended)-len(common))
    print('description, selectors, raw saving', code, len(groups), len(common)-len(extended)+code+len(groups))
    print('mean raw, mean charged, bpp', round(mean(raw_gains), 6), round(mean(net_gains), 6))
    print('within-channel repeated pulses and cross-channel tied timestamps', within, cross)
    print('set series wins ties losses raw-bytes-saved')
    for k, v in sorted(stats.items()):
        print(k, len(v), sum(y > 0 for y in v), v.count(0), sum(y < 0 for y in v), sum(v))


if __name__ == '__main__':
    groups, _ = series(Path(sys.argv[1]))
    audit(groups)
