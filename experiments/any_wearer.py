"""AW-01. python -I any_wearer.py S19A.csv"""
from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha1
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from statistics import mean
import sys

if not __debug__:
    raise RuntimeError('Use assertions')
SOURCE = Path(__file__).resolve().parent/'coda-boundary/score.py'
data = SOURCE.read_bytes()
assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='c0147e965e364e4e99da54a1b128ab82da239fc4'
spec = spec_from_file_location('parent',SOURCE)
p = module_from_spec(spec)
sys.modules[spec.name] = p
spec.loader.exec_module(p)
U = p.SEC


def baseline(path):
    calls = p.read(path)
    cases = p.gather(calls)
    rows = p.score(cases,calls)
    for (label,tags),expected in zip(p.PANELS,[(163,79,46,-.011),(37,25,11,-14.973)]):
        block = [r for r in rows if r['tag'] in tags]
        counts = (len(block),sum(r['y'] for r in block),sum(r['flag'] for r in block),round(p.gain(block),3))
        print(label,'parent n / first / flags / gain pct',*counts)
        assert counts==expected
    assert len({c.a.row for c in cases})==len(cases)
    return cases,calls


def observe(cases,calls):
    seq = p.group(calls,lambda r:r.rec)
    disputed = p.disputes(calls)
    info = {}
    for case in cases:
        a = case.a
        t = a.end
        rec = seq[a.rec]
        limit = (p.RELEASE.get(a.tag,10**9)-30)*U
        ok = t+5*U<limit
        covered = any(t+5*U<r.start<=t+10*U and not r.released for r in rec)
        inside = [r for r in rec if t+U//10<r.start<=t+5*U]
        starts = Counter(r.start for r in inside)
        voice = [r for r in inside if r.role==1]
        valid = sorted((r for r in voice if not r.released and r.row not in disputed),
                       key=lambda r:(r.start,r.row))
        if not ok:
            state = 'release'
        elif valid:
            state = 'covered yes' if covered else 'early evidence only'
        elif voice:
            state = 'uncertain'
        elif covered:
            state = 'covered no'
        else:
            state = 'no follow-up'
        assert not case.y or case.target in valid
        info[a.row] = (state,tuple(r.row for r in valid),any(starts[r.start]>1 for r in valid))
    return info


def recount(cases,calls,info):
    # Invert the join. Each eligible B is apportioned to every source window that contains it.
    by = p.group(cases,lambda c:c.a.rec)
    rows = defaultdict(set)
    uncertain = set()
    anchor = set()
    disputes = p.disputes(calls)
    for rec,group in by.items():
        order = sorted(group,key=lambda c:c.a.end)
        ts = [c.a.end for c in order]
        for r in calls:
            if r.rec!=rec:
                continue
            left = bisect_left(ts,r.start-10*U)
            mid = bisect_left(ts,r.start-5*U)
            right = bisect_left(ts,r.start-U//10)
            if not r.released:
                anchor.update(c.a.row for c in order[left:mid])
            if r.role==1:
                for c in order[mid:right]:
                    if r.released or r.row in disputes:
                        uncertain.add(c.a.row)
                    else:
                        rows[c.a.row].add(r.row)
    for c in cases:
        k = c.a.row
        state,ids,_ = info[k]
        assert rows[k]==set(ids)
        if c.tag in p.RELEASE and c.a.end>=(p.RELEASE[c.tag]-35)*U:
            assert state=='release'
        elif rows[k]:
            assert state==('covered yes' if k in anchor else 'early evidence only')
        elif k in uncertain:
            assert state=='uncertain'
        else:
            assert state==('covered no' if k in anchor else 'no follow-up')
    print('inverted interval check passed')


def show(cases,info):
    for label,tags in p.PANELS:
        group = [c for c in cases if c.tag in tags]
        states = Counter(info[c.a.row][0] for c in group)
        IDs = [info[c.a.row][1] for c in group if info[c.a.row][1]]
        good = states['covered yes']+states['early evidence only']
        print(label,'status',dict(sorted(states.items())))
        print('any definite / upper / extra after intervening / tied B windows',
              good,len(group)-states['covered no'],
              sum(not c.y and info[c.a.row][0] in ('covered yes','early evidence only') for c in group),
              sum(info[c.a.row][2] for c in group))
        print('all B membership / unique / first valid B per window / unique first',
              sum(map(len,IDs)),len({i for ids in IDs for i in ids}),len(IDs),len({ids[0] for ids in IDs}))


def evaluate(cases,calls,outcome,title):
    rows = p.score(cases,calls,outcome)
    reports = []
    print(title,'per date n / yes / flags / Brier base and augmented')
    for name,tags in p.PANELS:
        b = [r for r in rows if r['tag'] in tags]
        if not b:
            print(name,'no cases')
            reports.append({})
            continue
        by = p.group(b,lambda r:r['tag'])
        means = []
        for tag,z in by.items():
            means.append(mean(r['base']-r['between'] for r in z))
            print(tag,len(z),sum(r['y'] for r in z),sum(r['flag'] for r in z),
                  f"{p.equal(z,'base'):.6f}",f"{p.equal(z,'between'):.6f}")
        moved = [r for r in b if r['shift'] is not None]
        shift = [p.equal(moved,k) for k in ['between','shift']] if moved else [None,None]
        drops = [p.gain([r for r in b if r['tag']!=tag]) for tag in by] if len(by)>1 else []
        stats = dict(gain=p.gain(b),inside=p.gain(b,'inside'),supported=p.supported(b),
                     positive=sum(m>0 for m in means),dates=len(by),
                     beats_shift=bool(moved) and shift[0]<shift[1])
        print(name,'n y flags',len(b),sum(r['y'] for r in b),sum(r['flag'] for r in b),stats)
        print('base / augmented / shift support, actual, shifted / drop range pct',
              p.equal(b,'base'),p.equal(b,'between'),len(moved),*shift,
              *( [min(drops),max(drops)] if drops else []))
        reports.append(stats)
    slope = p.slope(cases,calls,outcome)
    rest = tuple(t for t in p.DEV if t!='061b')
    refit = p.score([c for c in cases if c.tag!='061b'],calls,outcome,dev=rest)
    scores = [p.gain([r for r in refit if r['tag'] in tags]) for _,tags in p.PANELS]
    print('slope / gains without 061b / parent rule',slope,*scores,
          p.verdict(*reports,slope,scores[0]))


def main(path):
    cases,calls = baseline(path)
    info = observe(cases,calls)
    recount(cases,calls,info)
    show(cases,info)
    for primary in (True,False):
        ok = ['covered yes','covered no']
        if not primary:
            ok.append('early evidence only')
        kept = [c for c in cases if info[c.a.row][0] in ok]
        def any_b(c):
            return int(bool(info[c.a.row][1]))
        for label,tags in p.PANELS:
            after = [c for c in kept if c.tag in tags and not c.y]
            new = [info[c.a.row][1][0] for c in after if any_b(c)]
            print('primary',primary,label,'intervening cases / later B / unique later B',
                  len(after),len(new),len(set(new)))
        if primary:
            evaluate(kept,calls,lambda c:c.y,'B first same support')
        evaluate(kept,calls,any_b,'any B primary' if primary else 'any B add definite positives')


if __name__=='__main__':
    main(Path(sys.argv[1]))
