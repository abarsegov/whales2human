"""WLA. Population log loss after removing order from all or some inputs."""
from collections import defaultdict
from itertools import permutations, product
from math import exp, expm1, fsum, log
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wla_verify import verify_a, verify_b

LENGTHS = (2,6,8)


def mass_a(x, lag):
    # Each of the 4**lag initial tuples has unit weight.
    return 9**sum(i==j for i,j in zip(x, x[lag:]))


def mass_b(x):
    return 3**sum(x) + 3**(len(x)-sum(x))


def entropy(counts, den):
    assert sum(sum(row) for row in counts.values()) == den
    def terms():
        for row in counts.values():
            row_sum = sum(row)
            for n in row:
                if n:
                    yield n*log(row_sum/n)
    return fsum(terms())/den


def check(x,y):
    assert len(x)==len(y) and all(abs(i-j)<1e-10 for i,j in zip(x,y)), (x,y)


def calc(k, lag, joint):
    n = 8 if joint else 4
    ordered, bag, held, shuffled = (defaultdict(lambda:[0]*n) for _ in range(4))
    same = 0
    for seq in product(range(n), repeat=k+1):
        a = tuple(v//2 for v in seq) if joint else seq
        weight = mass_a(a, lag)
        if joint:
            weight *= mass_b(tuple(v%2 for v in seq))
        x, target = seq[:-1],seq[-1]
        ordered[x][target] += weight
        bag[tuple(sorted(x))][target] += weight
        held[tuple(sorted(x[:-1]))+(x[-1],)][target] += weight
        same += weight*x.count(x[-1])
        if k == 2:
            for observed in permutations(x):
                shuffled[observed][target] += weight
    den = 4**lag * 12**(k+1-lag)
    if joint:
        den *= 2 * 4**(k+1)
    ent = tuple(entropy(x,den) for x in (ordered,bag,held))
    if k==2:
        check((ent[1],), (entropy(shuffled,2*den),))
    return ent+(same/(k*den),)


def chain(k,lag):
    row = calc(k,lag,False)
    check(row, verify_a(k,lag))
    return row


def output(k,row):
    natural, full, latest = row[:3]
    print(k, "ordered/full/fixed perplexity", *(f"{exp(h):.9f}" for h in row[:3]),
          "penalties", *(f"{expm1(v-natural):+.6%}" for v in (full,latest)))


def simple():
    print("A alone, lag 1")
    values = {}
    for k in LENGTHS:
        row = chain(k,1)
        output(k,row)
        print("latest position retained",f"{1/k:.6%}","label retained",f"{row[3]:.6%}")
        values[k] = row
    print("zero fixed-last loss", all(abs(v[2]-v[0])<1e-11 for v in values.values()))
    print("ordered 6 and 8 agree", abs(values[6][0]-values[8][0])<1e-11)
    print("full penalty positive at 2 and 8", all(values[k][1]>values[k][0] for k in (2,8)))
    print("at least 22.7% at 8", expm1(values[8][1]-values[8][0])>=.227)
    print("integer mass, explicit permutations at 2 and independent DP agree")


def binary(k):
    counter = defaultdict(lambda:[0,0])
    for seq in product(range(2),repeat=k+1):
        counter[seq[:-1]][seq[-1]] += mass_b(seq)
    h = entropy(counter, 2*4**(k+1))
    check((h,), (verify_b(k),))
    return h


def together(lag):
    print("Joint A and B, lag",lag)
    for k in range(2,5):
        direct = calc(k,lag,True)[:3]
        check(direct,tuple(x+binary(k) for x in chain(k,lag)[:3]))
    print("Full joint enumeration agrees through four inputs, including common shuffle")
    values = {}
    for k in LENGTHS:
        b = binary(k)
        row = tuple(x+b for x in chain(k,lag)[:3])
        output(k,row)
        values[k] = row
    print(f"ordered change in perplexity from 6 to 8 {expm1(values[8][0]-values[6][0]):+.6%}")
    print("full penalty at 8 positive",values[8][1]>values[8][0])
    print("at 2 fixed-last penalty zero",abs(values[2][2]-values[2][0])<1e-11)
    print("at 8 fixed-last penalty zero",abs(values[8][2]-values[8][0])<1e-11)
    print("at 8 fixed-last penalty positive above 1e-11",values[8][2]-values[8][0]>1e-11)
    print("State aggregation, binomial check and exact masses agree")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    {"simple": simple, "count": lambda:together(1), "delay": lambda:together(2)}[sys.argv[1]]()
