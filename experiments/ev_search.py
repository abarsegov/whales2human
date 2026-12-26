"""Blind-search EV. Search with inner complete-unit packet sizes, then independent recovery."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from statistics import mean, median
from itertools import groupby
import sys
import zlib
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ev_wire import decode
from pulse_score import block_cost, synthetic
from pulse_source import series

PRICE = len(zlib.compress((HERE/'ev_wire.py').read_bytes().replace(b'\r\n', b'\n'),9))
LIMITS = (14,14,8,8,14,14,10,2)
SEEDS = list(range(201,220))+list(range(301,311))


def word(n):
    return int(n).to_bytes(4, 'big')


def width(x):
    return np.frexp(x)[1].astype(np.int64)


def gamma(n):
    return '0'*(n.bit_length()-1)+bin(n)[2:]


class Unit:
    """Vectorized causal state. No signal crosses a recording boundary."""
    def __init__(self, streams):
        self.streams = streams
        self.n = sum(map(len, streams))
        self.header = word(len(streams)) + b''.join(word(len(s)) for s in streams)
        self.marks = [c for s in streams for t,c in s]
        raw = ''.join(map(str,self.marks))
        run = raw[0]+''.join(gamma(len(list(g))) for _,g in groupby(raw))
        self.planes = [raw, run]
        regs, flags = [], []
        for s in streams:
            pair, prev = [0]*4, 0
            by = [0,0]
            buf = [0]*32
            old = 0
            for i,(t,c) in enumerate(s):
                d = t-old
                edge = 2*prev+c
                regs.append([0,buf[-1],buf[-2],buf[-3],buf[-4],buf[-8],buf[-16],buf[-32],
                             by[c],by[1-c],pair[edge],sorted(buf[-3:])[1],
                             sum(buf[-4:])//4,sum(buf[-16:])//16,d])
                flags.append([True,c!=prev,c==prev,False,False,i%2==0,buf[-1]<=buf[-2],c==1])
                buf.append(d)
                by[c] = pair[edge] = d
                prev, old = c, t
        self.r = np.asarray(regs,dtype=np.int64).T.copy()
        self.w = width(self.r)
        self.f = np.asarray(flags,dtype=bool).T.copy()
        self.memo = {}

    def symbols(self, program):
        x,y,op,gate,fall,scale,adjust,marks = program
        a,b = self.r[x], self.r[y]
        if op == 0: p = a
        elif op == 1: p = np.minimum(a,b)
        elif op == 2: p = np.maximum(a,b)
        elif op == 3: p = (a+b)//2
        elif op == 4: p = abs(a-b)
        elif op == 5: p = np.maximum(0,2*a-b)
        elif op == 6: p = a+b
        else: p = (3*a+b)//4
        if gate:
            flag = a < b if gate == 3 else a > b if gate == 4 else self.f[gate]
            p = np.where(flag, p, self.r[fall])
        e = self.r[-1]-p
        value = np.where(p==0,self.r[-1],(e<<1)^(e>>63))
        k = np.clip(self.w[scale]+adjust-5,0,32) if scale else np.full(self.n,adjust+2,np.int64)
        return value,k

    def length(self, program):
        if program not in self.memo:
            value,k = self.symbols(program)
            hi = value >> k
            # 16 ones introduce an Elias gamma extension for large quotients.
            big = hi[hi>=16]
            size = (np.minimum(hi,15)+1+k).sum() + (2*width(big-15)-1).sum()
            nbits = int(size)+len(self.planes[program[-1]])
            self.memo[program] = 9+len(self.header)+(nbits+7)//8
        return self.memo[program]

    def verify(self, program):
        value,k = self.symbols(program)
        chunks = [self.planes[program[-1]]]
        for r,shift in zip(value.tolist(),k.tolist()):
            top = r>>shift
            chunks.append('1'*top+'0' if top<16 else '1'*16+gamma(top-15))
            if shift:
                chunks.append(format(r%2**shift,f'0{shift}b'))
        bits = ''.join(chunks)
        nbytes = (len(bits)+7)//8
        packet = b'\x01'+bytes(program)+self.header+int(bits.ljust(8*nbytes,'0'),2).to_bytes(nbytes,'big')
        assert self.length(program) == len(packet)
        assert decode(packet) == self.streams
        return len(packet)


def draw(rng):
    return tuple(rng.randrange(n) for n in LIMITS)


def search(train, seed, random_only=False):
    rng = Random(seed)
    def fitness(program):
        return (mean(u.length(program)/u.n for u in train), program)

    pop = [draw(rng) for _ in range(16)]
    seen = []
    for generation in range(5):
        if generation:
            if random_only:
                pop = [draw(rng) for _ in range(16)]
            else:
                old = scores
                def mate():
                    return min(rng.sample(old,3))[1]
                pop = []
                for _ in range(16):
                    a,b = mate(), mate()
                    cross = rng.randrange(1,8)
                    child = list(a[:cross]+b[cross:])
                    locus = rng.randrange(8)
                    child[locus] = (child[locus]+rng.randrange(1,LIMITS[locus]))%LIMITS[locus]
                    pop.append(tuple(child))
        scores = [fitness(g) for g in pop]
        seen.extend(scores)
    assert len(seen)==80
    return min(seen)[1]


def blind(train, index):
    return [search(train, 83911+index, method) for method in (False,True)]


def evaluate(groups, detail=False):
    units = [Unit(g) for g in groups]
    total = sum(u.n for u in units)
    # All 2*fold winners fixed before any outer score. The cache stores only
    # within-unit lengths. Fitness never sees the Unit for its own outer fold.
    winners = [blind(units[:i]+units[i+1:], i) for i in range(len(units))]
    savings = []
    totals = [0, PRICE, PRICE]
    if detail:
        print("unit events B evolution random bytes, net bits/event vs B vs random, genomes hex")
    for i,(u,(e,r)) in enumerate(zip(units,winners)):
        baseline = block_cost(u.streams,"B")//8
        ne,nr = u.verify(e),u.verify(r)
        d = 8*(baseline-ne)/u.n-8*PRICE/total, 8*(nr-ne)/u.n
        savings.append(d)
        totals = [a+b for a,b in zip(totals,(baseline,ne,nr))]
        if detail:
            print(i,u.n,baseline,ne,nr,*(f"{x:+.6f}" for x in d),bytes(e).hex(),bytes(r).hex())
    m = [mean(x) for x in zip(*savings)]
    wins = sum(min(d)>0 for d in savings)
    # Charge the language again across the retained points in every deletion.
    leave = []
    for i in range(len(units)):
        keep = savings[:i]+savings[i+1:]
        a,b = map(mean,zip(*keep))
        a += 8*PRICE/total-8*PRICE/(total-units[i].n)
        leave.append(min(a,b))
    if detail:
        print("decoder bytes",PRICE,"B evolution random total bytes",*totals)
        print("leave one test unit out",*(f"{x:+.6f}" for x in leave))
    return [min(m), *m, totals[0]-totals[1], totals[2]-totals[1],wins,min(leave)]

def check():
    rng = Random(5610)
    demo = [[(0,0),(0,0),(0,1),(1024,1),(2**40,0)],[(1,1)]]
    demo += [sorted((rng.randrange(14000),rng.randrange(2)) for _ in range(73)) for _ in range(4)]
    unit = Unit(demo)
    for _ in range(220):
        unit.verify(draw(rng))
    print("220 exact decodes and analytic length checks on artificial extremes and ties")
    test = [Unit([s]) for s in demo]
    def choose(examples, i):
        return blind(examples[:i]+examples[i+1:], i)
    for i in range(len(test)):
        old = choose(test,i)
        altered = list(test)
        altered[i] = Unit([[(1,1)]])
        assert old == choose(altered,i)
    print("all six outer substitutions preserve both winners")


def load(path):
    source,repeated = series(path)
    raw = [v for k,v in sorted(source.items()) if k not in repeated]
    merged = [s for k,v in sorted(source.items()) if k in repeated for s in v]
    assert len(raw)==9 and len(repeated)==4
    return [merged]+raw


def report(name, row):
    print(name, *(f"{v:+.7f}" if isinstance(v,float) else v for v in row),flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('check','controls','calibrate','real'))
    p.add_argument('csv',nargs='?',type=Path)
    p.add_argument('cache',nargs='?',type=Path)
    p.add_argument('part',nargs='?',type=int,default=0)
    p.add_argument('parts',nargs='?',type=int,default=1)
    args = p.parse_args()
    if args.stage == 'check':
        return check()
    groups = load(args.csv)
    cache = args.cache
    cache.mkdir(parents=True, exist_ok=True)
    source = hashlib.sha256(b''.join((HERE/name).read_bytes().replace(b'\r\n',b'\n')
                            for name in ('ev_search.py','ev_wire.py'))).hexdigest()
    print("min, vs B, vs random (bpe), vs B and vs random bytes, wins, worst deletion")
    if args.stage == 'controls':
        for seed in SEEDS[args.part::args.parts]:
            rng = Random(seed)
            art = [[synthetic(len(s),rng.randrange(2**48),seed>300) for s in group] for group in groups]
            data = evaluate(art)
            with (cache/f"{seed}.json").open('x') as f:
                json.dump([source,seed,data], f)
            report(seed,data)
        return
    neg,pos = [],[]
    for seed in SEEDS:
        signature,key,result = json.loads((cache/f"{seed}.json").read_text())
        assert signature==source and key==seed
        if args.stage == 'calibrate':
            report(seed,result)
        (pos if seed>300 else neg).append(result[0])
    above = sum(x>max(neg) for x in pos)
    sensitive = above>=8 and median(pos)>max(neg)
    report("negative min median max", [min(neg),median(neg),max(neg)])
    report("positive min median max", [min(pos),median(pos),max(pos)])
    print("above",above,"sensitive",sensitive)
    if args.stage != 'real':
        return
    real = evaluate(groups,detail=True)
    assert sum(block_cost(g,'B')//8 for g in groups) == 26642-3*4
    report("real",real)
    v,db,dr,nb,nr,w,lo = real
    rank = (1+sum(x>=v for x in neg))/20
    passes = v>=.10 and min(nb,nr)>0 and w>=8 and lo>0 and sensitive and v>max(neg)
    print("rank", rank,"three-way diagnostic",min(1.,3*rank))
    if v>0:
        subset = evaluate(groups[1:])
        report("recurring group removed and training redone",subset)
        passes = passes and subset[0]>0
    print("passes", passes)


if __name__ == '__main__':
    main()
