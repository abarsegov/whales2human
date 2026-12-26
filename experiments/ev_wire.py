"""Scalar bytecode reader. No access to the vectorized encoder or original points."""


def decode(packet):
    it = iter(packet)

    def word():
        return int.from_bytes(bytes(next(it) for _ in range(4)), 'big')

    assert next(it) == 1
    x, y, op, gate, fall, scale, adjust, marks = [next(it) for _ in range(8)]
    sizes = [word() for _ in range(word())]
    bits = (byte >> i & 1 for byte in it for i in reversed(range(8)))

    def read(width):
        val = 0
        for _ in range(width):
            val = 2*val + next(bits)
        return val

    def gamma():
        k = 0
        while next(bits) == 0:
            k += 1
        return 2**k + read(k)

    if not marks:
        cs = [next(bits) for _ in range(sum(sizes))]
    else:
        cs = []
        bit = next(bits)
        while len(cs) < sum(sizes):
            cs.extend([bit]*gamma())
            bit ^= 1
        assert len(cs) == sum(sizes)
    cs = iter(cs)
    answer = []
    for n in sizes:
        gaps, events = [0]*32, []
        prev, now = 0, 0
        last, transitions = [0]*2, [0]*4
        for i in range(n):
            c = next(cs)
            edge = 2*prev+c
            regs = [0] + [gaps[-j] for j in (1,2,3,4,8,16,32)]
            regs.extend([last[c], last[1-c], transitions[edge],
                         sorted(gaps[-3:])[1], sum(gaps[-4:])//4,
                         sum(gaps[-16:])//16])
            a, b = regs[x], regs[y]
            use = (True, c != prev, c == prev, a < b, a > b, i%2 == 0,
                   gaps[-1] <= gaps[-2], c == 1)[gate]
            p = (a, min(a,b), max(a,b), (a+b)//2, abs(a-b),
                 max(0, 2*a-b), a+b, (3*a+b)//4)[op] if use else regs[fall]
            k = adjust+2 if scale==0 else min(32,max(0,regs[scale].bit_length()+adjust-5))
            high = 0
            while high < 16 and next(bits):
                high += 1
            if high == 16:
                high += gamma()-1
            value = (high << k) | read(k)
            d = value if not p else p + ((value>>1) ^ -(value&1))
            assert d >= 0
            gaps.append(d)
            transitions[edge] = last[c] = d
            prev = c
            now += d
            events.append((now, c))
        answer.append(events)
    pad = list(bits)
    assert len(pad)<8 and not any(pad)
    return answer
