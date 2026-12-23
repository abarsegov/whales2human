"""LP-01. python -IB listener_ranks.py PATH_TO_AMENDED_LISTENER_PLAN_DIRECTORY"""
from collections import defaultdict
from csv import DictReader
from hashlib import sha1
from math import sqrt
from pathlib import Path
import sys

# Git blob IDs at yesetsissenov/whales2human 92c6f0b34739f147d1903b5ce64f2dc6bc4b0701.
PIN = {'power.csv':'4b79ad98239dc109abc8251e1819438b09f5fc43',
       'power.txt':'5dc4e2dd0a15ede7c10c037d6eafab08dfe5c314',
       'plan.md':'5c75e4ee028e945a52c16649a5d4c1701b43154c'}


def read(root,filename):
    b = (root/filename).read_bytes()
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==PIN[filename]
    return b.decode('utf8').splitlines()


def wilson(k,n):
    z = 1.959963984540054
    p = k/n
    mid,delta = p+z*z/(2*n), z*sqrt(p*(1-p)/n+z*z/(4*n*n))
    return tuple((mid+v)/(1+z*z/n) for v in (-delta,delta))


def collect(root):
    out = defaultdict(list)
    for r in DictReader(read(root,'power.csv')):
        world,copies = r['world'],int(r['copies'])
        new = world.startswith('new ')
        assert copies in (199,999)
        dates,moments = int(r['dates']),int(r['moments'])
        assert 1<=dates and moments>0
        if new:
            assert dates==int(world[4:].split(',')[0])
        else:
            assert dates<=13
        a,k,s,t,b,bc,bs,btc = (int(r[c]) if r[c] else None for c in
            ('all_main','all_control','all_second','all_second_control',
             'without_main','without_control','without_second','without_second_control'))
        assert all(1<=j<=copies+1 for j in (a,k,s,t))
        for j in (b,bc,bs,btc):
            assert (j is None if new else j is not None and 1<=j<=copies+1)
        def hits(j):
            return dates>=11 and 20*j<=copies+1
        ab = hits(a) and (new or hits(b))
        sb = hits(s) and (new or hits(bs))
        out[world,copies].append(dict(i=int(r['trial']),d=dates,m=moments,
            A=hits(a),B=None if new else hits(b),K=hits(k),
            lead=ab and a<k,loss=ab and a>=k,tie=ab and a==k,old=ab and a>=t,
            S=hits(s),T=None if new else hits(bs),second=sb and s<t,
            cost=sb and s>=t,stie=sb and s==t))
    return out


def printed(root):
    rows = {}
    for line in read(root,'power.txt')[1:]:
        if not line.strip():
            continue
        left,right = line.split('|')
        key,copies,n,*fields = left.rsplit(None,7)
        label = key.strip(),int(copies)
        assert label not in rows
        rows[label] = int(n),fields+right.split()
    return rows


def count(trials,key):
    hits = [r[key] for r in trials]
    if hits[0] is None:
        assert all(t is None for t in hits)
        return None
    return sum(hits)


def audit(root):
    read(root,'plan.md')
    out = collect(root)
    rates = printed(root)
    assert len(out)==25 and sum(map(len,out.values()))==4960 and out.keys()==rates.keys()
    checks,bad,lower = 0,[],{}
    short = []
    print('world | copies n date-range moment-range | A B K lead lost ties S T second lost ties | lead and second Wilson 95%')
    for (w,c),trials in out.items():
        n = len(trials)
        expected,fields = rates[w,c]
        assert expected==n and sorted(r['i'] for r in trials)==list(range(1,n+1))
        assert len(fields)==8
        if w.startswith('state 30 s,'):
            short += trials
        for key,txt in zip(('A','B','K','lead','loss','S','T','second'),fields):
            k = count(trials,key)
            if k is None:
                assert txt=='-'
                continue
            checks += 1
            if abs(100*k/n-float(txt))>.050000001:
                bad.append((w,c,key,k,n,txt))
        def span(code):
            vals = [r[code] for r in trials]
            return f'{min(vals)}-{max(vals)}'
        intervals = []
        for key in ('lead','second'):
            lo,hi = wilson(count(trials,key),n)
            intervals.append(f'{100*lo:.2f}..{100*hi:.2f}')
            if key=='second' and w in ('new 20, 1 in 5','new 24, 1 in 5'):
                lower[w] = lo
        print(w,'|',c,n,span('d'),span('m'),'|',
              *(count(trials,k) for k in 'A B K lead loss tie S T second cost stie'.split()),
              '|',*intervals)
    print('rows',sum(map(len,out.values())),'checks',checks,'mismatches',bad)
    print('short shared-state AB, eliminated, ties, old-control eliminations',
          count(short,'lead')+count(short,'loss'),count(short,'loss'),count(short,'tie'),count(short,'old'))
    print('date gate not run',sum(r['d']<11 for rows in out.values() for r in rows))
    assert len(lower)==2
    print('decision frequencies',not bad,'both lower bounds >= .80',min(lower.values())>=.8)


if __name__=='__main__':
    audit(Path(sys.argv[1]))
