"""AS-05. All bijections including the original pairing under a fixed common clock."""
from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from random import Random
from statistics import mean
import sys

from anonymous_check import make, size
from anonymous_encode import program_charge


def streams(seed, planted):
    x,y = make(seed,'shared')
    if not planted:
        return x,y
    rng = Random(seed)
    x = [1000]
    for _ in range(12000):
        now = x[-1]
        assert now < y[-1]
        short = (now-y[bisect_right(y,now)-1] < 240) != (rng.random() < .1)
        gap = (350 if short else 650) + rng.randint(-35,35)
        factor = 5 if (now//20000)%2 else 3
        x.append(now+gap*factor//4)
    return x,y


def pair(job):
    world,i,j = job
    x,_ = streams(925+i,world)
    _,y = make(925+j,'shared')
    return size(x,y,'B'),size(x,y,'C')


def main(workers):
    ids = tuple(range(4))
    jobs = [(w,i,j) for w in (False,True) for i in ids for j in ids]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        table = dict(zip(jobs,pool.map(pair,jobs)))
    for w in (False,True):
        print('planted',w,'seed B/C packet bytes by side seed 925 to 928')
        for i in ids:
            print(i+925,*(f'{a}/{b}' for a,b in (table[w,i,j] for j in ids)))
        def total(p):
            return sum(a-b for a,b in (table[w,i,j] for i,j in enumerate(p)))
        all_scores = {p:total(p) for p in permutations(ids)}
        true = all_scores[ids]
        swapped = [v for p,v in all_scores.items() if all(i!=j for i,j in enumerate(p))]
        assert len(swapped) == 9
        rank = sum(v>=true for v in all_scores.values())
        print('true gross net',true,true-program_charge(),'at least as good',rank,'of 24')
        print('best wrong',max(v for p,v in all_scores.items() if p!=ids),
              'fully reassigned mean',f'{mean(swapped):.3f}','pass',(rank==1)==w)


if __name__=='__main__':
    main(int(sys.argv[1]) if len(sys.argv)>1 else 2)
