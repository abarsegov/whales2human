"""Independent exhaustive millisecond-grid check of the RPH matched set."""
import sys
import time
from decimal import Decimal
import numpy as np


def reference(blocks):
    results = []
    for b in blocks:
        if len(set(b.bits)) < 2:
            results.append((1, 0))
            continue
        decimals = list(b.time) + list(b.length)
        places = max(3, max(-x.as_tuple().exponent for x in decimals))
        scale = 10 ** places
        step = scale // 1000
        origin = min(b.time)
        starts = np.array([int((x-origin)*scale) for x in b.time], dtype=np.int64)
        lengths = np.array([int(x*scale) for x in b.length], dtype=np.int64)
        bits = np.array(b.bits, dtype=np.int8)
        a = np.flatnonzero(bits == 1)
        c = np.flatnonzero(bits == 0)
        # Integer bounds of all possible connected offsets; 0 role moves.
        low_num = int(starts[a].min()-starts[c].max()-10*scale)
        high_num = int(starts[a].max()-starts[c].min()+10*scale)
        lo = -((-low_num)//step)
        hi = high_num//step
        orig_span = int((starts.max()-starts.min())//(2*scale))
        target = sum(int(starts[i] < starts[j]+lengths[j] and starts[j] < starts[i]+lengths[i]) for i in a for j in c)
        count = total = 0
        zero_ok = False
        for first in range(lo, hi+1, 2048):
            offsets = np.arange(first, min(first+2048, hi+1), dtype=np.int64)*step
            times = starts[None, :] + offsets[:, None]*(bits == 0)[None, :]
            order = np.argsort(times, axis=1)
            ordered = np.take_along_axis(times, order, axis=1)
            gaps = np.diff(ordered, axis=1)
            ok = (gaps.min(axis=1) > 0) & (gaps.max(axis=1) <= 10*scale)
            ok &= (ordered[:, -1]-ordered[:, 0])//(2*scale) == orig_span
            indices = np.flatnonzero(ok)
            if not len(indices):
                continue
            selected_offsets = offsets[indices]
            overlaps = np.zeros(len(indices), dtype=np.int32)
            for i in a:
                for j in c:
                    shifted = starts[j] + selected_offsets
                    overlaps += (starts[i] < shifted+lengths[j]) & (shifted < starts[i]+lengths[i])
            chosen = indices[overlaps == target]
            chosen_order = order[chosen]
            ordered_bits = bits[chosen_order]
            count += len(chosen)
            total += int(np.count_nonzero(ordered_bits[:, 1:] != ordered_bits[:, :-1]))
            zero_ok |= bool(np.any(offsets[chosen] == 0))
        if not zero_ok:
            raise AssertionError('zero shift excluded')
        results.append((count, total))
    return results


def _small_checks():
    from occupied_voice import Block
    D = Decimal
    single = Block('test', (D('0'), D('1')), (D('0.1'),)*2, (1, 1))
    assert reference([single]) == [(1, 0)]
    # A span below 2 s permits shifts from -2999 to 999 ms inclusive.
    # Removing the tie at -1000 leaves 3998 nonoverlapping positions.
    two = Block('test', (D('0'), D('1')), (D('0.001'),)*2, (1, 0))
    assert reference([two]) == [(3998, 3998)]


if __name__ == '__main__':
    from occupied_voice import intervals
    _small_checks()
    start = time.monotonic()
    blocks = intervals(sys.argv[1])[0]
    result = reference(blocks)
    print('blocks', len(result), 'admitted offsets', sum(x for x, _ in result),
          'switch sum', sum(y for _, y in result), 'seconds', round(time.monotonic()-start, 2))
    print('small checks and zero-offset inclusion PASS')
