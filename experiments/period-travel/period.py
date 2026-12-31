"""FL141. Separate changing travel time from period change on a fixed inventory."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path
import csv,io,subprocess,sys

DEPLOY = 'experiments/galapagos-ocean/extensions/dominica/deployments.csv'
TREE = '78a081996c67239df27178f3bed317eab64bed8d'
KEYSHA = '17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304'
RAW = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
C,V = 1450,6
B = Q(C+V,C-V)
A = 1/B
RELEASE = dict(zip('061b 078a 085a 090b 106a 106b 114b 119a 119b'.split(),
                   [26800,35570,34230,32455,30625,32145,23360,33440,31590]))
# Aggregate checks from #5328 audit.txt, 8f69bbe8eb51c25b4621e2ce45e05b5269e06a95
EXPECTED = [
    ["2014-04-16","sw106a",0,"-"],
    ["2014-04-24","sw114b",1,"1186.7000"],
    ["2014-04-29","sw119a",0,"-"],
    ["2015-03-02","sw061b",6,"21.9000"],
    ["2015-03-19","sw078a",2,"408.6000"],
    ["2015-03-26","sw085a",2,"502.5000"],
    ["2015-03-31","sw090a",0,"-"],
    ["2015-04-01","sw091b",2,"53.2000"],
    ["2015-04-07","sw097a",1,"135.8000"],
    ["2015-04-10","sw100b",2,"446.0000"],
    ["2016-04-12","sw103a",0,"-"],
    ["2016-04-24","sw115b",1,"289.6000"],
    ["2016-05-12","sw133a",0,"-"],
    ["2016-05-13","sw134a",0,"-"],
]


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    time: Q
    dur: Q
    label: str
    bout: str
    focal: int


def groups(path):
    key = subprocess.check_output(['git','show',TREE+':'+DEPLOY])
    assert sha256(key).hexdigest()==KEYSHA
    dates = {r['tag']:r['date'] for r in csv.DictReader(io.StringIO(key.decode('utf-8-sig')))}
    assert sha256(path.read_bytes()).hexdigest()==RAW
    with path.open(encoding='utf-8-sig',newline='') as f:
        raw = list(csv.DictReader(f))
    assert len(raw)==3933
    omitted = Counter()
    tracks = defaultdict(list)
    for line,r in enumerate(raw,2):
        tag,t,d = r['Tag'],Q(r['TsTo']),Q(r['Duration'])
        assert d>Q(1,100) and int(r['nClicks'])>=2
        if not r['Whale'].strip() or r['Focal'] not in ('0.0','1.0'):
            omitted['unlabelled'] += 1
            continue
        if tag[2:] in RELEASE and t>=RELEASE[tag[2:]]:
            omitted['release'] += 1
            continue
        tracks[tag,r['REC']].append(Mark(line,tag,r['REC'],t,d,r['Whale'].strip(),
                                           r['Bout'].strip(),int(float(r['Focal']))))
    runs = defaultdict(list)
    for (tag,rec),v in sorted(tracks.items()):
        v.sort(key=lambda r:(r.time,r.line))
        bad = set()
        for i,(a,b) in enumerate(zip(v,v[1:])):
            if b.time-a.time<=Q(1,100):
                bad.update([i,i+1])
        omitted['tied'] += len(bad)
        chunk = []
        for i,x in enumerate(v):
            if i in bad or (chunk and not chunk[-1].dur<=x.time-chunk[-1].time<=10):
                if len(chunk)>=4:
                    runs[tag].append(chunk)
                chunk = []
            if i not in bad:
                chunk.append(x)
        if len(chunk)>=4:
            runs[tag].append(chunk)
    print('exclusions',sorted(omitted.items()))
    assert omitted==dict(unlabelled=157,release=59,tied=36)
    chosen = {}
    for tag in runs:
        score = sum(len(v)-3 for v in runs[tag])
        date = dates[tag]
        chosen[date] = max(chosen.get(date,(0,'')),(score,tag))
    return {date:(tag,runs[tag]) for date,(_,tag) in sorted(chosen.items())}


def inventory(panel):
    count = Counter()
    complete = []
    for date,(tag,runs) in panel.items():
        for v in runs:
            count['runs'] += 1
            count['targets'] += len(v)-3
            count['switches'] += sum(x.label!=y.label for x,y in zip(v[2:],v[3:]))
            for i in range(len(v)-4):
                u = v[i:i+5]
                a,b = u[0].label,u[1].label
                if a==b or [x.label for x in u]!=[a,b,a,b,a]:
                    continue
                if not u[0].bout or len({x.bout for x in u})!=1:
                    continue
                count['prefix'] += 1
                if i+5==len(v):
                    count['missing'] += 1
                elif v[i+5].label!=b or v[i+5].bout!=u[0].bout:
                    count['other'] += 1
                else:
                    count['complete'] += 1
                    complete.append((date,v[i:i+6]))
                break
    print('inventory',sorted(count.items()))
    assert count==dict(runs=234,targets=848,switches=356,prefix=35,complete=17,missing=11,other=7)
    for date,tag,n,ref in EXPECTED:
        assert panel[date][0]==tag
        y = [1000*abs(v[5].time-2*v[3].time+v[1].time) for d,v in complete if d==date]
        assert len(y)==n and (not y or abs(min(y)-Q(ref))<=Q(1,10000))
    assert len(panel)==14
    print('all per-date counts and minimum absolute departures agree')
    return complete


def balanced(x,z,err):
    change = min(2*err,abs(z-x)/2)
    dx = change if x<z else -change
    a,b = x+dx,z-dx
    assert a>0 and b>0
    candidates = [(x+j-i,z+k-j) for i,j,k in product((-err,err),repeat=3)]
    assert all(min(u,v)>0 for u,v in candidates)
    if a!=b:
        assert (a,b) in candidates
        assert max(a,b)/min(a,b)==min(max(u,v)/min(u,v) for u,v in candidates)
    assert abs(a-b)==max(0,abs(z-x)-4*err)
    return a,b


def construct(x,z,both):
    lo,hi = sorted((x,z))
    p = (A*hi+B*lo)/2 if both else (lo+hi)/2
    # Direct path on a line. Independent constant velocities per interval.
    lag = 2*max(x,z,p)
    emitter,hydro = Q(0),C*lag
    for length in [x,z]:
        if both:
            r = C*(length-p)/(length+p)
            s = -r
        else:
            r,s = Q(0),C*(p-length)/p
        assert max(abs(s),abs(r))<=V
        emitter += s*p
        hydro += r*length
        lag += length-p
        assert hydro-emitter==C*lag>0


def evaluate(seq,err):
    out = []
    for date,v in seq:
        a,b,c = v[1::2]
        x,z = b.time-a.time,c.time-b.time
        f = [m.focal for m in (a,b,c)]
        status = 'wearer' if sum(f)==3 else 'other' if sum(f)==0 else 'mixed'
        u,w = balanced(x,z,err)
        lo,hi = sorted((u,w))
        allowed = hi<=B*B*lo
        one = hi<=B*lo
        cap = C*(sqrt(float(hi))-sqrt(float(lo)))/(sqrt(float(hi))+sqrt(float(lo)))
        assert (cap<=V)==allowed
        if allowed:
            construct(u,w,True)
        if one:
            construct(u,w,False)
        out.append((date,status,abs(z-x)*1000,hi==lo,one,allowed,allowed and w>=u,
                    cap,float(C*(hi-lo)/(hi+lo)),float(C*(hi-lo)/2)))
    return out


def show(label,rows):
    if not rows:
        print(label,0)
        return
    nearest = min(rows,key=lambda r:r[2])
    print(label,len(rows),*(sum(x[i] for x in rows) for i in range(3,7)),
          'nearest %.4f'%(float(nearest[2])),nearest[1],
          *('%.7f'%x for x in nearest[7:]),'minimum cap %.7f'%min(x[7] for x in rows))


def main(path):
    panel = groups(path)
    seq = inventory(panel)
    for e in (Q(0),Q(1,2000)):
        results = evaluate(seq,e)
        print('pick ms',float(1000*e),'n fixed one two convex_screen, nearest',
              'absolute ms, flag, two cap, one cap m/s, range spread m, min two cap m/s')
        show('all',results)
        show('without_March_2',[x for x in results if x[0]!='2015-03-02'])
        show('without_clock_gaps',[r for r,(d,v) in zip(results,seq)
                                   if v[0].tag not in ('sw078c','sw091a')])
        for d in sorted({x[0] for x in results}):
            show(d,[x for x in results if x[0]==d])
        for key in ('wearer','other','mixed'):
            show(key,[x for x in results if x[1]==key])
    print('shared middle mark corners and all admitted speed-only constructions checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
