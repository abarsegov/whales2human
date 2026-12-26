"""Checks with arbitrary integers and imposed dependencies. No whale data."""
from bisect import bisect_right
from random import Random
import sys

from anonymous_encode import encode, program_charge
from anonymous_decode import decode


def size(x, y, mode, lag=0):
    packet = encode(x,y,mode,lag)
    assert decode(packet,y,mode,lag) == x
    if len(x) >= 4:
        stop = len(x)//2
        early = y[:bisect_right(y,x[stop-2])]
        assert decode(packet,early,mode,lag,limit=stop) == x[:stop]
    return len(packet)


def check():
    loops = 0
    for x in ([], [0], [0,0], [10,10,10,11,11,12,15,16,17,19,10000000],
              [i*i for i in range(200)], [i*500 for i in range(220)]):
        for y in ([],x,[0,0,1,1,1,9,19,55,100,134000],list(range(0,45000,370))):
            for mode,lag in [('A',0),('B',0),('C',0),('C',4000),('C',60000)]:
                size(x,y,mode,lag)
                loops += 1
    print('round trips',loops,'program bytes',program_charge())


def make(seed, world):
    def scale(g,t):
        if world != 'shared':
            return g
        return g*(5 if (t//20000)%2 else 3)//4
    rng = Random(seed)
    side = Random(seed+100000)
    y = [0]
    while y[-1] < 10000000:
        y.append(y[-1]+scale(side.randint(380,620),y[-1]))
    x = [1000]
    for i in range(12000):
        now = x[-1]
        assert now < y[-1]
        if world == 'planted':
            short = (now-y[bisect_right(y,now)-1] < 240) != (rng.random() < .1)
        else:
            short = rng.random() < .5
        gap = (350 if short else 650) + rng.randint(-35,35)
        x.append(now+scale(gap,now))
    return x,y


def synthetic():
    print('world seed B C bytes saved')
    ok = True
    for world in ('null','shared','planted'):
        gains = []
        for seed in range(721,725):
            x,y = make(seed,world)
            b,c = [size(x,y,m) for m in ('B','C')]
            gains.append(b-c)
            print(world,seed,b,c,b-c)
        net = sum(gains)-program_charge()
        passed = net>0 and min(gains)>0 if world == 'planted' else net<=0
        ok &= passed
        print(world,'gross',sum(gains),'net',net,'pass',passed)
    print('qualified',ok)


if __name__ == '__main__':
    {'check':check,'simulate':synthetic}[sys.argv[1]]()
