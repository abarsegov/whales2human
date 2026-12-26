"""AS-03 and AS-04. Causal codes conditional on the other tag. Output aggregates only."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
import gzip
import hashlib
from pathlib import Path
from statistics import mean
import sys

from anonymous_check import size
from anonymous_encode import program_charge

FULL = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
CACHE = '67c53d850e775ef1b0c1bff77d2eb1320693550059e60744b0c4e3e79a385526'
# The first clock runs ahead of the second. Endpoints use local seconds.
PAIRS = [('119a','119b',1870170,33440,31580),
         ('078a','078c',2466840,35570,16346),
         ('090a','090b',1449720,36851,32480),
         ('091a','091b',2011470,31520,29540)]


def read(path):
    names = {}
    for a,b,*_ in PAIRS:
        for tag in (a,b):
            year = 14 if tag.startswith('119') else 15
            names[f'"sw{year}_{tag}"'.encode()] = tag
    times = defaultdict(set)
    cache = path.suffix == '.gz'
    digest = hashlib.sha256()
    with (gzip.open if cache else open)(path,'rb') as f:
        for line in f:
            digest.update(line)
            fields = line.split()
            if len(fields)==4 and fields[2] in names:
                times[names[fields[2]]].add(round(Decimal(fields[1].decode())*10**9))
    assert digest.hexdigest() == (CACHE if cache else FULL)
    assert sum(map(len,times.values())) == 225059
    jobs = []
    for a,b,delta,end_a,end_b in PAIRS:
        lo = max(delta,6444000 if a=='091a' else 0)
        hi = min(end_a*1000,end_b*1000+delta)
        def stream(tag, offset):
            stamps = sorted(t//1000000+offset for t in times[tag])
            return [t-lo for t in stamps if lo <= t < hi]
        x,y = stream(a,0),stream(b,delta)
        assert min(len(x),len(y)) > 3
        jobs.extend([(a,x,y),(b,y,x)])
    return jobs

def compress(job):
    tag,x,y,tests = job
    return tag,len(x)-1,[size(x,y,m,lag) for m,lag in tests]


def main(path,mode,workers):
    jobs = read(path)
    tests = {'archive':[('A',0),('B',0),('C',0)],
             'delay':[('B',0),('C',0),('C',4000),('C',60000)]}[mode]
    print('target gaps packet bytes',tests,'B-C bits/gap')
    with ProcessPoolExecutor(max_workers=workers) as pool:
        records = list(pool.map(compress,[(*item,tests) for item in jobs]))
    gains = []
    n = 0
    for tag,gaps,lengths in records:
        b,c = lengths[-2:] if mode=='archive' else lengths[:2]
        g = 8*(b-c)/gaps
        gains.append(g)
        n += gaps
        print(tag,gaps,*lengths,f'{g:+.8f}')
    for i in range(0,len(records),2):
        print('date',records[i][0][:3],f'{mean(gains[i:i+2]):+.8f}')
    print('gaps',n,'gross mean',f'{mean(gains):+.8f}')
    if mode=='archive':
        price = program_charge()
        print('shared description bytes',price,'net mean',f'{mean(gains)-8*price/n:+.8f}')
        for i in (0,1):
            a,b,c = [sum(col) for col in zip(*(r[2] for r in records[i::2]))]
            print('direction',i,'A B C gross net bytes',a,b,c,b-c,b-c-price)
    else:
        print('drop 119 and 090',f'{mean(gains[2:4]+gains[6:8]):+.8f}')
        for i in (2,3):
            old = [8*(v[0]-v[i])/m for _,m,v in records]
            print('delay',tests[i][1],'B-delayed',f'{mean(old):+.8f}',
                  'delayed-C',f'{mean(gains)-mean(old):+.8f}')


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 2)
