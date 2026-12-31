"""FL172. Conditional inspection counts and a second annotation on the same tags."""
from bisect import bisect_left, bisect_right
from collections import Counter,defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha1,sha256
from itertools import accumulate
from pathlib import Path
from types import SimpleNamespace
import csv,io,subprocess,sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bounds import setup,grid,extreme


def known_faults():
    b = subprocess.check_output(['git','show','78a081996c67239df27178f3bed317eab64bed8d:experiments/s19a-rows/rows.csv'],
                                cwd=Path(__file__).resolve().parents[2])
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='7138223b62b4a8869ad4e5764afc3c8036bdc17a'
    return {int(v['line']) for v in csv.DictReader(io.StringIO(b.decode()))}


def annotation(path):
    src = path.read_bytes()
    assert sha256(src).hexdigest()=='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
    records = defaultdict(list)
    all_tags = set()
    invalid = Counter()
    for r in csv.DictReader(io.StringIO(src.decode())):
        tag = r['REC'].split('_')[0][:6][2:]
        all_tags.add(tag)
        if tag not in {'061b','085a','103a'} or D(r['Whale'] or '0')!=1:
            continue
        n = int(D(r['nClicks']))
        gaps = [D(r.get('ICI'+str(i)) or '0') for i in range(1,n)]
        if n<1 or any(g<=0 or not g.is_finite() for g in gaps):
            invalid[tag]+=1
            continue
        t = D(r['TsTo'])
        marks = tuple(accumulate([1000*t]+[1000*x for x in gaps]))
        assert marks==tuple(1000*(t+sum(gaps[:j])) for j in range(n))
        records[tag].append(marks)
    assert {'061b','085a'}<=all_tags and '103a' not in all_tags
    out = {}
    for tag,items in records.items():
        items.sort()
        out[tag] = SimpleNamespace(rows=items,first=[t[0] for t in items],
                                   marks=sorted(t for r in items for t in r))
    assert set(out)=={'061b','085a'}
    print('S01 invalid wearer rows on available tags',sorted(invalid.items()))
    return out


def compare(c,marks,data,tol):
    if c.tag not in data:
        return 'no_view',False
    s = data[c.tag]
    n = len(marks)
    x = [r for r in s.rows if len(r)>=n and all(abs(a-b)<=tol for a,b in zip(r,marks))]
    i,j = bisect_left(s.first,marks[0]-tol),bisect_right(s.first,marks[0]+tol)
    y = [r for r in s.rows[i:j] if len(r)>=n and max(abs(r[k]-marks[k]) for k in range(n))<=tol]
    assert x==y
    if len(x)!=1:
        return ('ambiguous' if x else 'unmatched'),False
    r = x[0]
    anchor = r[n-1]
    extra = bisect_right(s.marks,anchor+2)<bisect_right(s.marks,anchor+550)
    assert extra==any(anchor+2<t<=anchor+550 for t in s.marks)
    return ('equal' if len(r)==n else 'longer_in' if r[n]-anchor<=550 else 'longer_later'),extra


def certificate(p,start,sign,moves):
    # Largest removed adverse sum at each exact number of confirmed endpoints.
    dp = [F(0)]
    for value,c,_ in sorted(moves,key=lambda x:x[1].b):
        dp = [F(0)]+[max(dp[i],dp[i-1]+value) for i in range(1,len(dp))]+[dp[-1]+value]
    end = start+sign*dp[-1]
    curve = [end-sign*v for v in dp]
    assert curve==[start+sign*sum(x[0] for x in moves[k:]) for k in range(len(moves)+1)]
    k = next(i for i,x in enumerate(curve) if sign*x<=0)
    assert k>0
    print('minimum confirmed noncontinuations',k,'previous then attained',p.fmt(curve[k-1]),p.fmt(curve[k]))
    decisive = {c for v,c,_ in moves if sign*end-v<=0}
    print('individually sufficient by group',sorted(Counter(c.group for c in decisive).items()),
          'historical S19A CSV lines',*sorted(c.b for c in decisive))
    return decisive


def run(p,panels,args,data,faults):
    calls = args[0]
    for label,cases in panels.items():
        start = p.tally(cases)[0]
        sign = -1 if start>0 else 1
        opts = grid(p,cases,*args)
        moves = extreme(p,cases,opts,sign)
        assert set(c for _,c,_ in moves)==set(opts)
        print(label,'eligible',len(opts),'fault list hits on distinct B / A',
              len({c.b for c in opts}&faults),len({c.a for c in opts}&faults))
        decisive = certificate(p,start,sign,moves)
        for tol in (2,1):
            counts,extras,equal = Counter(),Counter(),set()
            for c in opts:
                status,extra = compare(c,calls[c.b][-1],data,tol)
                counts[c.tag,status]+=1
                if extra:
                    extras[c.tag]+=1
                if status=='equal':
                    equal.add(c)
            print('tolerance',tol,sorted(counts.items()),'any later mark',sorted(extras.items()))
            if tol==2:
                rem = start+sign*sum(v for v,c,_ in moves if c not in equal)
                print('equal and individually sufficient',len(decisive&equal),
                      'hypothetical if all equal endings confirmed',p.fmt(rem))


if __name__=='__main__':
    file,source,second = map(Path,sys.argv[1:])
    run(*setup(file,source),annotation(second),known_faults())
