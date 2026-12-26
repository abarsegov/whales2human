"""Exact reference for the S05 missing-onset sensitivity in #3665."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omission_check import joint, tails

SHA = 'b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625'


def runs(path):
    if sha256(Path(path).read_bytes()).hexdigest()!=SHA:
        raise ValueError('expected S05 supplement 1')
    raw = defaultdict(list)
    with ZipFile(path) as f:
        shared = [''.join(x.itertext()) for x in ET.fromstring(f.read('xl/sharedStrings.xml'))]
        for _,row in ET.iterparse(f.open('xl/worksheets/sheet1.xml')):
            if row.tag.split('}')[-1]!='row' or int(row.attrib['r'])<3:
                continue
            index = int(row.attrib['r'])
            cells = {x.attrib['r']:x for x in row.findall('{*}c')}
            a,d = (cells[k+str(index)] for k in 'AD')
            label = a.findtext('{*}v')
            if a.get('t')=='s':
                label = shared[int(label)]
            raw[label].append((Decimal(d.findtext('{*}v')),index))
            row.clear()
    n = sum(map(len,raw.values()))
    decimals = max(-t.as_tuple().exponent for seq in raw.values() for t,_ in seq)
    unit = 10**decimals
    ends = []
    for rec,seq in sorted(raw.items()):
        ts = [int(F(t)*unit) for t,_ in sorted(seq)]
        left = 0
        for right in range(1,len(ts)):
            if ts[right]-ts[right-1]>60*unit:
                ends.append((rec,ts[left:right]))
                left = right
    print('onsets recordings internalEnds short',n,len(raw),len(ends),sum(len(v)<7 for _,v in ends))
    assert (n,len(raw),len(ends))==(5731,17,12)
    chosen = [(k,v) for k,v in ends if len(v)>=7]
    assert len(chosen)==11 and min(len(v) for _,v in chosen)>=9
    assert sorted(Counter(k for k,_ in chosen).values())==[1,1,1,4,4]
    return chosen,60*unit


def score(a,b):
    # Twice the pair credit when the later value b is compared with a.
    return 1+(b>a)-(b<a)


def compare(seq,drop):
    v = [t for j,t in enumerate(reversed(seq[-9:])) if j not in drop][:7][::-1]
    g = [b-a for a,b in zip(v,v[1:])]
    a,b = g[:3],g[3:]
    return tuple(score(f(a),f(b)) for f in (sum,lambda x:x[-1],lambda x:sorted(x)[1]))


def reproduce(path):
    chosen,limit = runs(path)
    for name,drop,expected in [('original',(),(6,6,6)),('earlier',(0,),(5,8,8)),
                               ('missing',(1,),(8,9,10)),('earlyOnly',(4,),(6,2,5)),
                               ('both',(1,5),(6,7,8))]:
        result = [compare(v,drop) for _,v in chosen]
        sums = tuple(F(sum(col),2) for col in zip(*result))
        print(name,'span last median',*sums)
        assert sums==expected
    g = [(k,tuple(y-x for x,y in zip(s[-9:],s[-8:]))) for k,s in chosen]
    print('observed final merge creates break',sum(z[-1]+z[-2]>limit for _,z in g))
    return g,limit


def med(a,b,c):
    return a+b+c-min(a,b,c)-max(a,b,c)


def votes(g):
    u,v,w,x,y,z,t = g
    return (score(med(v,w,x),med(y,z,t)),score(med(u,v,w),med(x,y,z+t)))


def distribution(counters,fn):
    dist = {0:F(1)}
    for c in counters:
        step = Counter()
        for pair,n in c.items():
            step[fn(*pair)] += n
        total = sum(step.values())
        new = defaultdict(F)
        for left,weight in dist.items():
            for right,n in step.items():
                new[left+right] += weight*F(n,total)
        dist = new
    assert sum(dist.values())==1
    return dist


def mean(c,fn):
    return F(sum(fn(*k)*n for k,n in c.items()),2*sum(c.values()))


def describe(label,counters):
    obs = sum(mean(c,lambda a,b:a) for c in counters)
    merged = sum(mean(c,lambda a,b:b) for c in counters)
    tail = sum(p for k,p in distribution(counters,lambda a,b:b).items() if k>=20)
    delta = sum(p for k,p in distribution(counters,lambda a,b:b-a).items() if k>=8)
    assert (tail,delta)==tails(counters)
    print(label,'meanClean meanMerged P10 Pgain4',
          *(f'{float(v):.8f}' for v in (obs,merged,tail,delta)))
    return tail,delta


def primary(groups):
    counters = []
    for _,g in groups:
        c = Counter(votes(p) for p in permutations(g[-7:]))
        assert sum(c.values())==5040 and joint(g[-7:])==c
        counters.append(c)
    check = [votes(g[-7:]) for _,g in groups]
    assert tuple(map(sum,zip(*check)))==(12,20)
    tail,delta = describe('permuted',counters)
    fair = F(12,2048)
    print('primary exact P10',tail)
    print('primary exact Pgain4',delta)
    print('fair',fair,'ratio',f'{float(tail/fair):.6f}','atLeastTwice',tail>=2*fair)
    return counters


def challenges(groups,limit,counters):
    conditioned,rotations,symmetric = [],[],[]
    for _,g in groups:
        z = g[-7:]
        conditioned.append(Counter(votes(p) for p in permutations(z) if p[-1]+p[-2]<=limit))
        rotations.append([votes(z[i:]+z[:i]) for i in range(7)])
        def both(p):
            a,b,c,d,e,f,h,j = p
            return score(med(a,b,c+d),med(e,f,h+j))
        symmetric.append(Counter((0,both(p)) for p in permutations(g)))
        assert sum(symmetric[-1].values())==40320
    lost = [5040-sum(c.values()) for c in conditioned]
    print('permutations creating extra break',sum(lost),'of',5040*len(groups),
          'affected runs',sum(n>0 for n in lost))
    describe('noNewBreak',conditioned)
    describe('separateRotations',list(map(Counter,rotations)))
    shared = [tuple(map(sum,zip(*pairs))) for pairs in zip(*rotations)]
    assert shared[0]==(12,20)
    print('commonRotation merged>=10 gain>=4 of 7',sum(b>=20 for a,b in shared),
          sum(b-a>=8 for a,b in shared))
    dist = distribution(symmetric,lambda a,b:b)
    assert sum(i*p for i,p in dist.items())==len(groups)
    print('bothMerged mean P8',len(groups)/2,
          f'{float(sum(p for i,p in dist.items() if i>=16)):.8f}')
    gains = [mean(c,lambda a,b:b-a) for c in counters]
    for k in sorted({r for r,_ in groups}):
        kept = [gain for (r,_),gain in zip(groups,gains) if r!=k]
        print('omit',k,len(kept),'expected extra wins per ending',f'{float(sum(kept)/len(kept)):.8f}')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('enable assertions')
    groups,limit = reproduce(sys.argv[1])
    challenges(groups,limit,primary(groups))
