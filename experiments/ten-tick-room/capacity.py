"""FL174. Temporal support, with no S06 or movement inputs."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha1,sha256
from math import ceil
from pathlib import Path
import csv,io,subprocess,sys

GROUPS = [('119a','119b',-1870161,8,5),('078c','078a',2466838,3,1),
          ('090a','090b',-1449715,64,24)]
BASE = '78a081996c67239df27178f3bed317eab64bed8d'


@dataclass(frozen=True)
class Row:
    line: int
    start: D
    gaps: tuple
    wearer: bool
    other: bool

    @property
    def end(self):
        return self.start+sum(self.gaps)

    @property
    def slow(self):
        return self.gaps[1]>self.gaps[0]


def rows(path):
    buf = path.read_bytes()
    assert sha256(buf).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    result = defaultdict(list)
    for i,r in enumerate(csv.DictReader(io.StringIO(buf.decode())),2):
        tag = r['Tag'][2:]
        n = int(r['nClicks'])
        if not 3<=n<=41:
            continue
        gaps = tuple(D(r[f'ICI{k}'] or 0)*1000 for k in range(1,n))
        if not all(g.is_finite() and g>0 for g in gaps):
            continue
        f,w = r['Focal'],D(r['Whale'] or '0')
        result[tag].append(Row(i,1000*D(r['TsTo']),gaps,f=='1.0' and w==1,f=='0.0' and w>1))
    return result


def exclusions():
    def read(path,pin):
        raw = subprocess.check_output(['git','show',BASE+':'+path],cwd=Path(__file__).resolve().parents[2])
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin
        return csv.DictReader(io.StringIO(raw.decode()))
    faults = {int(r['line']) for r in read('experiments/s19a-rows/rows.csv','7138223b62b4a8869ad4e5764afc3c8036bdc17a')}
    shared = set()
    for r in read('tools/shared-clicks.csv','ba595c1890613f6619598b8293ba375d1e04f14f'):
        if r['table']=='S19A':
            for p in ('','other_'):
                if int(r[p+'click'])<=3:
                    shared.add(int(r[p+'line']))
    return faults,shared


def alike(a,b):
    return len(a.gaps)==len(b.gaps) and all(abs(x-y)<=2 for x,y in zip(a.gaps,b.gaps))


def reconcile(left,right,shift):
    assert any(a.wearer for a in left) and any(b.wearer for b in right)
    by_count = defaultdict(list)
    for b in right:
        by_count[len(b.gaps)].append(b)
    pairs,veto = set(),set()
    for a in left:
        for b in by_count[len(a.gaps)]:
            if b.wearer and alike(a,b):
                veto.add(a)
            if abs(b.start-a.start-shift)<=500 and abs(b.end-a.end-shift)<=500 and alike(a,b):
                pairs.add((a,b))
    # Recompute all edges starting from the other view, using a time index.
    ordered = sorted(left,key=lambda a:a.start)
    keys = [a.start for a in ordered]
    alt = set()
    for b in right:
        start = b.start-shift
        for a in ordered[bisect_left(keys,start-500):bisect_right(keys,start+500)]:
            if len(a.gaps)!=len(b.gaps):
                continue
            diffs = [u-v for u,v in zip(b.gaps,a.gaps)]
            if max(map(abs,diffs))<=2 and abs(start-a.start+sum(diffs))<=500:
                alt.add((a,b))
    assert pairs==alt
    u,v = Counter(a for a,b in pairs),Counter(b for a,b in pairs)
    return sorted([(a,b) for a,b in pairs if u[a]==v[b]==1 and a.wearer and b.other and a not in veto],
                  key=lambda p:p[1].start)


def support(f,c,width):
    # Milliseconds, no rounding of the annotated times.
    start = ceil((f-500)/100)*100
    early = ceil((f-2500)/100)*100
    bound = c-width
    available = max(0,ceil(bound/100)-start//100)
    simple = (available>=10,available>=11,start+100<bound,early+900<bound)
    ticks = [t for t in range(early,start+1200+int(c-f),100)]
    fits = [t for t in ticks if t+100<bound and t+900<bound]
    check = (any(t>=f-500 for t in fits),any(t>start for t in fits),
             any(t>=f-500 and t+100<bound for t in ticks),bool(fits))
    assert simple==check
    # Constant below-threshold binary sequence, extending to the primary
    # search when necessary. Use the tenth observed sample directly.
    for ix,begin in [(0,start),(1,start+100),(3,early)]:
        run = [t for t in ticks if begin<=t<=max(begin+900,start)]
        assert len(run)>=10 and run[-1]>=start
        assert simple[ix]==(run[9]<bound and run[0]+100<bound)
    return simple


def main(path):
    for u in (0,250,500):
        for f in (D(1510),D(1500)):
            limit = ceil((f-500)/100)*100+900+u
            assert not support(f,D(limit),u)[0]
            assert support(f,D(limit)+D('0.001'),u)[0]
    print('grid equality and strict-boundary tests passed')
    data = rows(path)
    keep = {}
    for first,second,offset,n,k in GROUPS:
        linked = reconcile(data[first],data[second],offset)
        pre = [(a,b) for a,b in linked if first!='078c' or a.end<16346000]
        print(first,'before and after skip, slow A and B',len(linked),len(pre),
              sum(a.slow for a,b in pre),sum(b.slow for a,b in pre))
        keep[first] = pre
    for tag,_,_,n,k in GROUPS:
        assert len(keep[tag])==n and sum(a.slow for a,b in keep[tag])==k,'pre-quality count'
    bad,collision = exclusions()
    accepted = {}
    for tag,links in keep.items():
        drop = Counter()
        accepted[tag] = []
        for a,b in links:
            if {a.line,b.line}&bad:
                drop['repair']+=1
            elif {a.line,b.line}&collision:
                drop['collision']+=1
            elif a.slow!=b.slow:
                drop['disagreement']+=1
            else:
                accepted[tag].append(b)
        print(tag,'removed',sorted(drop.items()),'kept',len(accepted[tag]))
    print('group cue n width_ms primary_possible after_first_tick interval_only extended_possible requires_earlier_start')
    for tag,marks in list(accepted.items())+[('pooled',sum(accepted.values(),[]))]:
        for label,chosen in [('all',marks),('slow',[b for b in marks if b.slow])]:
            for u in [0,250,500]:
                scores = [support(b.start,b.start+sum(b.gaps[:2]),u) for b in chosen]
                total = lambda i:sum(row[i] for row in scores)
                print(tag,label,len(chosen),u,total(0),total(1),total(2)-total(0),total(3),total(3)-total(0))


if __name__=='__main__':
    main(Path(sys.argv[1]))
