"""PI-01. Necessary conditions for any paired interruption under free alignment."""
from collections import defaultdict
import hashlib
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_paired_entry

PIN = '8644b6e420129c05e54267aa0abc793395aa7fab'
STAGES = ('stable','B_copy','near','A_copy','role','pulse')
SIDES = ('focal_only','companion_only','both')


def source(folder):
    path = folder/'paired_interruption.py'
    data = path.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==PIN
    sys.path.insert(0,str(folder.resolve()))
    import paired_interruption as m
    assert Path(m.__file__).resolve()==path.resolve()
    return m


def role(b,a):
    return (a.focal==1-b.focal and bool(b.role) and bool(a.role) and b.role!=a.role)


def candidate(b,excerpt,period,free):
    # Never skip a start just because it cannot be a qualifying entrant.
    r = next((r for r in excerpt if r.start>b.times[2]),None)
    if r is None:
        return None
    lo,hi = (.030,.300) if free else (period,period)
    h = r.start-b.times[2]
    if max(lo,h+.005-1e-9)<=min(hi,h+.025+1e-9):
        return r
    return None


def sweep(m,left,right,free):
    rows = defaultdict(list)
    for r in left+right:
        rows[r.tag,r.rec].append(r)
    def excerpt(r):
        return rows[r.tag,r.rec]
    total = [0]*9
    native = 0
    for b in left:
        period = m.prefix_period(b)
        if period is None:
            continue
        top = 0
        focal = candidate(b,excerpt(b),period,free)
        native += int(focal is not None)
        sides = set()
        for other in right:
            if other.focal!=0 or not m.similar(b,other,2):
                continue
            top = max(top,1)
            remote = candidate(other,excerpt(other),period,free)
            for k,(x,y,a) in enumerate(((b,other,focal),(other,b,remote))):
                if a is None:
                    continue
                top = max(top,2)
                sides.add(k)
                for copy in excerpt(y):
                    if not m.similar(a,copy,2):
                        continue
                    # A matching prefix alone is intentionally allowed even if
                    # it belongs to B itself. The role check excludes this.
                    top = max(top,3)
                    if not (role(x,a) and role(y,copy)):
                        continue
                    top = max(top,4)
                    if m.split_sources(x,a,y,copy):
                        top = 5
        for j in range(top+1):
            total[j] += 1
        if sides:
            total[8 if len(sides)==2 else 6+next(iter(sides))] += 1
    assert total[2]==sum(total[6:])
    assert all(a>=b for a,b in zip(total[:5],total[1:6]))
    return total,native


def synthetic(m):
    from dataclasses import replace
    def row(line,tag,onset,focal,role,pulse,gap=.1):
        return m.Row(line,tag,'r',role,focal,onset,None,3,(gap,gap),
                     (onset,onset+gap,onset+2*gap),(pulse,)*4)
    b = row(2,'x',0.,1,'b',3.)
    a = row(3,'x',.55,0,'a',4.,.08)
    d = row(4,'y',10.,0,'b',3.)
    f = row(5,'y',10.28,1,'a',4.,.08)
    good = [1,1,1,1,1,1,0,1,0]
    assert sweep(m,[b,a],[d,f],False)==(good,0)
    assert sweep(m,[b,replace(a,focal=None)],[d,f],False)[0]==[1,1,1,1,0,0,0,1,0]
    early = row(6,'y',10.21,1,'a',4.,.08)
    assert sweep(m,[b,a],[d,early,f],False)[0]==[1,1,0,0,0,0,0,0,0]
    # The wider projection also needs to respect first-entry precedence.
    assert sweep(m,[b,a],[d,early,f],True)[0]==good


def main(folder,file):
    if not __debug__:
        raise ValueError('assertions required')
    m = source(folder)
    synthetic(m)
    streams = m.read(file)
    print('synthetic checks passed')
    print('date',*STAGES,*SIDES,'native_before_link')
    for free in (False,True):
        print('projection','free' if free else 'original')
        counts = {}
        for date,(x,y) in m.DATES.items():
            u,a = sweep(m,streams[x],streams[y],free)
            v,b = sweep(m,streams[y],streams[x],free)
            counts[date] = tuple(i+j for i,j in zip(u,v))
            if not free:
                assert a+b==0
            print(date,*counts[date],a+b)
        assert [r[0] for r in counts.values()]==[34,37,53,75,17]
        other = check_paired_entry.counts(file,free)
        assert counts==other,(counts,other)
        print('separate Decimal enumeration agrees')
        first = None
        for k,name in enumerate(STAGES):
            by = [r[k] for r in counts.values()]
            n,days = sum(by),sum(v>0 for v in by)
            small = n<10 or days<3
            if small and first is None:
                first = name
            print('stage',name,n,'dates',days,'insufficient',small)
        print('first insufficient',first)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
