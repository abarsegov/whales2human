"""AS-01. Conditional integer gap code with a known side stream."""
from bisect import bisect_right
from pathlib import Path
from struct import pack
import zlib

from pulse_bits import Encoder
from pulse_model import correct, quantize
from anonymous_context import token


def program_charge():
    src = Path(__file__).with_name('anonymous_context.py').read_bytes().replace(b'\r\n', b'\n')
    assert len(src) <= 2100
    return len(zlib.compress(src, 9)) + 4


def clock(times, n, default):
    if len(times) < 2:
        return default
    tail = times[-(n+1):]
    gaps = sorted(b-a for a,b in zip(tail,tail[1:]))
    return gaps[len(gaps)//2]


class Writer:
    def __init__(self):
        self.coder = Encoder()
        self.counts = {}
        self.residuals = {}

    def decision(self, node, keys, value):
        root = self.counts.setdefault(node, [0,0])
        p = quantize(2*root[1]+1, 2*root[0]+2)
        root[0] += 1
        root[1] += value
        for i,key in enumerate(keys):
            stat = self.residuals.setdefault((node,i,key), [0,0,0])
            before = p
            p = correct(p,stat)
            stat[0] += 1
            stat[1] += value
            stat[2] += before
        self.coder.bit(p,value)


def encode(x, y, mode, lag=0):
    assert mode in ('A','B','C') and lag >= 0
    header = pack('>II',len(x),x[0] if x else 0)
    w = Writer()
    for i in range(1,len(x)):
        now = x[i-1]
        own = x[max(i-96,0):i]
        center = clock(own,7,500)
        last = now - own[-2] if i > 1 else center
        keys = [(center.bit_length(),(last>center)-(last<center))]
        if mode != 'A':
            j = bisect_right(y,now)
            other = y[max(j-96,0):j]
            pooled = sorted(own+other)
            recent = len(pooled)-bisect_right(pooled,now-8000)
            keys.append((recent.bit_length(),clock(pooled,8,0).bit_length()))
        if mode == 'C':
            k = bisect_right(y,now-lag)
            a = tuple(t-now for t in own)
            b = tuple(t+lag-now for t in y[max(k-96,0):k])
            code = token(a,b)
            assert 0 <= code < 64
            keys.append(code)
        diff = x[i]-now-center
        width = abs(diff).bit_length()
        assert x[i] >= now and width <= 31
        node = 1
        for shift in range(4,-1,-1):
            bit = (width >> shift) & 1
            w.decision(node,keys,bit)
            node = 2*node + bit
        if width:
            w.decision(node,keys,int(diff<0))
            w.coder.uint(abs(diff) - (1 << (width-1)),width-1)
    return header + w.coder.finish()
